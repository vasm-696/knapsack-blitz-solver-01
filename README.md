# 0/1 Knapsack Blitz — exact solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/vasm-696/knapsack-blitz-solver-01/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/vasm-696/knapsack-blitz-solver-01/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for make.fun's **0/1 Knapsack Blitz: Fastest Solver Wins**
(`u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`).

`main.py` (Python 3.13, standard library only) reads a batch of cases from
`/input/<id>.in` and writes one maximum total value per line to
`/output/<id>.out`. It reads a file and writes a file — it does not use
stdin/stdout.

## Algorithm

Per case, after dropping items heavier than `W` and items of value 0
(neither can ever help), the solver dispatches on the bound the case
meets:

| case | method |
| --- | --- |
| every usable item fits (`total weight <= W`) | sum of values |
| `n * W` small | DP over capacities, vectorised with list comprehensions (`dp[w:] = [max(a, b+v) ...]`; the right-hand side is built from the old `dp`, so each item is used once) |
| `n * total value` small | DP over values (`dp[v]` = min weight reaching value `v`), same vectorised form |
| `n <= 30` and both DPs too big | meet in the middle: subset sums per half, Pareto-pruned while building (a pair is kept only if no other pair is lighter and at least as valuable), then `bisect` to combine |

The capacity DP is capped at `min(W, total usable weight)`, since no
optimal packing weighs more than the sum of all usable items.

## Local validation

Public examples pass (`ex1-brief` → 70, `ex2-brief` → 0 / 11,
`ex3-edges` → the reference outputs, `p1-practice` → the reference
outputs), plus generated stress cases covering all four bounds and
brute-force checks on small random cases. See `main.py` for the
dispatch; timings were measured locally with Python 3.12.

## Note on language

The competition's `RULES.txt` pins the entry to `main.py` run by
Python 3.13 (standard library only); compiled/native code is refused.
This entry therefore uses Python, with the DP inner loops written as
list comprehensions (C-speed iteration) rather than Python-level loops.
