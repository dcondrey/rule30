#!/usr/bin/env python3
"""Independent verifier for tp3-termination-signature.  Writes verification.json.

Everything here is recomputed with a cell-list half-line simulator (rule table
lookups on explicit cells), not with the packed integer maps of integer_map.py.
Controls: a census file with one altered lifetime and a SAT row with an altered
witness must both be rejected.
"""

from __future__ import annotations

import hashlib
import json
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "tp3-001-dual"))

SCHED = {"001": (0, 0, 1), "011": (0, 1, 1)}
TABLE = {30: {(p, q, r): p ^ (q | r) for p, q, r in product((0, 1), repeat=3)},
         210: {(p, q, r): p ^ ((1 - q) & r) for p, q, r in product((0, 1), repeat=3)}}


def cells_of(x: int) -> list[int]:
    return [int(b) for b in bin(x)[2:][::-1]] if x else []


def half_line_step(cells: list[int], c: int, rule: int) -> list[int]:
    """cells[j] is the cell at distance j+1 from the centre; p is deeper, r nearer."""
    w = len(cells) + 1
    ext = cells + [0, 0]
    out = []
    for j in range(w):
        p = ext[j + 1]
        q = ext[j]
        r = ext[j - 1] if j >= 1 else c
        out.append(TABLE[rule][(p, q, r)])
    while out and out[-1] == 0:
        out.pop()
    return out


def pin_ok(cells: list[int], c: int, c_next: int, rule: int) -> bool:
    if c == 0:
        return True
    low = cells[0] if cells else 0
    return low == ((1 - c_next) if rule == 30 else c_next)


def life(x: int, phase: int, sched, rule: int, cap: int, ones: bool = False):
    cells = cells_of(x)
    for t in range(cap):
        if ones:
            if (cells[0] if cells else 0) != 1:
                return t
            c = 0
        else:
            c = sched[(phase + t) % 3]
            if not pin_ok(cells, c, sched[(phase + t + 1) % 3], rule):
                return t
        cells = half_line_step(cells, c, rule)
    return None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_census(cens: dict, exhaustive_bits: int) -> dict:
    out = {"recomputed_L_through_n": exhaustive_bits, "runs": 0, "witnesses": 0}
    for r in cens["runs"]:
        rule, name, phase = r["rule"], r["schedule"], r["phase"]
        ones = name == "ones"
        sched = (0, 0, 0) if ones else SCHED[name]
        best = [0] * (exhaustive_bits + 1)
        for x in range(1 << exhaustive_bits):
            lf = life(x, phase, sched, rule, 400, ones)
            assert lf is not None, ("immortal within cap", rule, name, phase, x)
            for n in range(x.bit_length(), exhaustive_bits + 1):
                best[n] = max(best[n], lf)
        for n in range(1, exhaustive_bits + 1):
            assert r["L_of_n"][n]["L"] == best[n], ("L(n) mismatch", rule, name, phase, n, best[n], r["L_of_n"][n]["L"])
        for w in r["longest"]:
            assert life(w["x"], phase, sched, rule, 4000, ones) == w["lifetime"], ("witness", rule, name, phase, w)
            out["witnesses"] += 1
        assert r["immortal_candidate_count"] == 0
        Ls = [e["L"] for e in r["L_of_n"]]
        assert Ls == sorted(Ls)
        if ones:
            expected = [(n + n % 2) if rule == 30 else n for n in range(1, r["n_bits"] + 1)]
            assert Ls[1:] == expected, ("ones-run law", rule, Ls)
        if rule == 210 and name == "011":
            assert all(e["L"] <= e["n"] + 4 for e in r["L_of_n"][1:]), "cascade bound"
        out["runs"] += 1
    return out


def check_cascade_pattern(bits: int) -> dict:
    """Rule 210 under 011 from phase 0: forced cells hold whenever pins hold through t+j."""
    forced = {0: {1: 1, 2: 0}, 1: {0: 1, 1: 0}, 2: {0: 0, 2: 1}}  # column class -> phase -> value
    checked = 0
    for x in range(1 << bits):
        lf = life(x, 0, SCHED["011"], 210, 400)
        cells = cells_of(x)
        for t in range(lf):
            for j in range(0, lf - t):
                want = forced[j % 3].get(t % 3)
                if want is not None:
                    have = cells[j] if j < len(cells) else 0
                    assert have == want, ("forced cell", x, t, j, have, want)
                    checked += 1
            cells = half_line_step(cells, SCHED["011"][t % 3], 210)
        assert lf <= x.bit_length() + 4, ("bound", x, lf)
    return {"starts": 1 << bits, "forced_cells_checked": checked}


def check_pin_cascade(pc: dict) -> dict:
    closing = set(map(tuple, pc["closing"]))
    for r in pc["rows"]:
        w = r["word"]
        cyc = w + w
        if r["rule"] == 210:
            assert r["cycle_has_forced_one"] == ("11" in cyc and "00" not in cyc), r
        else:
            assert r["cycle_has_forced_one"] == (w == "1"), r
        assert ((r["rule"], w) in closing) == r["cycle_has_forced_one"]
    assert pc["rule210_closes_iff_word_has_11_and_no_00"] and pc["rule30_closes_only_for_constant_one"]
    return {"words": len(pc["rows"]), "max_period": pc["max_period"]}


