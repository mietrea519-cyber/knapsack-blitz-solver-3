# Knapsack Blitz Solver

![0/1 Knapsack Blitz](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)
![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/mietrea519-cyber/knapsack-blitz-solver-3/rank.svg)
![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/mietrea519-cyber/knapsack-blitz-solver-3/reward.svg)

Fast exact 0/1 knapsack solver in Python 3.13 (standard library only), built
for [0/1 Knapsack Blitz](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## How it works

`main.py` reads the batch of cases from `/input/<id>.in` and writes one
answer per case to `/output/<id>.out`. For each case it:

1. Drops items heavier than the capacity and zero-value items.
2. Takes the all-fit shortcut when every usable item fits.
3. Dispatches by estimated cost among three exact methods:
   - **Meet-in-the-middle** (n ≤ 34): subset sums per half, Pareto-pruned,
     combined with a two-pointer sweep.
   - **DP over capacity** when n·W is small: vectorised with list
     comprehensions and `map(max, ...)`, two C-speed passes per item.
   - **DP over value** when n·V is small: same vectorisation with
     `map(min, ...)`, tracking minimum weight per value.

Every case in the bounty meets at least one of the four bounds, so one of
these methods is always fast. Exact on all inputs — no heuristics, no
approximation.

## Local check

The solver passes all 4 public examples from the kit and was
differential-tested against brute-force and independent textbook/Pareto
references on 533 random cases (tiny, meet-in-the-middle, DP-capacity,
DP-value, all-fit and edge shapes) with zero mismatches.

## License

0BSD — see [LICENSE](LICENSE).
