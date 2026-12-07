"""Step 2b: wall-map lifetime census under the strengthened pins, against the centre-one pins alone.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with numpy python -B census.py \
           NBITS [cones.json] [out.json] [word,word,...|all] [new]

Bit j of x is cell -(j+1).  Rule 30 on the left half under the centre c:
H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR c(1 - low(x)).  The pin at time t fixes low(x_t) = x_(-1)(t):
1 XOR c(t+1) at a centre-one time, c(t+1) XOR v at a centre-zero time whose residue is right-forced to x_1 = v.
The lifetime of x is the first t at which a pin fails (checked before step t), from schedule position 0 of the
canonical rotation; one starting position suffices because the onset is chosen in the centre's periodic regime
after the right-cone delay (../tp3-001-forced-phase/RESULTS.md Lemma 2).  For each word with a forced residue,
reports L(n) = max lifetime over x < 2^n for n <= NBITS under both schedules, and the survivor counts.
With the final argument "new" only the strengthened schedule is run.  Writes census.json (or the named output).
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
U = np.uint64
ONE = U(1)
CAP = 100000


def pins_for(word, forced_res):
    p = len(word)
    pins = {}
    for t in range(p):
        c, cn = int(word[t]), int(word[(t + 1) % p])
        if c == 1:
            pins[t] = 1 ^ cn
        elif t in forced_res:
            pins[t] = cn ^ forced_res[t]
    return pins


def lifetime_int(x, t, word, pins):
    p = len(word)
    while t < CAP:
        q = pins.get(t % p)
        if q is not None and (x & 1) != q:
            return t
        c = int(word[t % p])
        x = (x >> 1) ^ (x | (x << 1)) ^ (c & (1 - (x & 1)))
        t += 1
    return None


def census(word, pins, n_bits):
    p = len(word)
    x = np.arange(1 << n_bits, dtype=U)
    idx = np.arange(1 << n_bits, dtype=np.int64)
    death = np.full(1 << n_bits, -1, dtype=np.int64)
    horizon = 62 - n_bits
    alive = []
    t = 0
    while t < horizon and x.size:
        q = pins.get(t % p)
        if q is not None:
            ok = (x & ONE) == U(q)
            death[idx[~ok]] = t
            x, idx = x[ok], idx[ok]
        alive.append(int(x.size))
        c = int(word[t % p])
        y = (x >> ONE) ^ (x | (x << ONE))
        if c:
            y ^= (x & ONE) ^ ONE
        x = y
        t += 1
    immortal = []
    for i, v in zip(idx.tolist(), x.tolist()):
        lt = lifetime_int(int(v), t, word, pins)
        if lt is None:
            immortal.append(i)
            lt = CAP
        death[i] = lt
    L = []
    for n in range(n_bits + 1):
        seg = death[: 1 << n]
        L.append(int(seg.max()))
    return {"L": L, "argmax_full": int(np.argmax(death)), "alive_first_steps": alive[:64],
            "immortal_at_cap": immortal[:10], "immortal_count": len(immortal)}


def analyse(args):
    word, forced_res, n_bits, new_only = args
    t0 = time.time()
    new = census(word, pins_for(word, forced_res), n_bits)
    old = {"L": [0], "immortal_count": 0} if new_only else census(word, pins_for(word, {}), n_bits)
    p = len(word)
    nz = sum(1 for ch in word if ch == "0")
    return {"word": word, "p": p, "pins_new_per_period": len(pins_for(word, forced_res)),
            "pins_old_per_period": p - nz, "new": new, "old": old,
            "ratio_at_n": round(new["L"][-1] / max(old["L"][-1], 1), 3), "seconds": round(time.time() - t0, 1)}


def main():
    n_bits = int(sys.argv[1])
    src = sys.argv[2] if len(sys.argv) > 2 else "cones.json"
    out_path = HERE / (sys.argv[3] if len(sys.argv) > 3 else "census.json")
    only = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] != "all" else None
    new_only = len(sys.argv) > 5 and sys.argv[5] == "new"
    cones = json.loads((HERE / src).read_text())
    jobs = []
    for w, r in cones["words"].items():
        res = r["residues"][str(r["p"])]
        fr = {int(k): v["value"] for k, v in res.items() if v is not None}
        if not fr or (only and w not in only):
            continue
        jobs.append((w, fr, n_bits, new_only))
    out = {}
    t0 = time.time()
    with Pool(9) as pool:
        for r in pool.imap_unordered(analyse, jobs):
            out[r["word"]] = r
            print(r["word"], "L_new", r["new"]["L"][-1], "L_old", r["old"]["L"][-1], "immortal",
                  r["new"]["immortal_count"], r["old"]["immortal_count"], f"{r['seconds']}s", flush=True)
    summary = {"words": len(out), "n_bits": n_bits, "seconds": round(time.time() - t0, 1),
               "any_immortal_new": sorted(w for w, r in out.items() if r["new"]["immortal_count"])}
    print(json.dumps(summary))
    out_path.write_text(json.dumps({"date": "2026-10-07", "summary": summary,
                                    "words": {w: out[w] for w in sorted(out, key=lambda w: (len(w), w))}},
                                   indent=None, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
