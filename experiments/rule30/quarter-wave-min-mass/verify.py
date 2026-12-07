#!/usr/bin/env python3
"""Independent verifier for the quarter-wave minimum-mass results.

Re-checks from saved artifacts only (bnb-results.jsonl, sat-results.jsonl,
closed-prefix.jsonl, and the n<=53 JSON of quarter-wave-phase), then writes
verification.json with status and sha256 of RESULTS.md and each artifact.
Corrupted-input controls must fail; if any control passes, status = FAIL.
Usage: verify.py [--lb-max N]  (independent lower-bound re-proof up to N).
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lower_bound_check import count_le  # noqa: E402

RULE30 = {(1,1,1):0,(1,1,0):0,(1,0,1):0,(1,0,0):1,(0,1,1):1,(0,1,0):1,(0,0,1):1,(0,0,0):0}

def physical_coherent(word, n):
    """word: depth-order bits (depth d -> physical site -d). Array evolution."""
    off = len(word) + n + 4; L = off + n + 4  # index = site + off; all ones in range
    row = [0] * L
    for d, b in enumerate(word):
        if b == "1":
            row[off - d] = 1
    for _ in range(n):
        row = [0] + [RULE30[(row[i-1], row[i], row[i+1])] for i in range(1, L-1)] + [0]
    return all(row[off + i] == (1 if i % 4 == 1 else 0) for i in range(1, n + 1, 2))

def prefix_orbit_certificate(seed, W, L):
    """Run the independent byte-per-depth C checker verify_orbit.c."""
    exe = HERE / "verify_orbit"
    if not exe.exists() or exe.stat().st_mtime < (HERE / "verify_orbit.c").stat().st_mtime:
        subprocess.run(["cc", "-O2", "-o", str(exe), str(HERE / "verify_orbit.c")], check=True)
    r = subprocess.run([str(exe), str(W), str(L)] + [str(d) for d in sorted(seed)],
                       capture_output=True, text=True)
    return r.stdout.strip() == "OK" and r.returncode == 0

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lb-max", type=int, default=57)
    args = ap.parse_args()
    fails, notes = [], {}
    bnb = [json.loads(l) for l in (HERE / "bnb-results.jsonl").read_text().splitlines()]
    sat = [json.loads(l) for l in (HERE / "sat-results.jsonl").read_text().splitlines()]
    cp = [json.loads(l) for l in (HERE / "closed-prefix.jsonl").read_text().splitlines()]
    old = json.loads((HERE.parent / "quarter-wave-phase/sparse-coherent-origins.json").read_text())

    ns = [r["n"] for r in bnb]
    if ns != list(range(1, ns[-1] + 1, 4)):
        fails.append("bnb n sequence has gaps")
    M = {}
    for r in bnb:
        n, m, w = r["n"], r["M"], r["example_depth_order"]
        M[n] = m
        if len(w) != n or w[0] != "1" or w.count("1") != m or not physical_coherent(w, n):
            fails.append(f"witness n={n}")
        ks = {x["k"]: x["count_mass_le_k"] for x in r["runs"]}
        if not (ks.get(m, 0) > 0 and (m == 1 or ks.get(m - 1) == 0)):
            fails.append(f"run log n={n} does not bracket M")
    for o in old["records"]:
        r = next(x for x in bnb if x["n"] == o["n"])
        if (r["M"], r["minimizers"]) != (o["minimum_initial_mass"], o["number_of_minimizers"]):
            fails.append(f"disagrees with exhaustive table n={o['n']}")
    notes["exhaustive_table_agreement_n_le"] = max(o["n"] for o in old["records"])

    lb = []
    for r in bnb:
        n, m = r["n"], r["M"]
        if n > args.lb_max:
            break
        below = count_le(n, m - 1) if m > 1 else 0
        at = count_le(n, m)
        if below != 0 or at != r["minimizers"]:
            fails.append(f"independent lower bound n={n}")
        lb.append(n)
    notes["independent_lower_bound_reproved_n"] = lb

    sat_ok = []
    for s in sat:
        if "M" not in s:
            continue
        w = s["example_depth_order"]
        if s["M"] != M.get(s["n"]) or w.count("1") != s["M"] or not physical_coherent(w, s["n"]):
            fails.append(f"sat n={s['n']}")
        if s["k_lo"] != 1 or [x["sat"] for x in s["steps"]] != [False] * (s["M"] - 1) + [True]:
            fails.append(f"sat steps n={s['n']}")
        sat_ok.append(s["n"])
    notes["sat_agreement_n"] = sat_ok

    proto_ok = []
    plog = HERE / "bnb-proto.txt"
    if not plog.exists():
        fails.append("missing bnb-proto.txt")
    else:
        for line in plog.read_text().splitlines():
            f = line.split()
            if len(f) != 6 or not f[0].isdigit():
                continue
            n, m, c = int(f[0]), int(f[1]), int(f[2])
            r = next((x for x in bnb if x["n"] == n), None)
            if r is None or (r["M"], r["minimizers"]) != (m, c) or not physical_coherent(f[5], n):
                fails.append(f"proto disagreement n={n}")
            proto_ok.append(n)
    notes["python_prototype_agreement_n"] = proto_ok

    # baf4e18abf089ade: n <= 8M(n)-7. Violations are witnessed by forward-checked seeds.
    viol = [n for n in ns if n > 8 * M[n] - 7]
    notes["baf4_violations_n"] = viol
    notes["C_req_max"] = max(((n + 3) // 4) ** 2 / (n * M[n]) for n in ns)

    # Closed-prefix classification, mass <= 3.
    seeds = {tuple(c["seed"]): c for c in cp}
    need = [(0, 2)] + [tuple(sorted({0, 2, d})) for d in [1] + list(range(3, 15))]
    for s in need:
        c = seeds.get(s)
        if c is None or c["closing_width"] is None:
            fails.append(f"closed prefix missing/unclosed {s}"); continue
        ok = prefix_orbit_certificate(set(s), c["closing_width"], c["period_lcm4"])
        small = [n for n in range(1, c["closing_width"], 4)
                 if physical_coherent("".join("1" if d in s else "0" for d in range(max(s) + 1)), n)]
        if not ok or small != c["coherent_times"]:
            fails.append(f"closed prefix {s}")
    # d >= 15 reduction: 101's first mismatch depth at every phase is <= 14.
    if not prefix_orbit_certificate({0, 2}, 15, 64):
        fails.append("101 width-15 closure")
    three_times = sorted({n for s in need[1:] for n in seeds[s]["coherent_times"]})
    notes["mass3_all_time_coherent_times"] = three_times

    # Controls: each must be rejected.
    controls = {}
    r85 = next(r for r in bnb if r["n"] == 85)["example_depth_order"]
    flip = r85[:40] + ("0" if r85[40] == "1" else "1") + r85[41:]
    controls["flipped_witness_bit_n85"] = physical_coherent(flip, 85)
    drop = r85[:r85.rindex("1")] + "0" + r85[r85.rindex("1") + 1:]
    controls["witness_minus_one_one_n85"] = physical_coherent(drop, 85)
    controls["claim_M53_is_8"] = count_le(53, 8) > 0
    controls["101_closes_at_width_14"] = prefix_orbit_certificate({0, 2}, 14, 64)
    controls["d6_closes_at_width_74"] = prefix_orbit_certificate({0, 2, 6}, 74, 2147483648)
    for k, v in controls.items():
        if v:
            fails.append(f"control passed: {k}")

    arts = ["RESULTS.md", "SCOPE.md", "bnb-results.jsonl", "sat-results.jsonl",
            "closed-prefix.jsonl", "bnb.c", "bnb_proto.py", "run_bnb.py",
            "sat_min_mass.py", "closed_prefix.py", "prefix_orbit.c", "verify_orbit.c",
            "lower_bound_check.py", "verify.py", "prefix-orbit-d6.txt", "bnb-proto.txt",
            "run-bnb-153-201.txt", "run_sat.sh"]
    out = {"status": "PASS" if not fails else "FAIL", "failures": fails, "notes": notes,
           "controls_rejected": {k: not v for k, v in controls.items()},
           "sha256": {a: sha(HERE / a) for a in arts if (HERE / a).exists()}}
    missing = [a for a in arts if not (HERE / a).exists()]
    if missing:
        out["failures"].append(f"missing artifacts {missing}"); out["status"] = "FAIL"
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("status", "failures", "notes", "controls_rejected")}, indent=1))
    sys.exit(0 if not fails else 1)

if __name__ == "__main__":
    main()
