"""Puts the big pieces of each model first, so that a far one can be drawn
without its small ones. A piece is whatever hangs together by its corners."""
def order(where, index, sets, small):
    """where: corner -> position. sets: [first, count] pairs. Returns the new
    index and [first, count, how much of it is not small] for each."""
    out, table = [], []
    for first, count in sets:
        part = index[first:first + count]; up = {}
        def top(a):
            while up[a] != a: up[a] = up[up[a]]; a = up[a]
            return a
        for i in range(0, count, 3):
            a, b, c = (where[k] for k in part[i:i + 3])
            for k in (a, b, c): up.setdefault(k, k)
            up[top(b)] = top(a); up[top(c)] = top(a)
        size = {}
        for p in up:
            lo, hi = size.setdefault(top(p), (list(p), list(p)))
            for k in range(3): lo[k] = min(lo[k], p[k]); hi[k] = max(hi[k], p[k])
        long = {t: max(h - l for l, h in zip(lo, hi)) for t, (lo, hi) in size.items()}
        tris = [part[i:i + 3] for i in range(0, count, 3)]; big = [t for t in tris if long[top(where[t[0]])] >= small]; rest = [t for t in tris if long[top(where[t[0]])] < small]
        table += [len(out), count, len(big) * 3]
        for t in big + rest: out += t
    return out, table
