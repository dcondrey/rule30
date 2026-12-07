"""All-length certificate when all nonterminal original high bits are one.

This is a restricted auxiliary family, not unrestricted Z mortality. The
primary engine lifts a periodic spatial column orbit. The independent engine
checks the common spatial period with frozen bulk scans and replays one full
original frontier per length residue, imposing every chronological guard.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import origin, signature, load_oracle


def repeats(tape):
    return sum(a == b for a, b in zip(tape, tape[1:]))


def column_step(q, n, symbol=3):
    """Read one original symbol; the periodic orbit uses symbol 3."""
    previous = q & 1
    a, b = symbol >> 1, symbol & 1
    target = a
    for j in range(n):
        pair = (q >> (2 * j + 1)) & 3
        v = (pair & 1) ^ (previous | b)
        u = (pair >> 1) ^ (v | a)
        target |= (2 * u + v) << (2 * j + 1)
        previous, a, b = pair >> 1, u, v
    return target


def lift_orbit(old, n, beta=1):
    """The new top pair is an affine triangular two-bit extension."""
    p = len(old)
    a, b = 1, beta
    orbit = []
    for i in range(4 * p):
        lower = old[i % p]
        orbit.append(lower | ((2 * a + b) << (2 * n - 1)))
        following = old[(i + 1) % p]
        previous_a = 1 if n == 1 else (lower >> (2 * n - 2)) & 1
        new_a = 1 if n == 1 else (following >> (2 * n - 2)) & 1
        new_b = 1 if n == 1 else (following >> (2 * n - 3)) & 1
        b ^= previous_a | new_b
        a ^= b | new_a
        if (i + 1) % p == 0 and (a, b) == (1, beta):
            break
    else:
        raise AssertionError("Affine top-pair return exceeded four lower periods")
    assert orbit[0] == origin(n, beta)
    assert len(set(orbit)) == len(orbit)
    assert all(column_step(q, n) == orbit[(i + 1) % len(orbit)]
               for i, q in enumerate(orbit))
    return orbit


def primary_certificate(deadline):
    old, accepted, rows = [1], {0: ""}, []
    for n in range(1, 18):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap: primary certificate incomplete")
        orbit = lift_orbit(old, n)
        following, signatures = {}, {}
        for i, q in enumerate(orbit):
            prior = accepted.get(i % len(old))
            if prior is None:
                continue
            if prior not in signatures:
                signatures[prior] = {
                    signature(tuple(map(int, prior + s))) | 1: prior + s
                    for s in "01"}
            if q in signatures[prior]:
                following[i] = signatures[prior][q]
        rows.append({"successful_steps": n, "column_period": len(orbit),
                     "accepted_length_residues": {
                         str((i + 1) % len(orbit)): tape
                         for i, tape in sorted(following.items())},
                     "maximum_repeats": max(map(repeats, following.values()), default=None)})
        old, accepted = orbit, following
    assert len(old) == 4096 and not accepted
    assert rows[15]["accepted_length_residues"] == {"4056": "0100111100000101"}
    return rows, len(old)


def terminal_zero_certificate(deadline):
    """Sector zero, one high zero at the terminal original site, all lengths."""
    old, accepted, rows = [1], {0: ""}, []
    for n in range(1, 11):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap: terminal-zero certificate incomplete")
        orbit = lift_orbit(old, n, beta=0)
        following, signatures = {}, {}
        for i, q in enumerate(orbit):
            prior = accepted.get(i % len(old))
            if prior is None:
                continue
            if prior not in signatures:
                signatures[prior] = {signature(tuple(map(int, prior + s))): prior + s
                                     for s in "01"}
            target = column_step(q, n, symbol=0)
            if target in signatures[prior]:
                following[i] = signatures[prior][target]
        rows.append({"successful_steps": n, "column_period": len(orbit),
                     "accepted_length_residues": {str((i + 2) % len(orbit)): tape
                                                   for i, tape in sorted(following.items())},
                     "maximum_repeats": max(map(repeats, following.values()), default=None)})
        old, accepted = orbit, following
    assert len(old) == 256 and not accepted
    assert rows[8]["accepted_length_residues"] == {"145": "010010011"}
    return rows


def independent_terminal_zero(rows, oracle, deadline):
    """Separate frozen period-seam checks and all 256 terminal-zero residues."""
    period = 256
    a, b = [1] * period, [0] * period
    blocks = []
    for n in range(1, 11):
        input_last_high = a[-1]
        a, b, _, _ = oracle(a, b, 1)
        a.pop()
        b.pop()
        assert (a[0], b[0]) == (1, 0)
        # Re-reading first input symbol 2 after this seam reproduces (1,0).
        assert (a[-1], b[-1]) == (0, input_last_high)
        encoded = bytes(2 * x + y for x, y in zip(a, b))
        blocks.append({"depth": n, "block_length": period,
                       "input_last_high": input_last_high,
                       "bulk_block_sha256": hashlib.sha256(encoded).hexdigest()})
    attempts, traces = 0, {}
    for r in range(2, period + 2):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap: independent terminal-zero check incomplete")
        a, b, tape = [1] * (r - 1) + [0], [0] * r, ""
        for n in range(1, 11):
            a, b, alive, scalar = oracle(a, b, 1)
            attempts += 1
            expected = rows[n - 1]["accepted_length_residues"].get(
                str(r % rows[n - 1]["column_period"]))
            if not alive:
                assert expected is None
                break
            tape += str(scalar)
            assert tape == expected
        else:
            raise AssertionError("Terminal-zero representative survived all 10 guards")
        for row in rows[len(tape):]:
            assert str(r % row["column_period"]) not in row["accepted_length_residues"]
        traces[r] = tape
    assert max(map(len, traces.values())) == 9
    assert max(map(repeats, traces.values())) == 3
    assert traces[145] == "010010011"
    return {"common_period_bulk_checks": blocks, "length_residues_replayed": period,
            "attempted_full_updates": attempts, "maximum_successful_updates": 9,
            "maximum_repeats": 3, "sharp_lifetime_witness": {"original_length": 145,
                                                               "tape": traces[145]}}


def independent_certificate(rows, period, oracle, deadline):
    """No call to origin(), signature(), column_step(), or lift_orbit()."""
    a = b = [1] * period
    bulk_checks = []
    for n in range(1, 18):
        a, b, _, _ = oracle(a, b, 1)
        a.pop()
        b.pop()
        # A block beginning in 3 masks the previous input high at a seam.
        # Bulk output ending in 0 resets both running bits at that seam.
        assert (a[0], b[0]) == (1, 1)
        assert (a[-1], b[-1]) == (0, 0)
        encoded = bytes(2 * x + y for x, y in zip(a, b))
        bulk_checks.append({"depth": n, "block_length": period,
                            "bulk_block_sha256": hashlib.sha256(encoded).hexdigest(),
                            "first_symbol": 3, "last_symbol": 0})

    traces, attempts = [], 0
    for r in range(1, period + 1):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap: independent certificate incomplete")
        a = b = [1] * r
        tape = ""
        for n in range(1, 18):
            a, b, alive, scalar = oracle(a, b, 1)
            attempts += 1
            expected = rows[n - 1]["accepted_length_residues"].get(
                str(r % rows[n - 1]["column_period"]))
            if not alive:
                assert expected is None, (r, n, expected)
                break
            tape += str(scalar)
            assert expected == tape, (r, n, expected, tape)
        else:
            raise AssertionError("A representative survived all 17 guards")
        for row in rows[len(tape):]:
            assert str(r % row["column_period"]) not in row["accepted_length_residues"]
        traces.append(tape)
    assert max(map(len, traces)) == 16
    assert max(map(repeats, traces)) == 8
    assert traces[4056 - 1] == "0100111100000101"
    assert traces[984 - 1] == "0100111100000"
    return {"common_period_bulk_checks": bulk_checks,
            "length_residues_replayed": period, "attempted_full_updates": attempts,
            "maximum_successful_updates": 16, "maximum_repeats": 8,
            "stopped_tape_residue_counts": dict(sorted(Counter(traces).items())),
            "sharp_witnesses": [{"length_residue": r, "tape": traces[r - 1],
                                  "repeats": repeats(traces[r - 1])}
                                 for r in (984, 4056)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--output", type=Path, default=HERE / "constant-high-history-certificate.json")
    args = parser.parse_args()
    started = time.monotonic()
    rows, period = primary_certificate(started + args.seconds)
    terminal_rows = terminal_zero_certificate(started + args.seconds)
    oracle = load_oracle()
    independent = independent_certificate(rows, period, oracle, started + args.seconds)
    terminal_independent = independent_terminal_zero(terminal_rows, oracle, started + args.seconds)
    sources = (Path(__file__).resolve(), HERE / "cumulative_history_transfer.py", HERE / "panel/cert33.py")
    result = {"schema": "rule30.constant-high-history.v1", "complete": True,
              "scope": {"all_original_lengths": True, "all_nonterminal_original_high_bits_one": True,
                        "all_original_low_rows": True, "all_chronological_guards": True,
                        "unrestricted_counting_bound_proved": False,
                        "unrestricted_mortality_proved": False, "seed_reachability_claimed": False},
              "primary_period_and_guard_certificate": rows, "independent": independent,
              "terminal_zero_sector_zero_certificate": terminal_rows,
              "terminal_zero_independent": terminal_independent,
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "all_length_family": "every nonterminal original high bit is one",
                      "maximum_successful_updates": 16, "maximum_repeats": 8,
                      "common_period": period,
                      "independent_update_checks": (independent["attempted_full_updates"]
                                                    + terminal_independent["attempted_full_updates"]),
                      "elapsed_seconds": round(time.monotonic() - started, 3),
                      "output": str(args.output)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
