"""Entry census of every width-W right seed into the cap families at 0011 or 0001, on Python ints.

Families (leftmost = x_1): 0011: A^m X, 000 A^m X, B^m Y with A = 0100000, B = 1111110;
0001: D^m Z, 0 D^m Z with D = 0010000, Z = {2u : u in X}; caps from caps.json, all checked by
family_check.py. A seed whose phase-zero prefix lies in a family member at a time 4k has x_1 on
the zero set fixed from then on, whatever its tail. Usage: family_census.py WORD W [T] [workers].
Writes family_census_<WORD>_W<W>.json with every non-entering seed, the latest entry and counts.
"""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAPS = {c["name"]: c for c in json.loads((HERE / "caps.json").read_text())}
DRIVES = {"0011": (0, 0, 1, 1), "0001": (0, 0, 0, 1)}


def wint(s):
    return sum(int(ch) << i for i, ch in enumerate(s))


X = (frozenset(CAPS["X"]["states"]), 14)
Y = (frozenset(CAPS["Y"]["states"]), 13)
Z = (frozenset(2 * u for u in CAPS["X"]["states"]), 15)
FAMS = {"0011": [("", "0100000", X, "A*X"), ("000", "0100000", X, "000A*X"), ("", "1111110", Y, "B*Y")],
        "0001": [("", "0010000", Z, "D*Z"), ("0", "0010000", Z, "0D*Z")]}


def member(row, fams):
    for pre, rep, (cap, L), name in fams:
        r = row
        if pre:
            if r & ((1 << len(pre)) - 1) != wint(pre):
                continue
            r >>= len(pre)
        b, m = wint(rep), 0
        while True:
            if r & ((1 << L) - 1) in cap:
                return name, m
            if r & 127 != b:
                break
            r >>= 7
            m += 1
    return None


def run(args):
    word, lo, hi, T = args
    drive, fams = DRIVES[word], FAMS[word]
    never, latest, arg, counts = [], -1, -1, {}
    for seed in range(lo, hi):
        row, hit = seed, None
        for t in range(T):
            if t % 4 == 0:
                hit = member(row, fams)
                if hit:
                    break
            row = ((row << 1) | drive[t % 4]) ^ (row | (row >> 1))
        if hit is None:
            never.append(seed)
            continue
        key = f"{hit[0]} m={hit[1]}"
        counts[key] = counts.get(key, 0) + 1
        if t > latest:
            latest, arg = t, seed
    return never, latest, arg, counts


def main():
    word, W = sys.argv[1], int(sys.argv[2])
    T = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    n = 1 << W
    step = max(1, n // (workers * 16))
    jobs = [(word, lo, min(lo + step, n), T) for lo in range(0, n, step)]
    t0 = time.time()
    with Pool(workers) as pool:
        parts = pool.map(run, jobs, chunksize=1)
    never = sorted(s for p in parts for s in p[0])
    best = max(parts, key=lambda p: p[1])
    counts = {}
    for p in parts:
        for k, v in p[3].items():
            counts[k] = counts.get(k, 0) + v
    out = dict(word=word, W=W, T=T, seeds=n, never_entered=len(never), never_list=never[:200],
               latest_entry=best[1], argmax=best[2], counts=dict(sorted(counts.items())), seconds=round(time.time() - t0, 1))
    print(json.dumps({k: v for k, v in out.items() if k != "never_list"}), flush=True)
    (HERE / f"family_census_{word}_W{W}.json").write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
