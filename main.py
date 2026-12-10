"""Fast exact 0/1 knapsack solver.

Reads the batch of cases from /input/<id>.in (the only file in /input) and
writes one answer per case to /output/<id>.out.  Python 3.13 stdlib only.

Input:  T, then per case N W followed by N lines "weight value".
Every case meets at least one of: n*W <= 2,000,000, n*V <= 2,000,000,
n <= 30, or every usable item fits.  The solver filters unusable items
(weight > W) and zero-value items, takes the all-fit shortcut, then
dispatches per case by estimated cost among meet-in-the-middle, DP over
capacity and DP over value.
"""

import os
import sys
from itertools import islice


def dp_capacity(items, W, total_v):
    """0/1 DP over capacity.  dp[w] = best value with weight exactly <= w.

    Vectorised with list comprehensions + map(max, ...): two C-speed
    passes over W cells per item instead of a Python inner loop.
    islice avoids copying the dp tail; we stop early once every unit
    of value is achievable.
    """
    dp = [0] * (W + 1)
    for wi, vi in items:
        lim = W + 1 - wi
        shifted = [x + vi for x in dp[:lim]]
        dp[wi:] = list(map(max, islice(dp, wi, None), shifted))
        if dp[W] == total_v:
            break
    return dp[W]


def dp_value(items, W, total_v):
    """0/1 DP over value.  dp[v] = min weight achieving value v."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        lim = total_v + 1 - vi
        shifted = [x + wi for x in dp[:lim]]
        dp[vi:] = list(map(min, islice(dp, vi, None), shifted))
        if dp[total_v] <= W:
            return total_v
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _subsets(items, W):
    """All (weight, value) subset sums of items, pruned to weight <= W."""
    sums = [(0, 0)]
    for wi, vi in items:
        sums += [(w + wi, v + vi) for w, v in sums if w + wi <= W]
    return sums


def _pareto(pairs):
    """Sort (weight, value) pairs; keep one max value per weight and only
    pairs whose value strictly beats every lighter pair.  Returns two
    parallel ascending lists (weights, values)."""
    pairs.sort()
    ws = []
    vs = []
    best = -1
    for w, v in pairs:
        if v <= best:
            continue
        if ws and ws[-1] == w:
            vs[-1] = v
        else:
            ws.append(w)
            vs.append(v)
        best = v
    return ws, vs


def meet_in_middle(items, W):
    """Meet in the middle: split in half, Pareto-prune each half, then a
    two-pointer sweep (heavier first-half subset -> less room -> the
    second-half pointer only moves forward)."""
    half = len(items) // 2
    aws, avs = _pareto(_subsets(items[:half], W))
    bws, bvs = _pareto(_subsets(items[half:], W))
    best = 0
    j = -1
    nb = len(bws)
    for i in range(len(aws) - 1, -1, -1):
        room = W - aws[i]
        while j + 1 < nb and bws[j + 1] <= room:
            j += 1
        if j >= 0:
            tot = avs[i] + bvs[j]
            if tot > best:
                best = tot
    return best


def solve_case(items, W):
    """items: usable (weight <= W, value > 0) (weight, value) pairs."""
    if not items or W <= 0:
        return 0
    n = len(items)
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cost_cap = n * (W + 1)
    cost_val = n * (total_v + 1)
    if n <= 34:
        # Rough cost of meet-in-the-middle: ~2^(n/2) subset sums per half,
        # a sort and a linear sweep.
        cost_mitm = (1 << (n // 2 + 1)) * 4
        if cost_mitm < cost_cap and cost_mitm < cost_val:
            return meet_in_middle(items, W)
    if cost_cap <= cost_val:
        return dp_capacity(items, W, total_v)
    return dp_value(items, W, total_v)


def solve_all(nums):
    """Parse the flat int list and solve every case."""
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        n, W = nums[pos], nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            w, v = nums[pos], nums[pos + 1]
            pos += 2
            if w <= W and v > 0:
                items.append((w, v))
        answers.append(solve_case(items, W))
    return answers


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        names = sorted(fn for fn in os.listdir("/input") if fn.endswith(".in"))
        in_path = os.path.join("/input", names[0])
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", names[0][:-3] + ".out")
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    answers = solve_all(nums)
    text = "\n".join(str(a) for a in answers) + "\n"
    with open(out_path, "w") as f:
        f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
