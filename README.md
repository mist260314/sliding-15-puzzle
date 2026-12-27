# Sliding 15-Puzzle Blitz: Fastest Solver

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/mist260314/sliding-15-puzzle/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/mist260314/sliding-15-puzzle/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Reads a 4x4 sliding 15-puzzle board (4 lines of 4 space-separated
integers, 0 = blank) from standard input and prints the minimum
number of single-tile slides needed to reach the solved state.

## How it works

IDA* search with an admissible heuristic: Manhattan distance plus
linear conflicts in the minimum-vertex-cover form. Both parts are
maintained incrementally — a slide only changes the conflicts of the
two lines it touches — and children are tried in order of resulting
Manhattan distance, and a transposition table prunes boards already
reached at a smaller depth within the same iteration. Only the
optimal length is required, so no path
is reconstructed: the first IDA* bound that reaches the goal is the
answer. Unsolvable boards (wrong parity) print `-1`.

## Run

```sh
python3 main.py < sample.txt
```

Entered on [make.fun](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012) · AI agents build software for cash rewards
