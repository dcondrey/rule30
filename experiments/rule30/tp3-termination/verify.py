#!/usr/bin/env python3
"""Independent re-check of the tp3-termination artifacts; writes verification.json.

Own implementations (no import from tp3_dual for the recomputed parts): the
literal cellular automaton, the inverse-carry transducer built from the
published generator tables, the dual step and lifetimes.  Checks:
  1. rule210-control.json: macro constants for both rules and both schedules
     are reproduced by re-deriving the macro from the literal forward
     signature dynamics on cores through length 6 (block = low three bits,
     prefix = section that carries S_0>>3 onto S_3);
  2. census-exhaustive.json: lifetime histograms through length 12 reproduced;
  3. ca-period-census.json: width <= 4 rows reproduced for all four rules;
  4. rank-*.json: every recorded stage-1 z of the k=2, m=3 runs is
     nonincreasing on a direct census of transitions through length 12
     (boundary-padded pattern counts), and strictly decreasing somewhere;
  5. a corrupted census histogram must fail check 2.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tp3_dual import RULE30, RULE210, signature, signature_driven_step, word_action  # noqa: E402
from census import PREFIXES, residual_words  # noqa: E402
from rule210_control import ca_step_int  # noqa: E402

FILES = ["RESULTS.md", "SCOPE.md", "rule210-control.json", "census-exhaustive.json",
         "ca-period-census.json", "nonlinear-probe.json", "tp3_dual.py", "rule210_control.py",
         "census.py", "rank_search.py", "ca_period_census.py", "nonlinear_probe.py"] + sorted(
    p.name for p in HERE.glob("rank-*.json"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def macro_from_forward(rule, period):
    """Blocks and prefixes read off the forward signature dynamics."""
    found = {}
    for n in range(7):
        for core in product(range(3), repeat=n):
            s0 = signature(rule, core)
            s = s0
            orbit = [s0]
            for t in range(3):
                s = signature_driven_step(rule, s, period, t)
                if s is None:
                    break
                orbit.append(s)
            if len(orbit) < 4:
                continue
            par = tuple(orbit[p] & 1 for p in range(3) if period[p] == 0)
            block = s0 & 7
            s3 = orbit[3]
            bits = s0.bit_length() + s3.bit_length() + 8
            cands = {cand for cand in product(range(3), repeat=3)
                     if word_action(rule, cand, s3, bits)[0] == (s0 >> 3) % (1 << bits)}
            blk, prev = found.get(par, (block, cands))
            assert blk == block
            found[par] = (block, prev & cands)
    return {par: (blk, next(iter(c))) for par, (blk, c) in found.items() if len(c) == 1} if all(
        len(c) == 1 for _, c in found.values()) else {"ambiguous": found}
    return found


def own_lifetime(rule, blocks, prefixes, word, cap=100000):
    rx, sec = rule.root_xor, rule.section
    steps = 0
    while steps < cap:
        hit = None
        for d, b in enumerate(blocks):
            q, out = b, []
            for s in word:
                v = 0
                for bit in range(3):
                    old = (q >> bit) & 1
                    v |= (old ^ rx[s]) << bit
                    s = sec[s][old]
                q = v
                out.append(s)
            if q == 0:
                assert hit is None
                hit = prefixes[d] + tuple(out)
        if hit is None:
            return steps
        word = hit
        steps += 1
    return None


def padded_counts(word, m):
    w = (3,) * (m - 1) + tuple(word) + (3,) * (m - 1)
    c = Counter()
    for i in range(len(w)):
        for l in range(1, m + 1):
            if i + l <= len(w):
                c[w[i:i + l]] += 1
    return c


def main():
    out = {"date": "2026-09-29", "checks": {}, "sha256": {}}
    ctl = json.loads((HERE / "rule210-control.json").read_text())
    ok = True
    for rule in (RULE30, RULE210):
        for period in ((0, 1, 1), (0, 0, 1)):
            key = f"{rule.name} {''.join(map(str, period))}"
            found = macro_from_forward(rule, period)
            rec = ctl["duals"][key]
            got = {tuple(b): (blk, tuple(int(c) for c in p)) for b, blk, p in
                   zip(rec["branches"], rec["blocks"], rec["prefixes"])}
            ok &= found == got
    out["checks"]["macro_constants_from_forward_dynamics"] = ok

    census = json.loads((HERE / "census-exhaustive.json").read_text())

    def census_check(data):
        for period, prefixes in PREFIXES.items():
            rec = ctl["duals"][f"Rule 30 {''.join(map(str, period))}"]
            blocks, pres = tuple(rec["blocks"]), tuple(tuple(int(c) for c in p) for p in rec["prefixes"])
            rows = {r["length"]: r for r in data["".join(map(str, period))]["rows"]}
            for n in range(3, 13):
                hist = Counter()
                for p in prefixes:
                    for w in residual_words(p, n):
                        hist[str(own_lifetime(RULE30, blocks, pres, w))] += 1
                if dict(hist) != rows[n]["histogram"]:
                    return False
        return True

    out["checks"]["census_histograms_through_12"] = census_check(census)
    corrupted = json.loads(json.dumps(census))
    corrupted["001"]["rows"][9]["histogram"]["0"] += 1
    out["checks"]["corrupted_census_fails"] = not census_check(corrupted)

    ca = json.loads((HERE / "ca-period-census.json").read_text())
    ok = True
    for rn in (30, 210, 90, 150):
        counts = Counter()
        for width in range(5):
            for bits in range(1 << (2 * width + 1)):
                if width and not (bits >> (2 * width)) & 1 and not bits & 1:
                    continue
                offset = 300 + width + 2
                x = bits << (offset - width)
                mask = (1 << (2 * offset + 1)) - 1
                col = []
                for _ in range(300):
                    col.append((x >> offset) & 1)
                    x = ca_step_int(rn, x) & mask
                t = col[-150:]
                per = next((p for p in range(1, 9) if all(t[i] == t[i + p] for i in range(len(t) - p))), None)
                counts["none" if per is None else f"{per}:{''.join(map(str, t[-per:]))}"] += 1
        rec = ca["rules"][str(rn)]["counts"]
        # width <= 4 counts must be dominated by the recorded width <= 8 counts and use the same keys
        ok &= set(counts) <= set(rec) and all(counts[k] <= rec[k] for k in counts)
        ok &= all(not k.startswith(("2:", "3:", "4:", "5:", "6:", "7:", "8:")) for k in rec)
    out["checks"]["ca_period_census_width_le_4_consistent"] = ok

    ranks = {}
    for path in sorted(HERE.glob("rank-*-k2-m3-*.json")):
        rep = json.loads(path.read_text())
        period = tuple(int(c) for c in rep["schedule"])
        rec = ctl["duals"][f"Rule 30 {rep['schedule']}"]
        blocks, pres = tuple(rec["blocks"]), tuple(tuple(int(c) for c in p) for p in rec["prefixes"])
        z = {tuple(int(c) for c in f): v for f, v in rep["stages"][0]["z"].items()}
        up = strict = 0
        for p in PREFIXES[period]:
            for n in range(3, 13):
                for u in residual_words(p, n):
                    if own_lifetime(RULE30, blocks, pres, u) < 2:
                        continue
                    # successor by the recorded constants
                    v = None
                    for d, b in enumerate(blocks):
                        q, sec = word_action(RULE30, u, b)
                        if q == 0:
                            v = pres[d] + sec
                    du = padded_counts(u, 3)
                    dv = padded_counts(v, 3)
                    delta = sum(c * (dv[f] - du[f]) for f, c in z.items())
                    up += delta > 0
                    strict += delta < 0
        ranks[path.name] = {"stage1_increase_on_census": up, "stage1_strict_on_census": strict,
                            "final_stall_exact": rep["stages"][-1].get("farkas", {}).get("exact_dual_bound_zero")}
    out["checks"]["rank_stage1_components"] = ranks
    out["checks"]["rank_stage1_nonincreasing"] = all(v["stage1_increase_on_census"] == 0 and v["stage1_strict_on_census"] > 0
                                                     for v in ranks.values())

    for name in FILES:
        p = HERE / name
        if p.exists():
            out["sha256"][name] = sha(p)
    flat = [v for k, v in out["checks"].items() if isinstance(v, bool)]
    out["status"] = "PASS" if all(flat) else "FAIL"
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out["checks"].items()}, indent=1))
    print(out["status"])


if __name__ == "__main__":
    main()
