"""Period eight: are the 22 non-settling necklaces slow settlers at a longer horizon?

One non-settling phase of each, empty seed, T = 2^18, in parallel.
A verdict is "no period <= q_eff with preperiod at most 0.2 T", never aperiodicity.
"""
from __future__ import annotations
import json
from multiprocessing import Pool
from halfline import run_halfline, min_eventual_period


def neck(w):
    return min(w[i:] + w[:i] for i in range(len(w)))


T = 1 << 18
QMAX = 4096


def probe(word):
    ww = tuple(int(c) for c in word)
    col = run_halfline(lambda t, ww=ww: ww[t % 8], T, 30, 1)[0]
    z = [col[t] for t in range(T) if ww[t % 8] == 0]
    qe = min(QMAX, (len(z) - int(len(z) * 0.2)) // 10)
    return {"phase_word": word, "necklace": neck(word), "n_Z": len(z),
            "q_eff": qe, "period_Z": min_eventual_period(z, QMAX)}


def main():
    d = json.load(open("census-settling.json"))
    r30 = [r for r in d["rows"] if r["rule"] == 30 and r["p"] == 8]
    by = {}
    for r in r30:
        by.setdefault(neck(r["w"]), []).append(r)
    words = [next(x["w"] for x in v if x["period_Z"] is None)
             for n, v in sorted(by.items())
             if any(x["period_Z"] is None for x in v)]
    print(f"non-surviving period-eight necklaces: {len(words)}; T = {T}", flush=True)
    with Pool(9) as pool:
        out = pool.map(probe, words)
    still = sum(1 for r in out if r["period_Z"] is None)
    for r in sorted(out, key=lambda r: r["necklace"]):
        print(f"  {r['phase_word']}  n_Z={r['n_Z']:7d} q_eff={r['q_eff']:5d} "
              f"period_Z={r['period_Z']}")
    print(f"\n{still} of {len(out)} still show no period <= q_eff at T = 2^18")
    json.dump({"T": T, "qmax": QMAX, "rows": out},
              open("recheck-p8-nonsurvivors.json", "w"), indent=1)


if __name__ == "__main__":
    main()
