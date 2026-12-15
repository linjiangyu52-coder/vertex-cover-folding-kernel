"""Exact minimum vertex cover: folding kernel + complement-clique core.

Each graph is first kernelised by branch-and-reduce rules that never
branch: isolated vertices drop out, a leaf forces its neighbour into
the cover, and a degree-2 vertex is folded into its two neighbours
(tau(G) = 1 + tau(G') for the merged graph; when the neighbours are
adjacent both are taken instead).  What survives has minimum degree
at least three and is split into connected components.  A component's
cover size is n - alpha, and alpha is found as a maximum clique of
the complement graph by a bitset-colouring branch-and-bound (MCS),
seeded with a greedy independent set.  Adjacency is kept in Python
int bitmasks throughout, so every graph operation is a few word ops.
"""
import os
import sys

sys.setrecursionlimit(10000)


def greedy_alpha(adj, alive):
    """Size of a greedy independent set (min-degree first)."""
    cnt = 0
    rest = alive
    while rest:
        m = rest
        best_nb = 0
        best_v = -1
        best_d = 99
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            nb = adj[v] & rest
            d = nb.bit_count()
            if d < best_d:
                best_d = d
                best_v = v
                best_nb = nb
                if d == 0:
                    break
            m ^= lsb
        cnt += 1
        rest &= ~best_nb & ~(1 << best_v)
    return cnt


def clique_core_tau(adj, alive):
    """Cover size of one component via max clique of the complement."""
    n = alive.bit_count()
    comp = [0] * len(adj)
    m = alive
    while m:
        lsb = m & -m
        v = lsb.bit_length() - 1
        comp[v] = alive & ~adj[v] & ~lsb
        m ^= lsb
    best = [greedy_alpha(adj, alive)]

    def color_sort(p):
        # Greedy colouring of the complement graph; colours come out
        # non-decreasing, each colour class a clique of the original.
        order = []
        colors = []
        color = 0
        while p:
            color += 1
            avail = p
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                order.append(v)
                colors.append(color)
                p &= ~lsb
                avail &= ~lsb
                avail &= ~comp[v]
        return order, colors

    def expand(order, colors, depth, pmask):
        for i in range(len(order) - 1, -1, -1):
            if depth + colors[i] <= best[0]:
                return
            v = order[i]
            pmask &= ~(1 << v)
            new_p = comp[v] & pmask
            if new_p:
                o2, c2 = color_sort(new_p)
                expand(o2, c2, depth + 1, new_p)
            elif depth + 1 > best[0]:
                best[0] = depth + 1

    order, colors = color_sort(alive)
    expand(order, colors, 0, alive)
    return n - best[0]


def kernelise(adj, alive):
    """Apply leaf / degree-2 folding rules until min degree >= 3.

    Returns (offset, adj, alive): tau(original) = offset + tau(core).
    """
    offset = 0
    adj = adj[:]
    while True:
        leaf = -1
        leaf_nb = -1
        deg2 = -1
        deg2_nb = 0
        isolated = 0
        has_edge = False
        m = alive
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            nb = adj[v] & alive
            d = nb.bit_count()
            if d == 0:
                isolated |= lsb
            elif d == 1:
                has_edge = True
                if leaf < 0:
                    leaf = v
                    leaf_nb = nb.bit_length() - 1
            elif d == 2:
                has_edge = True
                if deg2 < 0:
                    deg2 = v
                    deg2_nb = nb
            else:
                has_edge = True
            m ^= lsb
        if isolated:
            alive &= ~isolated
            continue
        if not has_edge:
            return offset, adj, 0
        if leaf >= 0:
            offset += 1
            alive &= ~((1 << leaf) | (1 << leaf_nb))
            continue
        if deg2 >= 0:
            a = (deg2_nb & -deg2_nb).bit_length() - 1
            b = (deg2_nb ^ (1 << a)).bit_length() - 1
            if adj[a] >> b & 1:
                # triangle: taking both neighbours is optimal
                offset += 2
                alive &= ~((1 << deg2) | (1 << a) | (1 << b))
                continue
            # Fold {v, a, b} into one vertex reusing slot a, adjacent
            # to (N(a) | N(b)) minus the trio.
            trio = (1 << deg2) | (1 << a) | (1 << b)
            merged = (adj[a] | adj[b]) & alive & ~trio
            adj[a] = merged
            mm = merged
            while mm:
                lsb = mm & -mm
                w = lsb.bit_length() - 1
                adj[w] = (adj[w] | (1 << a)) & ~((1 << deg2) | (1 << b))
                mm ^= lsb
            offset += 1
            alive &= ~((1 << deg2) | (1 << b))
            continue
        return offset, adj, alive


def solve_graph(adj, n):
    offset, adj, alive = kernelise(adj, (1 << n) - 1)
    total = offset
    rest = alive
    while rest:
        lsb = rest & -rest
        comp = lsb
        frontier = lsb
        while frontier:
            nxt = 0
            m = frontier
            while m:
                bit = m & -m
                nxt |= adj[bit.bit_length() - 1]
                m ^= bit
            frontier = nxt & rest & ~comp
            comp |= frontier
        total += clique_core_tau(adj, comp)
        rest &= ~comp
    return total


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(solve_graph(adj, n)))
    return "\n".join(out) + "\n"


def main():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = solve_batch(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
