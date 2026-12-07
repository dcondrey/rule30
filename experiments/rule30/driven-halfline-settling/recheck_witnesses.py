"""Re-run every recorded non-settling seed at T = 2^16 before a word is removed.

A seed whose trace has no short period at T = 8192 may simply be a slow settler.
Reported as "no period <= q_eff with preperiod at most 0.2 T", never as aperiodic.
"""
from __future__ import annotations
import argparse, glob, json, os, time
from halfline import min_eventual_period
from census_settling_seeded import trace_Z


def q_eff(n, qmax, drop=0.2, reps=10):
    return min(qmax, int((n - int(n * drop)) // reps))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-T", type=int, default=1 << 16)
    ap.add_argument("--json", default="recheck-witnesses.json")
    a = ap.parse_args()
    seen, out = set(), []
    t0 = time.time()
    for path in sorted(glob.glob("census-settling-seeded*.json")):
        d = json.load(open(path))
        for r in d["rows"]:
            for R in r["none_examples"]:
                key = (r["rule"], r["w"], R)
                if key in seen:
                    continue
                seen.add(key)
                ww = tuple(int(ch) for ch in r["w"])
                z = trace_Z(ww, a.T, r["rule"], R, d["wbits"])
                qm = max(512 * r["p"], 4096)
                q = min_eventual_period(z, qm)
                rec = {"source": os.path.basename(path), "rule": r["rule"],
                       "p": r["p"], "w": r["w"], "R": R, "wbits": d["wbits"],
                       "T": a.T, "n_Z": len(z), "q_eff": q_eff(len(z), qm),
                       "period_Z": q}
                out.append(rec)
                print(f"{rec['source']} rule {rec['rule']:3d} w={rec['w']:9s} "
                      f"R={R:6d} n_Z={rec['n_Z']:6d} q_eff={rec['q_eff']:5d} "
                      f"period_Z={q}  [{time.time()-t0:.0f}s]", flush=True)
    still = [r for r in out if r["period_Z"] is None]
    print(f"\n{len(still)} of {len(out)} witnesses still show no period "
          f"<= q_eff at T={a.T}")
    json.dump({"T": a.T, "rows": out}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
