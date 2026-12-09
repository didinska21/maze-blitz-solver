# 64-Maze Blitz Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Entry rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/didinska21/maze-blitz-solver/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Entry reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/didinska21/maze-blitz-solver/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

An exact shortest-path solver for batches of grid mazes, entered in the [make.fun competition](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142), targeting Python 3.13 with the standard library only.

`main.py` reads the batch from `/input/<id>.in` and writes one line per maze to `/output/<id>.out`: the minimum number of 4-directional steps from `S` to `E`, or `-1` if unreachable. It reads standard input only as a local fallback; grading always takes the file branch.
