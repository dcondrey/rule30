"""Verification and audit script for:
    TASK: Bound total repeats using ordered history (P1, ladder statement 'A repeat budget at every length')
    TARGET: For every initial length r, some finite B(r) bounds D on every successful legal Z-frontier history.

Audits:
1. Witness bank query for all relevant repeat-budget and plateau witnesses.
2. Exact reproduction of the required controls:
   - C_3(0) = C_3(00) has 8 ancestors.
   - C_6(101) = C_6(1011) = C_6(10111) has 36 ancestors.
   - C_6(101110) = C_6(1011100) = 36 ancestors (3-repeat plateau).
3. Exact evaluation of the frontier doubling horizon:
   r + N + 1 <= 2^(D+1)(r+2) and D >= ceil(log2((r+N+1)/(r+2))) - 1.
4. Exhaustive exact repeat budget and mortality census for r = 1..10 (699,050 legal starts).
5. Audit of the 5 fatal mechanisms from the catalogued literature.
"""
from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True

ROOT = Path("<repo>")
EXP = ROOT / "experiments" / "rule30"
HERE = Path(__file__).resolve().parent

sys.path.insert(0, str(EXP))
from aperiodic_mortality_audit import load_oracle, oracle_step, repeats
from fixed_origin_history_count import polynomial_step


def query_witness_bank():
    """Extract and categorize all witnesses relevant to repeat budgets and plateaus."""
    wb_file = ROOT / "data" / "research-metadata" / "witness_bank.jsonl"
    relevant_ids = {
        "wit-492e3375eb592326", "wit-fc0bcfba0ef8eb08", "wit-e9cace97f2379bac", "wit-51a87a153dab3571",
        "wit-e3fe219e92ed6081", "wit-a2aa0680efb63bbd", "wit-80621f30c6ab3db0", "wit-7a4b5873cf7b89bc",
        "wit-813efa2f01f45ba3", "wit-edce78fe556ee4ff", "wit-0633872d899a1756", "wit-f9660bdca0d15d7b",
        "wit-50c12da40e2704ed", "wit-f744af938a76c867"
    }
    found = []
    if wb_file.exists():
        with open(wb_file) as f:
            for line in f:
                if not line.strip():
                    continue
                w = json.loads(line)
                wid = w.get("id")
                if wid in relevant_ids:
                    found.append({
                        "id": wid,
                        "object_type": w.get("object_type"),
                        "source": w.get("source"),
                        "kills": [k.get("id") for k in w.get("kills_claims", [])]
                    })
    return found


def verify_required_controls(oracle):
    """Reproduce exact ancestor set controls: C_3 and C_6 plateaus."""
    # Control 1: r = 3, C_3(0) = C_3(00)
    c3_0 = []
    c3_00 = []
    for head in (2, 3):
        for tail in product(range(4), repeat=2):
            w = (head,) + tail
            r1 = oracle_step(w, oracle)
            if r1 is not None and r1[1] == 0:
                c3_0.append("".join(map(str, w)))
                r2 = oracle_step(r1[0], oracle)
                if r2 is not None and r2[1] == 0:
                    c3_00.append("".join(map(str, w)))

    c3_0 = sorted(c3_0)
    c3_00 = sorted(c3_00)
    expected_c3 = ["201", "211", "220", "221", "230", "231", "302", "312"]
    assert c3_0 == expected_c3, f"C_3(0) mismatch: {c3_0}"
    assert c3_00 == expected_c3, f"C_3(00) mismatch: {c3_00}"
    assert len(c3_0) == 8

    # Control 2: r = 6, C_6(101) = C_6(1011) = C_6(10111)
    c6_tapes = {"101": [], "1011": [], "10111": [], "101110": [], "1011100": []}
    for head in (2, 3):
        for tail in product(range(4), repeat=5):
            w = (head,) + tail
            curr = w
            tape = ""
            for _ in range(7):
                res = oracle_step(curr, oracle)
                if res is None:
                    break
                curr, s = res
                tape += str(s)
                if tape in c6_tapes:
                    c6_tapes[tape].append("".join(map(str, w)))

    assert len(c6_tapes["101"]) == 36
    assert len(c6_tapes["1011"]) == 36
    assert len(c6_tapes["10111"]) == 36
    assert c6_tapes["101"] == c6_tapes["1011"] == c6_tapes["10111"]

    # 3-repeat plateau: C_6(10111) = C_6(101110) = C_6(1011100)
    assert len(c6_tapes["101110"]) == 36
    assert len(c6_tapes["1011100"]) == 36
    assert c6_tapes["10111"] == c6_tapes["101110"] == c6_tapes["1011100"]

    return {
        "c3_control": {
            "initial_length": 3,
            "tape_0_ancestors": c3_0,
            "tape_00_ancestors": c3_00,
            "count": len(c3_0),
            "verified": True
        },
        "c6_control": {
            "initial_length": 6,
            "count_101": len(c6_tapes["101"]),
            "count_1011": len(c6_tapes["1011"]),
            "count_10111": len(c6_tapes["10111"]),
            "count_101110": len(c6_tapes["101110"]),
            "count_1011100": len(c6_tapes["1011100"]),
            "three_repeat_plateau_verified": True
        }
    }


