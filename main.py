"""0/1 Knapsack Blitz - exact solver, fastest method per case.

Reads the batch from /input/<id>.in (or argv[1]), writes answers to
/output/<id>.out (or argv[2]). Stdlib only.

Per case, usable items are those with weight <= W and value > 0.
Method picked by cheapest estimated cost among the bounds the case meets:
  * all usable items fit  -> sum of values
  * DP over capacities    -> n*W   <= 2_000_000
  * DP over values        -> n*V   <= 2_000_000 (V = total usable value)
  * meet in the middle    -> n <= 30
A Pareto-frontier fallback covers any case meeting none of the above
(the rules guarantee every case meets at least one).
"""
import os
import sys
from bisect import bisect_right

INF = 1 << 62
LIMIT = 2_000_000


def dp_cap(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        lim = W + 1 - w
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp[:lim])]
    return dp[W]


def dp_val(items, V, W):
    dp = [INF] * (V + 1)
    dp[0] = 0
    for w, v in items:
        lim = V + 1 - v
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], map(w.__add__, dp[:lim]))]
    for c in range(V, -1, -1):
        if dp[c] <= W:
            return c
    return 0


def _subsets(half, W):
    L = [(0, 0)]
    for w, v in half:
        L += [(nw, b + v) for a, b in L if (nw := a + w) <= W]
    return L


def mitm(items, W):
    h = len(items) // 2
    LA = _subsets(items[:h], W)
    LB = _subsets(items[h:], W)
    LB.sort()
    bw = []
    bv = []
    best = -1
    for w, v in LB:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    ans = 0
    for wa, va in LA:
        i = bisect_right(bw, W - wa) - 1
        if i >= 0:
            t = va + bv[i]
            if t > ans:
                ans = t
    return ans


def frontier(items, W):
    # Exact Pareto-frontier method; fallback only.
    F = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in F if a + w <= W]
        merged = sorted(F + cand)
        F = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                F.append((a, b))
    return F[-1][1] if F else 0


def solve_case(items, W, tw, tv):
    n = len(items)
    if n == 0:
        return 0
    if tw <= W:
        return tv
    cost_cap = n * W
    cost_val = n * tv
    method = None
    best_cost = None
    if cost_cap <= LIMIT:
        method = 0
        best_cost = cost_cap
    if cost_val <= LIMIT and (best_cost is None or cost_val < best_cost):
        method = 1
        best_cost = cost_val
    if n <= 30:
        cost_mitm = 1 << (n // 2 + 1)
        if best_cost is None or cost_mitm < best_cost:
            method = 2
            best_cost = cost_mitm
    if method == 0:
        return dp_cap(items, W)
    if method == 1:
        return dp_val(items, tv, W)
    if method == 2:
        return mitm(items, W)
    return frontier(items, W)


def main():
    argv = sys.argv[1:]
    if len(argv) >= 2:
        inp, outp = argv[0], argv[1]
    else:
        names = os.listdir('/input')
        name = names[0]
        inp = '/input/' + name
        outp = '/output/' + name
    with open(inp, 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    idx = 0
    T = nums[0]
    idx = 1
    out = []
    for _ in range(T):
        N = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        tw = 0
        tv = 0
        for _ in range(N):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v > 0:
                items.append((w, v))
                tw += w
                tv += v
        out.append(str(solve_case(items, W, tw, tv)))
    outdir = os.path.dirname(outp)
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    with open(outp, 'w') as f:
        f.write('\n'.join(out))
        f.write('\n')


if __name__ == '__main__':
    main()
