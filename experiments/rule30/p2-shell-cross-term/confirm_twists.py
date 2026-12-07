"""Confirmatory test of PREREGISTRATION.md section 5 (twisted Q values)."""
import json
import pathlib

import analyze
import posthoc_null

HERE = pathlib.Path(__file__).resolve().parent


def main():
    null = sorted(posthoc_null.stats_from(HERE / f"levels/{d}/iid_{s}.txt")["Q"]
                  for d in ("posthoc", "posthoc_tm") for s in range(1001, 1201))
    p10, med = null[len(null) // 10 - 1], (null[199] + null[200]) / 2
    out = dict(null_n=len(null), null_p10=p10, null_median=med, twists={})
    for tw in ("alt", "rs", "p3"):
        st = analyze.stats(analyze.load(f"twist_{tw}")[0])
        out["twists"][tw] = dict(Q=st["Q"], maxabsz=st["maxabsz"], zbar=st["zbar"],
                                 frac_null_le=sum(q <= st["Q"] for q in null) / len(null))
    qs = [v["Q"] for v in out["twists"].values()]
    out["verdict"] = ("confirmed" if all(q <= p10 for q in qs)
                      else "killed" if sum(q > med for q in qs) >= 2 else "inconclusive")
    print(json.dumps(out, indent=1))
    (HERE / "confirm-twists.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
