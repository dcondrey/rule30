"""Post-hoc (not pre-registered) null for screen Z: 200 further iid seeds.

Empirical tail probabilities of Q (mean z^2) and max|z| for the centre column
and the Thue-Morse twisted residual. Also the effective number of independent
z values, estimated from the null variance of Q.
"""
import json
import pathlib
import statistics

import analyze

HERE = pathlib.Path(__file__).resolve().parent
analyze_load = analyze.load


def stats_from(path):
    L = {}
    for line in open(path):
        f = line.split()
        if f[0] == "L":
            L[(int(f[1]), int(f[2]))] = (int(f[3]), int(f[4]))
    return analyze.stats(L)


def main():
    null = [stats_from(p) for p in sorted((HERE / "levels/posthoc").glob("iid_*.txt"))]
    out = dict(n_seeds=len(null))
    Qs = [s["Q"] for s in null]
    Ms = [s["maxabsz"] for s in null]
    zb = [s["zbar"] for s in null]
    out["null_Q_mean_sd"] = [statistics.mean(Qs), statistics.stdev(Qs)]
    out["null_zbar_mean_sd"] = [statistics.mean(zb), statistics.stdev(zb)]
    # var(mean z^2) = 2/n_eff under Gaussian z
    out["n_eff_from_Q"] = 2 / statistics.variance(Qs)
    for name in ("centre", "resid"):
        L, _ = analyze.load(name)
        s = analyze.stats(L)
        out[name] = dict(Q=s["Q"], maxabsz=s["maxabsz"], zbar=s["zbar"],
                         frac_null_Q_le=sum(q <= s["Q"] for q in Qs) / len(Qs),
                         frac_null_maxabsz_le=sum(m <= s["maxabsz"] for m in Ms) / len(Ms),
                         frac_null_zbar_ge=sum(z >= s["zbar"] for z in zb) / len(zb))
    print(json.dumps(out, indent=1))
    (HERE / "posthoc-null.json").write_text(json.dumps(out, indent=1) + "\n")



def joint():
    """Paired null: Q of an iid sequence and of the same sequence times Thue-Morse."""
    import statistics as st
    a = [stats_from(HERE / f"levels/posthoc/iid_{s}.txt")["Q"] for s in range(1001, 1201)]
    b = [stats_from(HERE / f"levels/posthoc_tm/iid_{s}.txt")["Q"] for s in range(1001, 1201)]
    qc = analyze.stats(analyze.load("centre")[0])["Q"]
    qr = analyze.stats(analyze.load("resid")[0])["Q"]
    out = dict(corr=st.correlation(a, b),
               frac_both_le=sum(x <= qc and y <= qr for x, y in zip(a, b)) / len(a),
               frac_x_le=sum(x <= qc for x in a) / len(a),
               frac_xtau_le=sum(y <= qr for y in b) / len(b))
    print(json.dumps(out, indent=1))
    (HERE / "posthoc-joint.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
    joint()
