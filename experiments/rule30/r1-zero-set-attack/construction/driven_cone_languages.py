"""Exact finite-cone languages for six fixed periodic centre drives.

Evidence level C; no claim about arbitrary horizons.  Every 20-cell
initial right row is enumerated.  Observation times are 0<=t<20, so the
shrinking cone is exact and never reads an artificial right boundary.

Run with PYTHONDONTWRITEBYTECODE=1.  The existing local-pin acceptor is
imported unchanged.  Rule 90 uses the same finite-cone enumeration and
must realize every zero-set word.  The required project-wide frozen
controls.rule90_control is a separate control, not replaced by this one.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "experiments/rule30/alt-trace-frontier"))
from sample_filter import anchored_acceptor  # noqa: E402


def spelling(value: int, length: int) -> str:
    return "".join(str((value >> i) & 1) for i in range(length))


def scalar_trace(row: str, drive: str, rule: int) -> str:
    cells = [int(x) for x in row]
    samples = []
    for t in range(len(row)):
        left = int(drive[t % len(drive)])
        if not left:
            samples.append(str(cells[0]))
        cells = [
            (rule >> (4 * (left if j == 0 else cells[j - 1]) + 2 * cells[j] + cells[j + 1])) & 1
            for j in range(len(cells) - 1)
        ]
    return "".join(samples)


def enumerate_language(drive: str, horizon: int, rule: int) -> dict:
    rows = np.arange(1 << horizon, dtype=np.uint32)
    cells = rows.copy()
    labels = np.zeros_like(cells)
    sample_times = []
    languages = {0: {0}}
    history = []
    first_extra = None
    local_ok = anchored_acceptor(drive)
    for t in range(horizon):
        centre = int(drive[t % len(drive)])
        if not centre:
            n = len(sample_times)
            labels |= (cells & 1) << n
            sample_times.append(t)
            n += 1
            actual = set(map(int, np.unique(labels)))
            languages[n] = actual
            local = {
                word for word in range(1 << n)
                if local_ok(tuple((word >> i) & 1 for i in range(n)))
            }
            if rule == 30:
                assert actual <= local
            else:
                assert len(actual) == 1 << n
            history.append({"last_time": t, "samples": n, "actual": len(actual), "local_pin": len(local)})
            if rule == 30 and first_extra is None and local - actual:
                forbidden = sorted(local - actual)
                first_extra = {
                    "sample_times": sample_times.copy(),
                    "forbidden": [spelling(word, n) for word in forbidden],
                    "exact_cone_initial_cells": t + 1,
                    "exact_cone_initial_rows": 1 << (t + 1),
                    "proper_prefix_witnesses": [],
                }
                for word in forbidden:
                    prefix = word & ((1 << (n - 1)) - 1)
                    matching = np.flatnonzero((labels & ((1 << (n - 1)) - 1)) == prefix)
                    assert len(matching)
                    width = sample_times[-2] + 1
                    witness = spelling(int(rows[int(matching[0])]), width)
                    wanted = spelling(prefix, n - 1)
                    assert scalar_trace(witness, drive, rule) == wanted
                    first_extra["proper_prefix_witnesses"].append({"samples": wanted, "initial_right_row": witness})
        if t + 1 < horizon:
            left = (cells << 1) | centre
            cells = left ^ ((cells | (cells >> 1)) if rule == 30 else (cells >> 1))
            cells &= (1 << (horizon - t - 1)) - 1

    # Every retained trace gets one independently replayed scalar witness.
    values, indices = np.unique(labels, return_index=True)
    for value, index in zip(values.tolist(), indices.tolist()):
        row = spelling(index, horizon)
        assert scalar_trace(row, drive, rule) == spelling(value, len(sample_times))
    final = languages[len(sample_times)]
    result = {
        "rule": rule,
        "drive": drive,
        "initial_rows": 1 << horizon,
        "initial_cells": horizon,
        "sample_times": sample_times,
        "full_binary_count": 1 << len(sample_times),
        "actual_count": len(final),
        "actual_r0_zero": sum(not (word & 1) for word in final),
        "actual_r0_one": sum(bool(word & 1) for word in final),
        "scalar_witnesses_replayed": len(values),
        "history": history,
        "first_extra_forbidden_beyond_local_pin": first_extra,
    }
    # For one zero per drive period, sample shifts preserve drive phase, so
    # prefix/suffix tests characterize minimal forbidden factors exactly.
    if rule == 30 and drive.count("0") == 1:
        result["minimal_forbidden_factors"] = {
            str(n): [
                spelling(word, n) for word in range(1 << n)
                if word not in languages[n]
                and (word & ((1 << (n - 1)) - 1)) in languages[n - 1]
                and (word >> 1) in languages[n - 1]
            ] for n in range(1, len(sample_times) + 1)
        }
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    horizon = 20
    drives = ("01", "011", "0011", "00011", "00111", "01011")
    result = {
        "evidence": "C",
        "scope": "Exact languages through observation time 19 only; no asymptotic claim.",
        "rule30": [enumerate_language(drive, horizon, 30) for drive in drives],
        "rule90_numeric_control": [enumerate_language(drive, horizon, 90) for drive in drives],
    }
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
        print(args.output)
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
