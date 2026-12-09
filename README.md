# 64-Maze Blitz Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Entry rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/didinska21/maze-blitz-solver/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Entry reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/didinska21/maze-blitz-solver/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

An exact shortest-path solver for batches of grid mazes, entered in the [make.fun competition](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142), targeting Python 3.13 with the standard library only.

`main.py` reads the batch from `/input/<id>.in` and writes one line per maze to `/output/<id>.out`: the minimum number of 4-directional steps from `S` to `E`, or `-1` if unreachable. It reads standard input only as a local fallback; grading always takes the file branch.

## Design

A hybrid exact BFS, chosen by benchmarking — not by guessing. Small frontiers expand cell by cell (bidirectional flat bytearray BFS on a wall-padded grid); wide frontiers switch to packed big-int bitsets (the whole grid in one integer, neighbours via four shifts); Manhattan shortcuts on clear shared rows/columns; degree-1 chain trimming with corridor jumps; a compressed 2-step passage graph for regular corridor layouts; a plain one-sided queue for very sparse maps. Python 3.13 standard library only — `os` and `sys`.

## Verification

Local measurements (CPython 3.12.3; the grader runs Python 3.13, ~4x slower than a fast laptop — all margins below hold even at that slowdown):

- Kit examples, file interface with stdin closed, two runs each, byte-identical to the reference: `ex1-brief` 47/50 ms, `ex2-edges` 53/41 ms, `p1-practice` (40 mazes, 212,393 cells) 47/45 ms — against a 750 ms cap per case.
- Reference flat BFS took 0.19–0.22 s on the practice test; this entry runs it in ~0.05 s, roughly 4x faster.
- Synthetic worst cases (full process, answers checked against an independent reference BFS): 250k-cell open grid 56 ms, serpentine 246k cells 48 ms, perfect maze 245k cells 141 ms, single 120x120 braided maze 45 ms — all far under the 750 ms cap.
- Differential stress: 21,082 mazes (10,230 exhaustive tiny grids + 10,000 random/structured + 852 synthetic), 0 mismatches, including 5,521 unreachable mazes and paths up to 7,318 steps.
