"""Summarise census01 record files: eventual visible-response classes, transients, defects, and
entry into the pattern-safe window sets of safe01.py.

usage: uv run --offline --no-project --with numpy python summarize01.py OUT.json K NPYDIR D_LIST REC.bin [REC.bin ...]
  K       horizon in blocks used by census01
  NPYDIR  directory holding safe01_D{D}_union.npy and the safe01_D{D}.json pattern lists
  D_LIST  comma-separated window widths to test for safe-set entry (each <= 32), or "-" for none
"""
import json
import sys

import numpy as np

from records01 import load

CPS_LABEL = ["0", "32", "128", "512", "K/2", "K-32"]


def word_str(w, p):
    return "".join(str((int(w) >> i) & 1) for i in range(p))


def neck(s):
    return min(s[i:] + s[:i] for i in range(len(s)))


def main():
    out_path, K, npydir, dlist = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    r = np.concatenate([load(f) for f in sys.argv[5:]])
    r = r[np.argsort(r["seed"], kind="stable")]
    N = len(r)
    res = {"records": N, "K_blocks": K, "time_steps": 2 * K,
           "criterion": "least p <= 64 with rho_k = rho_(k+p) for all k in [K/2, K-p); undetermined if none"}
    per = r["period"].astype(np.int64)
    det = per > 0
    res["determined"] = int(det.sum())
    res["undetermined"] = int((~det).sum())
    classes = {}
    for p, w in zip(per[det], r["word"][det]):
        key = word_str(w, int(p))
        classes[key] = classes.get(key, 0) + 1
    res["eventual_word_classes"] = dict(sorted(classes.items(), key=lambda kv: -kv[1]))
    pre = r["preperiod"][det].astype(np.int64)
    if len(pre):
        res["preperiod_quantiles_0_25_50_75_90_99_100"] = [int(np.quantile(pre, q)) for q in
                                                            (0, .25, .5, .75, .9, .99, 1)]
        order = np.argsort(-r["preperiod"].astype(np.int64) * det)[:10]
        res["longest_transients"] = [{"seed": hex(int(r["seed"][i])), "preperiod_blocks": int(r["preperiod"][i]),
                                      "period": int(per[i]), "word": word_str(r["word"][i], int(per[i]))}
                                     for i in order if det[i]]
    # per exact width
    width = np.array([int(s).bit_length() for s in r["seed"]])
    res["by_width"] = {int(w): {"seeds": int((width == w).sum()), "determined": int((det & (width == w)).sum())}
                       for w in np.unique(width)}
    # defects relative to the dominant period-5 regime
    s5 = r["slips5"].astype(np.int64)
    ls5 = r["last_slip5"].astype(np.int64)
    und = ~det
    if und.any():
        res["undetermined_slips5_quantiles_0_50_90_100"] = [int(np.quantile(s5[und], q)) for q in (0, .5, .9, 1)]
        res["undetermined_last_slip5_quantiles_0_1_50_100"] = [int(np.quantile(ls5[und], q)) for q in (0, .01, .5, 1)]
        res["undetermined_last_slip5_in_final_quarter_fraction"] = float((ls5[und] > 3 * K // 4).mean())
        res["undetermined_ones_density_quantiles_0_50_100"] = [float(np.quantile(r["ones"][und] / K, q))
                                                               for q in (0, .5, 1)]
    if det.any():
        res["determined_ones_density_quantiles_0_50_100"] = [float(np.quantile(r["ones"][det] / K, q))
                                                             for q in (0, .5, 1)]
    zero = r[r["seed"] == 0]
    if len(zero):
        z = zero[0]
        res["seed_0"] = {"period": int(z["period"]), "preperiod": int(z["preperiod"]), "ones": int(z["ones"]),
                         "slips5": int(z["slips5"]), "last_slip5": int(z["last_slip5"])}
    # safe-set entry
    if dlist != "-":
        res["safe_entry"] = {}
        for D in [int(x) for x in dlist.split(",")]:
            union = np.load(f"{npydir}/safe01_D{D}_union.npy")
            pats = json.load(open(f"{npydir}/safe01_D{D}.json"))["patterns_tested"]
            mask = (1 << D) - 1
            first = np.full(N, -1)
            for c in range(6):
                inn = union[r["win"][:, c] & mask] > 0
                first[(first < 0) & inn] = c
            entered = first >= 0
            # soundness cross-check: an entered seed must have the safe pattern as its eventual word
            pid = union[r["win"][:, 5] & mask].astype(np.int64)
            bad = 0
            for i in np.flatnonzero(entered):
                a = pats[pid[i] - 1] if pid[i] else None
                if a is None or not det[i] or len(a) != int(per[i]) or neck(word_str(r["word"][i], len(a))) != a:
                    bad += 1
            res["safe_entry"][str(D)] = {
                "entered_by_block_K-32": int(entered.sum()),
                "first_checkpoint_hit": {CPS_LABEL[c]: int((first == c).sum()) for c in range(6)},
                "determined_but_not_entered": int((det & ~entered).sum()),
                "entered_inconsistent_with_trace": bad,
                "entered_patterns": {pats[k - 1]: int((pid[entered] == k).sum()) for k in np.unique(pid[entered]) if k},
            }
    # final-window strongly connected component (scc01.py), and first checkpoint inside it
    if dlist != "-":
        res["final_component"] = {}
        for D in [int(x) for x in dlist.split(",")]:
            try:
                lab = np.load(f"{npydir}/scc01_D{D}_labels.npy")
                comps = json.load(open(f"{npydir}/scc01_D{D}.json"))["nontrivial_sccs"]
            except FileNotFoundError:
                continue
            mask = np.uint32((1 << D) - 1)
            fin = lab[(r["win"][:, 5] & mask).astype(np.int64)]
            tally = {}
            for c in comps:
                m = fin == c["label"]
                if not m.any():
                    continue
                first = np.full(N, -1)
                for cp in range(6):
                    inn = lab[(r["win"][:, cp] & mask).astype(np.int64)] == c["label"]
                    first[(first < 0) & inn & m] = cp
                tally[f"size {c['size']} pattern {c['cell1_by_cyclic_class']}"] = {
                    "seeds": int(m.sum()), "determined": int((m & det).sum()),
                    "first_checkpoint_inside": {CPS_LABEL[cp]: int((first == cp).sum()) for cp in range(6)}}
            tally["not_in_nontrivial_scc"] = int((~np.isin(fin, [c["label"] for c in comps])).sum())
            res["final_component"][str(D)] = tally
    json.dump(res, open(out_path, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("by_width",)}, indent=1)[:6000])


if __name__ == "__main__":
    main()
