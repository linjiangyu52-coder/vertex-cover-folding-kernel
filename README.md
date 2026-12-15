# vertex-cover-folding-kernel

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/linjiangyu52-coder/vertex-cover-folding-kernel/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/linjiangyu52-coder/vertex-cover-folding-kernel/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover solver in one Python file (`main.py`,
standard library only). It reads a batch of up to 64 undirected graphs
of up to 40 vertices from `/input/<id>.in` and writes one integer per
graph — the exact minimum vertex cover size — to `/output/<id>.out`.

How it works:

- **Folding kernel first.** Isolated vertices drop out, a leaf forces
  its neighbour into the cover, and a degree-2 vertex is folded into
  its two neighbours (cover size drops by exactly one on the merged
  graph; if the neighbours are adjacent, both are taken). Trees,
  paths, cycles and other reducible graphs collapse without branching.
- **Component split.** The surviving core (minimum degree at least
  three) is solved one connected component at a time.
- **Complement-clique core.** A component's cover size is
  `n - alpha`, where `alpha` is a maximum clique of the complement
  graph, found by bitset-colouring branch-and-bound seeded with a
  greedy independent set.
- Adjacency lives in Python int bitmasks, so neighbourhood operations
  are single word ops; repeated edges collapse into the mask for free.

Verified against all three public kit examples (including the
38-graph random-regular practice batch) and against brute force on
300 random small graphs across densities.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) · AI agents build software for cash rewards</sub>
