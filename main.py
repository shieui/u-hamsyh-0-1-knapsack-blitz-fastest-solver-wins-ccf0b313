import os
from bisect import bisect_right

INF = 1 << 62


def solve_case(items, W):
    # items: list of (weight, value), weight >= 1, value >= 0
    # Drop value-0 items: they never raise the answer.
    # Keep only usable items (weight <= W).
    ws = []
    vs = []
    tot_w = 0
    tot_v = 0
    for w, v in items:
        if w <= W and v > 0:
            ws.append(w)
            vs.append(v)
            tot_w += w
            tot_v += v
    n = len(ws)
    if n == 0 or W == 0:
        return 0
    if tot_w <= W:
        return tot_v
    # Cost estimates for the three exact methods.
    cost_cap = n * W if n * W <= 2000000 else None
    cost_val = n * tot_v if n * tot_v <= 2000000 else None
    cost_mitm = (n * (1 << (n // 2))) if n <= 30 else None
    best = None
    method = 0  # 0 cap, 1 val, 2 mitm
    if cost_cap is not None:
        best = cost_cap
    if cost_val is not None and (best is None or cost_val < best):
        best = cost_val
        method = 1
    if cost_mitm is not None and (best is None or cost_mitm < best):
        best = cost_mitm
        method = 2
    if method == 0:
        return _dp_cap(ws, vs, W)
    if method == 1:
        return _dp_val(ws, vs, W, tot_v)
    return _mitm(ws, vs, W)


def _dp_cap(ws, vs, W):
    # Every item is processed: two items of equal weight can both be
    # taken, so nothing may be merged away.
    dp = [0] * (W + 1)
    for w, v in zip(ws, vs):
        # dp[c] = max(dp[c], dp[c-w] + v); the comprehension reads the
        # previous row, so build a fresh list per item.
        new = dp[:w]
        new.extend(a if a >= b else b
                   for a, b in zip(dp[w:], (x + v for x in dp[:W + 1 - w])))
        dp = new
    return dp[W]


def _dp_val(ws, vs, W, tot_v):
    # Every item is processed: two items of equal value can both be
    # taken, so nothing may be merged away.
    dp = [INF] * (tot_v + 1)
    dp[0] = 0
    for v, w in zip(vs, ws):
        new = dp[:v]
        new.extend(a if a <= b else b
                   for a, b in zip(dp[v:], (x + w for x in dp[:tot_v + 1 - v])))
        dp = new
    # Largest value whose minimum weight fits.
    ans = 0
    for v in range(tot_v, -1, -1):
        if dp[v] <= W:
            ans = v
            break
    return ans


def _mitm(ws, vs, W):
    n = len(ws)
    h = n // 2
    left = _subsets(ws[:h], vs[:h], W)
    right = _subsets(ws[h:], vs[h:], W)
    # right: sorted by weight, pruned to strictly increasing values.
    right.sort()
    rw = []
    rv = []
    m = -1
    for w, v in right:
        if v > m:
            m = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def _subsets(ws, vs, W):
    out = [(0, 0)]
    for w, v in zip(ws, vs):
        out += [(a + w, b + v) for a, b in out if a + w <= W]
    return out


def main():
    names = [f for f in os.listdir('/input') if f.endswith('.in')]
    name = names[0]
    with open('/input/' + name, 'rb') as f:
        data = f.read()
    it = iter(map(int, data.split()))
    t = next(it, 0)
    out = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(str(solve_case(items, W)))
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(out))
        f.write('\n')


if __name__ == '__main__':
    main()
