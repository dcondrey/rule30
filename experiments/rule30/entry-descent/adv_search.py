"""Adversarial search for seeds with many bad events at widths beyond the exhaustive range.

1. Relay family: N(E^m(y)) with E(y) = 50 + 128 y (prepends P = 0100110), y < 2^8, m <= 16.
2. Hill climbing on N at fixed width w (top bit kept set): random restarts, 1-3 bit flips,
   accept if N does not drop; seeded also with high-N words from adv_budget_W22.json and their
   concatenations. Weak (plateaus on N = 0); kept as a baseline.
3. Beam search on width: from all seeds of width 12, each step forms the children y | (b << w)
   (append a far cell) and (y << 1) | b (prepend a wall cell), keeps the BEAM seeds of
   the new width with the largest N, up to width WMAX. Its maxima at widths <= 26 are compared
   with the exhaustive maxima of adv_budget_W26.json to gauge how close it gets.
4. Annealed climb at widths 28..96 started from the exhaustive argmax seeds of widths 21..26
   (accepts a drop of 1 with probability 0.03).
All give lower bounds on maxN(w) only, and weak ones: the plain climb finds 23 at width 24
against the exhaustive 36.
Writes adv_search.json.
"""
import json
import random
import sys
import time
from multiprocessing import Pool

from adv_lib import HERE, run


def E(y):
    return 50 + 128 * y


def score(y):
    bad, e, _ = run(y, cap=20000)
    if e is None:
        return 10 ** 9, None, len(bad)
    return len(bad), e, bad[-1] if bad else -1


def climb(args):
    w, starts, iters, sd, anneal = args
    rng = random.Random(sd)
    top = 1 << (w - 1)
    best = (-1, 0, None, None)
    for st in starts:
        y = (st & (top - 1)) | top
        n, e, lb = score(y)
        for _ in range(iters):
            z = y
            for _ in range(rng.randint(1, 3)):
                z ^= 1 << rng.randrange(w - 1)
            m, f, lz = score(z)
            if m >= n or (m == n - 1 and rng.random() < anneal):
                y, n, e, lb = z, m, f, lz
            if n > best[0]:
                best = (n, y, e, lb)
    return dict(width=w, N=best[0], seed=best[1], entry=best[2], last_bad=best[3])


def pool_map(workers, f, xs):
    with Pool(workers) as pool:
        return pool.map(f, xs)


def main():
    t0 = time.time()
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    iters = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    out = {}
    rel = []
    for y in range(256):
        z, row = y, []
        for m in range(17):
            n, e, _ = score(z)
            row.append(n)
            z = E(z)
        rel.append(dict(y=y, N_by_m=row))
    out["relay_max_N_by_m"] = [max(r["N_by_m"][m] for r in rel) for m in range(17)]
    out["relay_rows_growing"] = [r for r in rel if r["N_by_m"][-1] > r["N_by_m"][0]][:40]
    out["relay_any_growth_in_m"] = any(r["N_by_m"][m] > r["N_by_m"][m - 1] for r in rel for m in range(2, 17))

    bud = json.loads((HERE / "adv_budget_W22.json").read_text())
    hi = []
    for w, p in bud["per_width"].items():
        if int(w) >= 10:
            hi += p["argmax"][:3]
    rng = random.Random(7)
    tasks = []
    for w in (24, 28, 32, 40, 48, 64, 96, 128):
        for r in range(6):
            starts = [rng.getrandbits(w) for _ in range(2)]
            a, b = rng.choice(hi), rng.choice(hi)
            starts.append(a | (b << a.bit_length()))
            starts.append(rng.choice(hi) << rng.randrange(max(1, w - 22)))
            tasks.append((w, starts, iters, rng.getrandbits(32), 0.0))
    with Pool(workers) as pool:
        res = pool.map(climb, tasks)
    bw = {}
    for r in res:
        if r["width"] not in bw or r["N"] > bw[r["width"]]["N"]:
            bw[r["width"]] = r
    out["climb_best_by_width"] = bw
    out["climb_all"] = res
    out["iters_per_start"] = iters

    ex = HERE / "adv_budget_W26.json"
    top = [a for w in range(21, 27) for a in json.loads(ex.read_text())["per_width"][str(w)]["argmax"][:2]]
    tasks = [(w, [t], 6 * iters, rng.getrandbits(32), 0.03) for w in (28, 32, 40, 48, 64, 96) for t in top]
    res2 = pool_map(workers, climb, tasks)
    bw2 = {}
    for r in res2:
        if r["width"] not in bw2 or r["N"] > bw2[r["width"]]["N"]:
            bw2[r["width"]] = r
    out["anneal_from_W26_maxima"] = dict(starts=top, iters=6 * iters, accept_drop1_prob=0.03, best_by_width=bw2)
    for w, r in sorted(bw2.items()):
        print("anneal", w, r, flush=True)

    BEAM, WMAX = 3000, 128
    beam = list(range(1 << 11, 1 << 12))
    with Pool(workers) as pool:
        Ns = pool.map(score, beam, chunksize=64)
        beam_best = {}
        w = 12
        while w < WMAX:
            kids = set()
            for y in beam:
                for b in (0, 1):
                    kids.add(y | (b << w) | (1 << w))
                    kids.add((y << 1) | b)
            kids = sorted(k for k in kids if k.bit_length() == w + 1)
            sc = pool.map(score, kids, chunksize=64)
            order = sorted(range(len(kids)), key=lambda i: (-sc[i][0], kids[i]))[:BEAM]
            beam = [kids[i] for i in order]
            w += 1
            i0 = order[0]
            beam_best[w] = dict(N=sc[i0][0], seed=kids[i0], entry=sc[i0][1], last_bad=sc[i0][2])
            print("beam", w, beam_best[w], flush=True)
    out["beam"] = dict(size=BEAM, best_by_width=beam_best)
    if ex.exists():
        exh = json.loads(ex.read_text())["per_width"]
        out["beam_vs_exhaustive"] = {w: (beam_best[w]["N"], exh[str(w)]["maxN"]) for w in range(13, 27)}
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "adv_search.json").write_text(json.dumps(out, indent=1) + "\n")
    print("relay max N by m", out["relay_max_N_by_m"], "growth", out["relay_any_growth_in_m"])
    for w, r in sorted(bw.items()):
        print(w, r)
    print("beam_vs_exhaustive", out.get("beam_vs_exhaustive"))
    print("seconds", out["seconds"])


if __name__ == "__main__":
    main()
