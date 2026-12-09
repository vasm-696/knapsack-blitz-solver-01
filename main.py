"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads one batch from /input/<id>.in, writes one answer per line to
/output/<id>.out.  Input: T, then per case N and W, then N lines of
weight value.  Standard input is closed and standard output is not read.

Method, chosen per case (every case meets at least one of the four
bounds in RULES.txt):

  * all usable items fit            -> their total value (a single sum)
  * n * W small (DP over capacity)  -> vectorised DP, list comprehensions
  * n * total value small (DP over value) -> DP on min weight per value
  * n <= 30 and both DPs too big    -> meet in the middle with a
                                       Pareto-pruned subset frontier
  * no DP bound holds (outside the rules' guarantees) -> exact Pareto
    frontier DP, so the program still answers instead of failing

Items of value 0 and items heavier than W never help and are dropped
first.  The capacity DP is capped at min(W, total usable weight).
"""

import os
from bisect import bisect_right

# The grader mounts the case at /input and collects /output; on the
# process driver those mounts arrive as environment variables instead,
# so read them there and fall back to the container paths.
IN_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# Use meet-in-the-middle once the cheaper DP would cost more than this
# many cells; below it the DP is faster, above it the frontier wins.
_MITM_CELLS = 400000
# Never build a DP bigger than the rules' own bound: beyond this the
# case meets no DP bound, so fall back to the Pareto frontier instead.
_MAX_DP_CELLS = 2000000


def _dp_capacity(ws, vs, W):
    """Max value with capacity W.  dp[c] = best value using weight <= c."""
    dp = [0] * (W + 1)
    for w, v in zip(ws, vs):
        # RHS is fully built from the old dp before the slice is stored,
        # so each item is used at most once.
        dp[w:] = [a if a >= (t := b + v) else t for a, b in zip(dp[w:], dp)]
    return dp[W]


def _dp_value(ws, vs, total_v, W):
    """Max value with capacity W.  dp[v] = min weight reaching value v."""
    inf = 1 << 62
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in zip(ws, vs):
        dp[v:] = [a if a <= (t := b + w) else t for a, b in zip(dp[v:], dp)]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _frontier(ws, vs, W):
    """Exact Pareto-frontier DP (last resort for a case that meets no DP
    bound).  Keeps only (weight, value) pairs no other pair beats."""
    fr = [(0, 0)]
    for w, v in zip(ws, vs):
        cand = [(a + w, b + v) for a, b in fr if a + w <= W]
        if not cand:
            continue
        merged = sorted(fr + cand)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                pruned.append((a, b))
        fr = pruned
    return fr[-1][1] if fr else 0


def _mitm(ws, vs, W):
    """Meet in the middle, n <= 30, with Pareto pruning while building.

    Each half keeps only (weight, value) pairs no other pair beats
    (lighter and at least as valuable).  Pruning inside the build is
    exact: a continuation uses only later items, so a dominated pair
    can never lead to a better completion than its dominator.
    """
    n = len(ws)
    half = n // 2

    def gen(lo, hi):
        sums = [(0, 0)]
        for i in range(lo, hi):
            w = ws[i]
            v = vs[i]
            sums += [(a + w, b + v) for a, b in sums if a + w <= W]
            sums.sort()
            pruned = []
            best = -1
            for a, b in sums:
                if b > best:
                    best = b
                    pruned.append((a, b))
            sums = pruned
        return sums

    left = gen(0, half)
    right = gen(half, n)
    # right is sorted by weight with strictly increasing values.
    rw = [a for a, _ in right]
    rv = [b for _, b in right]
    ans = 0
    for a, b in left:
        i = bisect_right(rw, W - a) - 1
        if i >= 0:
            t = b + rv[i]
            if t > ans:
                ans = t
    return ans


def _solve_case(a, p, n_items, W):
    """Solve one case.  a is the flat int list, p the index of its first
    item weight.  Returns (answer, index just past the case)."""
    if n_items == 0 or W == 0:
        return 0, p + 2 * n_items
    ws = []
    vs = []
    tot_w = 0
    tot_v = 0
    end = p + 2 * n_items
    # Bind the append methods once: this scan touches every item of
    # every case, so skipping the per-item attribute lookups is a free
    # win.  The filtering itself is unchanged.
    ws_append = ws.append
    vs_append = vs.append
    for i in range(p, end, 2):
        w = a[i]
        if w <= W:
            v = a[i + 1]
            if v:
                ws_append(w)
                vs_append(v)
                tot_w += w
                tot_v += v
    if not ws:
        return 0, end
    if tot_w <= W:
        # Every usable item fits: the answer is their total value.
        return tot_v, end
    n = len(ws)
    if n == 1:
        return vs[0], end
    cap = W if W < tot_w else tot_w
    cost_cap = n * cap
    cost_val = n * tot_v
    if n <= 30 and min(cost_cap, cost_val) > _MITM_CELLS:
        return _mitm(ws, vs, W), end
    if cost_cap <= cost_val:
        if cost_cap <= _MAX_DP_CELLS:
            return _dp_capacity(ws, vs, cap), end
    elif cost_val <= _MAX_DP_CELLS:
        return _dp_value(ws, vs, tot_v, W), end
    # No DP bound holds (outside the rules' guarantees): exact fallback.
    return _frontier(ws, vs, W), end


def main():
    names = os.listdir(IN_DIR)
    name = None
    for x in names:
        if x.endswith(".in"):
            name = x
            break
    if name is None:
        name = sorted(names)[0]
    with open(IN_DIR + "/" + name, "rb") as f:
        data = f.read()
    a = list(map(int, data.split()))
    out = []
    if a:
        t = a[0]
        p = 1
        for _ in range(t):
            n_items = a[p]
            w_cap = a[p + 1]
            p += 2
            ans, p = _solve_case(a, p, n_items, w_cap)
            out.append(str(ans))
    oname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_DIR + "/" + oname, "w") as f:
        if out:
            f.write("\n".join(out))
            f.write("\n")


if __name__ == "__main__":
    main()
