"""Step 1e: deeper cones on the free residues that no random row (depth 400) and no seed of width <= 14 (depth 1500)
separates, for the words all of whose free residues are of that kind (the only words a deeper cone could close).

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B deep_cones.py \
           DEPTHS LIMIT [out.json]
DEPTHS is a comma list of target depths (e.g. 240,300,400); LIMIT a per-query time limit in seconds.

Constancy is monotone along a residue class (forced at T implies forced at T + p, because the row at time p is again
a right row under the same drive phase), so each class is tested at the deepest time <= each target depth, on a
formula built to that depth (cones.cone_formula), with CaDiCaL under the time limit.  SAT (a row with the other
value) leaves the class free through that depth; UNSAT forces it, and a binary search below finds the least depth;
a timeout is recorded as such.  Writes deep-cones.json.
"""
from __future__ import annotations

import json
import sys
import threading
import time
from multiprocessing import Pool
from pathlib import Path

from pysat.solvers import Solver

from cones import cone_formula, simulate_x1

HERE = Path(__file__).resolve().parent


def query(word, T, v, limit):
    clauses, x1 = cone_formula(30, word, T)
    with Solver(name="cadical195", bootstrap_with=clauses) as s:
        timer = threading.Timer(limit, s.interrupt)
        timer.start()
        res = s.solve_limited(assumptions=[x1[T] if v == 0 else -x1[T]], expect_interrupt=True)
        timer.cancel()
    return {True: "free", False: "forced", None: "timeout"}[res]


def analyse(args):
    word, r, depths, limit = args
    t0 = time.time()
    p = len(word)
    _, _, ev = simulate_x1(30, word, max(depths), K=2)
    out = {"word": word, "residue": r, "ladder": []}
    for D in depths:
        T = r + ((D - r) // p) * p
        v = int(ev[T])
        st = query(word, T, v, limit)
        out["ladder"].append({"T": T, "value": v, "status": st})
        if st != "free":
            break
    last = out["ladder"][-1]
    if last["status"] == "forced":
        lo, hi = 0, (last["T"] - r) // p
        prev_free = [e["T"] for e in out["ladder"] if e["status"] == "free"]
        if prev_free:
            lo = (max(prev_free) - r) // p + 1
        while lo < hi:
            mid = (lo + hi) // 2
            st = query(word, r + mid * p, int(ev[r + mid * p]), limit)
            if st == "forced":
                hi = mid
            elif st == "free":
                lo = mid + 1
            else:
                out["least_depth_search_timeout_at"] = r + mid * p
                break
        out["least_forced_depth_found"] = r + hi * p
        out["value"] = int(ev[r + hi * p])
    out["seconds"] = round(time.time() - t0, 1)
    return out


def main():
    depths = [int(x) for x in sys.argv[1].split(",")]
    limit = float(sys.argv[2])
    out_path = HERE / (sys.argv[3] if len(sys.argv) > 3 else "deep-cones.json")
    cones = json.loads((HERE / "cones.json").read_text())
    probe = json.loads((HERE / "seed-probe.json").read_text())["summary"]["residues_with_no_late_disagreement"]
    jobs = []
    targets = []
    for w, rs in probe.items():
        r = cones["words"][w]
        free = [k for k, v in r["residues"][str(r["p"])].items() if v is None]
        if set(free) == set(rs):
            targets.append(w)
            jobs += [(w, int(k), depths, limit) for k in free]
    res = []
    with Pool(9) as pool:
        for o in pool.imap_unordered(analyse, jobs):
            res.append(o)
            print(json.dumps(o), flush=True)
    by_word = {}
    for o in res:
        by_word.setdefault(o["word"], {})[str(o["residue"])] = o
    closed = sorted(w for w, d in by_word.items() if all("least_forced_depth_found" in o for o in d.values()))
    summary = {"target_words": sorted(targets), "depths": depths, "limit_s": limit,
               "now_fully_forced": closed,
               "residues_forced": sum("least_forced_depth_found" in o for o in res),
               "residues_free": sum(o["ladder"][-1]["status"] == "free" for o in res),
               "residues_timeout": sum(o["ladder"][-1]["status"] == "timeout" for o in res)}
    print(json.dumps(summary))
    out_path.write_text(json.dumps({"date": "2026-10-07", "summary": summary, "words": by_word}, indent=1) + "\n")


if __name__ == "__main__":
    main()