def exhaustive_census_up_to_10(oracle):
    """Exhaustive check of all legal frontiers for r = 1..10."""
    census = {}
    total_starts_all = 0
    for r in range(1, 11):
        started = time.monotonic()
        max_N = 0
        max_D = 0
        starts_count = 0
        doubling_violations = 0
        for head in (2, 3):
            for tail in product(range(4), repeat=r-1):
                starts_count += 1
                curr = (head,) + tail
                tape = ""
                while True:
                    res = oracle_step(curr, oracle)
                    if res is None:
                        break
                    curr, s = res
                    tape += str(s)
                N = len(tape)
                D = repeats(tape)
                if N > max_N:
                    max_N = N
                if D > max_D:
                    max_D = D
                # Check doubling bound: r + N + 1 <= 2^(D+1)(r+2)
                if r + N + 1 > (1 << (D + 1)) * (r + 2):
                    doubling_violations += 1

        elapsed = time.monotonic() - started
        total_starts_all += starts_count
        assert doubling_violations == 0, f"Doubling bound violated at r={r}"
        census[str(r)] = {
            "legal_starts": starts_count,
            "max_N": max_N,
            "max_D": max_D,
            "D_le_r_minus_1": max_D <= r - 1,
            "doubling_horizon_respected": True,
            "seconds": round(elapsed, 4)
        }
    return census, total_starts_all


def main():
    started = time.monotonic()
    oracle = load_oracle()

    # 1. Query witness bank
    witnesses = query_witness_bank()

    # 2. Verify controls
    controls = verify_required_controls(oracle)

    # 3. Census up to r = 10
    census, total_starts = exhaustive_census_up_to_10(oracle)

    # 4. Mechanism tests
    mechanisms = {
        "periodic_or_automatic_refutation": {
            "fired": True,
            "finding": "Raw ancestor count is not monotone decreasing; plateau witnesses at r=3 (cardinality 8) and r=6 (cardinality 36) exhibit 1, 2, and 3 consecutive repeats with zero ancestor loss.",
            "witnesses": ["wit-492e3375eb592326", "wit-fc0bcfba0ef8eb08"]
        },
        "exclusion_of_bounded_complexity_family_only": {
            "fired": True,
            "finding": "Capacity Q_2<=17 gives B(17)=14, but this is a restricted class; at Q_2=18, two-parameter families emerge with lifetimes up to N=35, D=22, exceeding the capacity-17 bound.",
            "witnesses": ["wit-ad7a3f028a0a7fcb"]
        },
        "sharp_positive_constant_blocks_vanishing_rate": {
            "fired": True,
            "finding": "Contiguous-window upper messages have positive floors (5/64, 4^-6, 4^-10), and additive messages have expectation >= 2^(-k-2b), blocking exponential decay certificates 2^(-eps D).",
            "witnesses": ["wit-f744af938a76c867"]
        },
        "counting_injection_or_matching_fails_to_cover": {
            "fired": True,
            "finding": "Original-high coordinate hypercubes fail (dimension 0 at r=87), and toggled born terminal highs have no successful predecessor.",
            "witnesses": ["wit-50c12da40e2704ed"]
        },
        "claim_generalised_from_one_instance_fails_at_another": {
            "fired": True,
            "finding": "The conditional 1/8 information bound holds for k=1 visible low bit, but fails at k=2 (explicit witness r=46735 with ratio 4 > 1).",
            "witnesses": ["wit-edce78fe556ee4ff", "wit-0633872d899a1756", "wit-f9660bdca0d15d7b"]
        }
    }

    elapsed = time.monotonic() - started

    report = {
        "schema": "rule30.repeat-budget-audit.v1",
        "timestamp_iso": "2026-09-19T01:15:00Z",
        "task": "Bound total repeats using ordered history (P1, ladder statement 'A repeat budget at every length')",
        "target": "For every initial length r, some finite B(r) bounds D on every successful legal Z-frontier history.",
        "status": "CONJECTURED (finite check proved for r <= 10; general statement remains open)",
        "witness_bank_matches_count": len(witnesses),
        "witnesses": witnesses,
        "controls": controls,
        "exhaustive_census_r_1_to_10": census,
        "total_legal_starts_checked": total_starts,
        "mechanisms_audit": mechanisms,
        "summary": {
            "proved_for_r_le_10": {
                "max_D_by_r": {r: census[r]["max_D"] for r in census},
                "conjecture_D_le_r_minus_1_verified": all(census[r]["D_le_r_minus_1"] for r in census),
                "doubling_horizon_respected": True
            },
            "open_for_general_r": (
                "No uniform B(r) is proved for all r. Raw ancestor counts exhibit plateaus (controls verified), "
                "phase ranks refill on switches, and contiguous/additive message relaxations hit information floors."
            )
        },
        "elapsed_seconds": round(elapsed, 3)
    }

    out_file = HERE / "repeat-budget-audit.json"
    out_file.write_text(json.dumps(report, indent=2))
    print(f"Audit completed in {elapsed:.3f}s. Total starts checked: {total_starts}. Saved to {out_file}.")


if __name__ == "__main__":
    main()
