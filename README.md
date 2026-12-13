# 64-Maze Blitz v3 — checkerboard-packed two-step BFS in 2 bigint dilations per layer

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/wasu-tenan/64-maze-blitz-v3/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/wasu-tenan/64-maze-blitz-v3/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Bounty: https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142

**Sinta's 64-maze batch, 212,393 practice cells, solved by packing each maze's 2 checkerboard colours into 2 half-size Python ints and dilating the BFS frontier 2 steps per layer.**

## How it works

- **C-speed parse**: the whole input file is translated once (`bytes.translate` maps `.`/`S`/`E` to `1`, walls and newlines to `0`); each maze's even-index and odd-index slices become its black and white checkerboard ints via `int(slice, 2)`. With an odd stride, index parity is exactly checkerboard colour, so each int holds half the cells.
- **Two-step dilation**: one BFS layer pair is frontier → opposite colour → next frontier, each step being 4 shifts + 3 ORs + 1 AND on a half-size bigint. The newline column is a wall in both colours, so shifts never wrap a row edge; odd-width mazes get 1 padded wall column to make the stride odd.
- **Early exits**: adjacent `S`/`E` answers 1 without parsing the maze; a degree-0 end answers -1; the search starts from the end with fewer open neighbours so a walled pocket dies immediately.
- **No path reconstruction**: only the target bit is tested, in the intermediate dilation for odd distances and in the next frontier for even ones.

## Verification

- All 3 public examples (`ex1-brief`, `ex2-edges`, `p1-practice`) byte-identical to the kit references.
- 400 random fuzz batches (1–10 mazes each, 2–40 rows/cols, wall density 0–65%) match a naive per-cell BFS exactly.
- Practice batch (40 mazes, 212,393 cells) solves in about 4.3 ms locally, versus about 7.1 ms for the previous bit-parallel version.