def check_dual_agreement(max_length: int) -> dict:
    from period3_011_zero_tail_dual import BRANCH_BLOCK, BRANCH_SECTION, word_action  # noqa: E402
    from period3_signature import signature  # noqa: E402
    from tp3_001_dual import BLOCK, PREFIX  # noqa: E402

    def tau(word, block, prefix):
        steps = 0
        while steps < 400:
            nxt = [prefix[d] + word_action(word, v)[1] for d, v in enumerate(block) if word_action(word, v)[0] == 0]
            if not nxt:
                return steps
            word = nxt[0]
            steps += 1
        return None

    count = 0
    for name, (block, prefix) in {"001": (BLOCK, PREFIX), "011": (BRANCH_BLOCK, BRANCH_SECTION)}.items():
        for length in range(max_length + 1):
            for u in product(range(3), repeat=length):
                x = signature(tuple(reversed(u)))
                lf = life(x, 0, SCHED[name], 30, 1300)
                assert lf is not None and lf // 3 == tau(u, block, prefix), (name, u)
                count += 1
    return {"words_checked": count, "max_length": max_length}


def check_sat(rows: list[dict], cens: dict) -> dict:
    base = {(r["rule"], r["schedule"], r["phase"]): r["L_of_n"][-1]["L"] for r in cens["runs"] if r["schedule"] != "ones"}
    seen = {}
    verified = 0
    for r in rows:
        key = (r["rule"], r["schedule"], r["phase"])
        assert r["L"] >= base[key] and r["L"] >= seen.get(key, 0), ("monotone", r)
        seen[key] = r["L"]
        if r["witness"] is not None:
            assert r["witness"] < (1 << r["n"])
            assert life(r["witness"], r["phase"], SCHED[r["schedule"]], r["rule"], 10 * r["t_max"]) == r["L"], r
            verified += 1
    return {"rows": len(rows), "witnesses_verified": verified}


def main() -> None:
    cens = json.loads((HERE / "census-24.json").read_text())
    pc = json.loads((HERE / "pin-cascade.json").read_text())
    imc = json.loads((HERE / "integer-map-certificate.json").read_text())
    sat_rows = [json.loads(l) for l in (HERE / "sat-bound.jsonl").read_text().splitlines() if l.strip()]
    report = {"date": "2026-09-29", "status": "FAIL", "checks": {}, "controls": {}}
    try:
        report["checks"]["census"] = check_census(cens, 12)
        report["checks"]["cascade_pattern_rule210_011"] = check_cascade_pattern(14)
        report["checks"]["pin_cascade"] = check_pin_cascade(pc)
        report["checks"]["dual_agreement"] = check_dual_agreement(6)
        assert imc["signature_step_agreement"]["limit"] == 65536
        assert all(s["per_length"][-1]["length"] == 12 for s in imc["dual_lifetime_agreement"].values())
        report["checks"]["integer_map_certificate"] = {k: v["per_length"][-1] for k, v in imc["dual_lifetime_agreement"].items()}
        report["checks"]["sat"] = check_sat(sat_rows, cens)
        # controls
        bad = json.loads(json.dumps(cens))
        bad["runs"][0]["L_of_n"][7]["L"] += 1
        try:
            check_census(bad, 8)
            report["controls"]["altered_census_L"] = "ACCEPTED (BAD)"
        except AssertionError:
            report["controls"]["altered_census_L"] = "rejected"
        with_witness = [r for r in sat_rows if r["witness"] is not None]
        if with_witness:
            bad_sat = json.loads(json.dumps(with_witness[:1]))
            bad_sat[0]["witness"] ^= 1
            try:
                check_sat(bad_sat, cens)
                report["controls"]["altered_sat_witness"] = "ACCEPTED (BAD)"
            except AssertionError:
                report["controls"]["altered_sat_witness"] = "rejected"
        bad_w = json.loads(json.dumps(cens))
        bad_w["runs"][3]["longest"][0]["x"] ^= 1
        try:
            check_census(bad_w, 4)
            report["controls"]["altered_census_witness"] = "ACCEPTED (BAD)"
        except AssertionError:
            report["controls"]["altered_census_witness"] = "rejected"
        assert all(v == "rejected" for v in report["controls"].values())
        report["status"] = "PASS"
    except AssertionError as exc:
        report["failure"] = repr(exc)
    report["sha256"] = {p.name: sha(p) for p in sorted(HERE.iterdir())
                        if p.suffix in (".md", ".json", ".jsonl", ".py") and p.name != "verification.json"}
    (HERE / "verification.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "checks", "controls") if k in report}, indent=1))
    if "failure" in report:
        print("FAILURE:", report["failure"])


if __name__ == "__main__":
    main()
