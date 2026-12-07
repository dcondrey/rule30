"""Right-cone sieve over the open primitive necklaces of one period (13 by default) (PREREGISTRATION.md).

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B sweep.py RULE TMAX WORKERS OUT [PERIOD=13]
Imports analyse() from ../two-sided-pin-sieve/cones.py unchanged and writes OUT here.
"""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-sided-pin-sieve"))
from common import catalog_exclusion, necklaces  # noqa: E402
from cones import analyse  # noqa: E402



def analyse_retry(job):
    """cones.analyse asserts that moduli 2p and 3p add nothing; that check counts shifted copies T + p, T + 2p of each
    least forced depth T, which fall past the horizon when T > Tmax - 2p.  On that assertion only, rerun at Tmax + 2p."""
    rule, w, Tmax = job
    for _ in range(6):
        try:
            r = analyse((rule, w, Tmax))
            r["Tmax_used"] = Tmax
            return r
        except AssertionError as e:
            if str(e) != w:
                raise
            Tmax += 2 * len(w)
    raise RuntimeError(w)


def open_words(P):
    tails = json.loads((HERE.parent / "tail-capture-families" / "new-necklaces.json").read_text())["necklaces"]
    ws = necklaces(P)
    ex = {w: catalog_exclusion(w) for w in ws if catalog_exclusion(w)}
    ex.update({w: "tail-capture-families" for w in ws if w in tails})
    return ws, ex, [w for w in ws if w not in ex]


def main():
    rule, Tmax, workers, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    P = int(sys.argv[5]) if len(sys.argv) > 5 else 13
    ws, ex, op = open_words(P)
    print("necklaces", len(ws), "excluded", len(ex), "open", len(op), flush=True)
    res, t0 = {}, time.time()
    with Pool(workers) as pool:
        for r in pool.imap_unordered(analyse_retry, [(rule, w, Tmax) for w in op]):
            res[r["word"]] = r
            with open(HERE / (out + "l"), "a") as fh:
                fh.write(json.dumps(r) + "\n")
            if r["all_sensitive_residues_forced"]:
                print("FULL", r["word"], r["residues"][str(P)], flush=True)
    summary = {"necklaces": len(ws), "excluded_before": len(ex), "open": len(op),
               "with_any_forced_time": sum(1 for r in res.values() if r["forced_times_count"]),
               "fully_forced": sorted(w for w, r in res.items() if r["all_sensitive_residues_forced"]),
               "seconds": round(time.time() - t0, 1),
               "retried": sorted((w, r["Tmax_used"]) for w, r in res.items() if r["Tmax_used"] != Tmax)}
    print(json.dumps(summary), flush=True)
    (HERE / out).write_text(json.dumps({"date": "2026-10-14", "period": P, "rule": rule, "Tmax": Tmax, "excluded_before": ex,
                                        "summary": summary, "words": {w: res[w] for w in sorted(res)}}, indent=1) + "\n")


if __name__ == "__main__":
    main()
