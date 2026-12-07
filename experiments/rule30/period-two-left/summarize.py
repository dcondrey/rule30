"""Collect the text outputs of bl_census, junction_profile and cb_direct into the JSON artifacts.

usage: summarize.py SCRATCH_DIR
  reads  SCRATCH/c30.txt c31_46.txt c47_62.txt c63_70.txt   (bl_census, widths 1..70)
         SCRATCH/J16.txt J20.txt J26.txt J31.txt             (junction_profile escalation, |v| <= 12)
         SCRATCH/cbd_v1_8191.txt cbd_v1_big.txt              (cb_direct, v = "1")
         SCRATCH/X1_16.txt X1_31.txt X2_16.txt X2_20.txt X2_26.txt X5_16.txt X5_20.txt
                                                              (ether_profile: rho = 1, 01, 00001)
  writes bl_census.json, checkerboard_tails.json, ether_tails.json next to this script
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def census(S):
    rows = []
    for fn in ("c30.txt", "c31_46.txt", "c47_62.txt", "c63_70.txt"):
        p = os.path.join(S, fn)
        if not os.path.exists(p):
            continue
        for line in open(p):
            m = re.match(r"w=(\d+) N=(\d+) maxK=(\d+) free=(-?\d+) K-w=(-?\d+) nmax=(\d+) maxKhc5=(\d+) "
                         r"free_hc5=(-?\d+) argmax=([01]+) profile=([\d,]+)", line)
            if m:
                rows.append({"w": int(m[1]), "N_w": int(m[2]), "max_K": int(m[3]), "free": int(m[4]),
                             "K_minus_w": int(m[5]), "n_argmax": int(m[6]), "max_K_hc5": int(m[7]),
                             "free_hc5": int(m[8]), "argmax_seed": m[9],
                             "profile": [int(a) for a in m[10].split(",")]})
            elif line.startswith("capped=") and line.strip() != "capped=0":
                raise SystemExit(f"{fn}: {line.strip()}")
    rows.sort(key=lambda r: r["w"])
    best = -1
    for r in rows:
        best = max(best, r["max_K"])
        r["B_L"] = best          # max K over all seeds of width <= w
    return rows


def junction(S):
    words = {}
    for tau, fn in ((16, "J16.txt"), (20, "J20.txt"), (26, "J26.txt"), (31, "J31.txt")):
        for line in open(os.path.join(S, fn)):
            f = line.split()
            v, per, mx, nexc, jstar = f[0], int(f[1]), int(f[2]), int(f[3]), int(f[4].split("=")[1])
            jx = int(f[5].split("=")[1])
            hist = {k: int(c) for k, c in (x.split(":") for x in f[6:])}
            words[v] = {"tau": tau, "period": per, "modulus_j": per // 2, "max_excess": mx,
                        "exceptional_classes": nexc, "j_star": jstar, "j_exceptional": jx, "hist": hist}
    decided = {v: r for v, r in words.items() if r["exceptional_classes"] == 0}
    open_ = {v: r for v, r in words.items() if r["exceptional_classes"] > 0}
    return words, decided, open_


def main():
    S = sys.argv[1]
    rows = census(S)
    json.dump({"setting": "zero-wall half-line, (L1) at step k: s(2k+1,-1) = 1; K = first failing step; "
                          "N_w = width-w seeds with K >= ceil(w/2); free = max K - ceil(w/2); "
                          "hc5: also killed at s(2k,-4) = 1 or five consecutive s(2j,-1) = 1; "
                          "profile[f] = #{K >= ceil(w/2) + f}; B_L = max K over widths <= w",
               "widths": rows}, open(os.path.join(HERE, "bl_census.json"), "w"), indent=1)
    print(f"bl_census.json: widths {rows[0]['w']}..{rows[-1]['w']}")
    words, decided, open_ = junction(S)
    direct = [int(l.split()[2]) for l in open(os.path.join(S, "cbd_v1_8191.txt"))]
    big = [[int(a) for a in l.split()] for l in open(os.path.join(S, "cbd_v1_big.txt"))]
    out = {
        "family": "x = v (01)^j, v a word with leading 1 (spatial order, cell -1 last), all j >= 0",
        "pure_checkerboard": {"seed": "1(01)^j", "excess_K_minus_j_direct_j_0_8191": direct,
                              "period_in_j": 2048, "max_excess": max(direct),
                              "large_j_direct": [{"j": a, "K": b, "excess": c} for a, b, c in big]},
        "n_words": len(words), "n_decided": len(decided), "n_open": len(open_),
        "max_excess_decided": max(r["max_excess"] for r in decided.values()),
        "open_words": open_, "decided_words": decided,
    }
    json.dump(out, open(os.path.join(HERE, "checkerboard_tails.json"), "w"), indent=None, separators=(",", ":"))
    print(f"checkerboard_tails.json: {len(words)} words, decided {len(decided)}, open {len(open_)}")
    eth = {}
    for name, rho, files in (("phase-0 checkerboard", "1", ("X1_16", "X1_31")),
                             ("period-7 ether", "01", ("X2_16", "X2_20", "X2_26")),
                             ("period-5 ether", "00001", ("X5_16", "X5_20"))):
        rec = {"rho": rho, "words": {}}
        for fn in files:
            p = os.path.join(S, fn + ".txt")
            if not os.path.exists(p):
                continue
            tau = int(fn.split("_")[1])
            for line in open(p):
                main_part, *phases = line.strip().split(" | ")
                f = main_part.split()
                rec["words"][f[0]] = {"tau": tau, "max_excess": int(f[1]), "exceptional_classes": int(f[2]),
                                      "L_star": int(f[3].split("=")[1]), "classes": int(f[4].split("=")[1]),
                                      "max_period": int(f[5].split("=")[1]),
                                      "hist": {k: int(c) for k, c in (x.split(":") for x in f[6:])},
                                      "phases": phases}
        rec["decided"] = sum(1 for w in rec["words"].values() if w["exceptional_classes"] == 0)
        rec["open"] = sum(1 for w in rec["words"].values() if w["exceptional_classes"] > 0)
        eth[name] = rec
    json.dump({"family": "x = v E[1..L]: word v left of the first L cells of the ether E = xhat(rho^omega); "
                         "excess e(L) = K - floor(L/2); a word is decided when no class has e > tau",
               "ethers": eth}, open(os.path.join(HERE, "ether_tails.json"), "w"), indent=1)
    print("ether_tails.json:", {k: (v["decided"], v["open"]) for k, v in eth.items()})


if __name__ == "__main__":
    main()
