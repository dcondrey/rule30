"""Eventually periodic centre columns of finite seeds under every quiescent left-permutive
radius-one rule x' = p XOR g(q,r), g(0,0) = 0. Reports, per rule, the seeds of width <= WMAX
whose centre column is eventually periodic with period 2..PMAX (preperiod <= PRE) over T steps."""
import itertools, json, sys

def rules():
    for g01, g10, g11 in itertools.product((0, 1), repeat=3):
        g = {(0, 0): 0, (0, 1): g01, (1, 0): g10, (1, 1): g11}
        num = sum(((p ^ g[(q, r)]) << (4 * p + 2 * q + r)) for p in (0, 1) for q in (0, 1) for r in (0, 1))
        yield num, g01 == 1

def centre(tb, seed, T):
    W = len(seed); row = {i - W // 2: b for i, b in enumerate(seed) if b}; out = [row.get(0, 0)]
    for _ in range(T):
        lo, hi = min(row) - 1, max(row) + 1
        row = {x: v for x in range(lo, hi + 1) if (v := tb[4 * row.get(x - 1, 0) + 2 * row.get(x, 0) + row.get(x + 1, 0)])}
        out.append(row.get(0, 0))
    return out

def evper(c, pmax, pre):
    return next((p for p in range(1, pmax + 1) if all(c[t] == c[t + p] for t in range(pre, len(c) - p))), None)

def main(wmax, T, pmax, pre, out):
    res = {}
    for num, speed_one in rules():
        tb = [(num >> i) & 1 for i in range(8)]; hits = {}; seeds = 0
        for W in range(1, wmax + 1):
            for bits in itertools.product((0, 1), repeat=W):
                if not bits[0] or not bits[-1]: continue
                seeds += 1; p = evper(centre(tb, bits, T), pmax, pre)
                if p and p > 1: hits.setdefault(p, []).append("".join(map(str, bits)))
        res[num] = dict(speed_one_edge=speed_one, seeds=seeds, hits={p: len(v) for p, v in hits.items()},
                        examples={p: v[:3] for p, v in hits.items()})
        print(num, res[num])
    json.dump(dict(wmax=wmax, T=T, pmax=pmax, pre=pre, rules=res), open(out, "w"), indent=1)

if __name__ == "__main__":
    a = sys.argv[1:]
    main(int(a[0]), int(a[1]), int(a[2]), int(a[3]), a[4])
