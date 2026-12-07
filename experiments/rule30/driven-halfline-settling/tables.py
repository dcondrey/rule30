"""Print the tables RESULTS.md quotes, straight from the recorded JSON."""
from __future__ import annotations
import glob, json


def neck(w):
    return min(w[i:] + w[:i] for i in range(len(w)))


def q_eff(n, qmax, drop=0.2, reps=10):
    return min(qmax, int((n - int(n * drop)) // reps))


def main():
    cs = json.load(open("census-settling.json"))
    print(f"## C1  empty seed, T = {cs['T']}")
    for rule in cs["rules"]:
        rows = [r for r in cs["rows"] if r["rule"] == rule]
        print(f"\nrule {rule}")
        print("| p | (word,phase) | settle on Z | q_eff range | periods on Z | "
              "necklaces with every phase settling |")
        print("|---|---|---|---|---|---|")
        for p in range(2, 9):
            cur = [r for r in rows if r["p"] == p]
            s = [r for r in cur if r["period_Z"] is not None]
            qe = sorted({q_eff(r["n_Z"], r["qmax"]) for r in cur})
            by = {}
            for r in cur:
                by.setdefault(neck(r["w"]), []).append(r)
            surv = sorted(n for n, v in by.items()
                          if all(x["period_Z"] is not None for x in v))
            print(f"| {p} | {len(cur)} | {len(s)} | {qe[0]}-{qe[-1]} | "
                  f"{sorted({r['period_Z'] for r in s}) if s else '-'} | "
                  f"{len(surv)}/{len(by)}"
                  + (f" ({', '.join(surv)})" if surv else "") + " |")

    print(f"\n## C2b  every seed of width <= 12 in its own right")
    for path in sorted(glob.glob("census-settling-seeded*.json")):
        d = json.load(open(path))
        print(f"\n{path}  T = {d['T']}, widths <= {d['wbits']}, "
              f"{1 << d['wbits']} seeds per word")
        print("| rule | word | seeds with no period <= q_eff | periods seen |")
        print("|---|---|---|---|")
        for r in d["rows"]:
            print(f"| {r['rule']} | {r['w']} | {r['n_none']}/{r['n_R']} | "
                  f"{r['periods'][:8]} |")

    print("\n## C2  forgetting on Z(c), column 1 against the empty seed")
    for path in ("census-forgetting.json", "census-forgetting-sampled.json"):
        try:
            d = json.load(open(path))
        except FileNotFoundError:
            continue
        print(f"\n{path}  T = {d['T']}, widths <= {d['wbits']}, "
              f"{'exhaustive' if not d['nsample'] else str(d['nsample']) + ' sampled'}")
        print("| rule | p | (word,phase) | all forget before 0.75T | "
              "with a late disagreement | late frequency on Z |")
        print("|---|---|---|---|---|---|")
        for rule in d["rules"]:
            for p in sorted({r["p"] for r in d["rows"] if r["rule"] == rule}):
                cur = [r for r in d["rows"] if r["rule"] == rule and r["p"] == p]
                bad = [r for r in cur if r["n_late_disagree"]]
                fr = sorted({f for r in bad for f in r["late_freq_Z"]})
                print(f"| {rule} | {p} | {len(cur)} | {len(cur)-len(bad)} | "
                      f"{len(bad)} | "
                      f"{('%.3f-%.3f' % (fr[0], fr[-1])) if fr else '-'} |")

    print("\n## C3  column-1 density, second half, T = 16384")
    dl = json.load(open("density-latch.json"))
    print("| rule | min | max | mean | words with density 0 |")
    print("|---|---|---|---|---|")
    for rule in (30, 210, 90):
        v = [r["dens_second_half"][0] for r in dl["rows"] if r["rule"] == rule]
        print(f"| {rule} | {min(v):.4f} | {max(v):.4f} | {sum(v)/len(v):.4f} | "
              f"{sum(1 for x in v if x == 0)} |")
    print("\nlatch:", json.dumps(dl["latch"]))

    print("\n## C5  robust shield certificate")
    print("| j | rule | word | onset | cycle | reachable-set sizes | "
          "column 1 forced |")
    print("|---|---|---|---|---|---|---|")
    for path in ("shield-certificate-j10.json", "shield-certificate-j14.json",
                 "shield-certificate-j16.json", "shield-certificate-j18.json",
                 "shield-certificate-j20.json"):
        try:
            d = json.load(open(path))
        except FileNotFoundError:
            continue
        for r in d["rows"]:
            print(f"| {r['j']} | {r['rule']} | {r['w']} | {r['onset']} | "
                  f"{r['cycle_len']} | {r.get('cycle_set_sizes')} | "
                  f"{r['forced']} |")

    try:
        rw = json.load(open("recheck-witnesses.json"))
    except FileNotFoundError:
        return
    print(f"\n## recheck of recorded non-settling seeds at T = {rw['T']}")
    still = [r for r in rw["rows"] if r["period_Z"] is None]
    print(f"{len(still)} of {len(rw['rows'])} still show no period <= q_eff")
    print("| rule | word | seed | n_Z | q_eff | period on Z |")
    print("|---|---|---|---|---|---|")
    for r in rw["rows"]:
        print(f"| {r['rule']} | {r['w']} | {r['R']} | {r['n_Z']} | "
              f"{r['q_eff']} | {r['period_Z']} |")


if __name__ == "__main__":
    main()
