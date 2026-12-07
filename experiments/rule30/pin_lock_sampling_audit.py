"""Regression for the pin-lock prefix sampler and independent scalar checks."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
TARGET = HERE / "p1-period2-invariant/uc/r1-r1zero-screen-pin-pi-no-periodic/lock_search.py"


def scalar_counts(drive):
    """Literal Rule 30 table on negative coordinates, independent of int kernels."""
    cells = {}
    horizon = len(drive) - 1
    violations = ones = total_violations = total_ones = since = longest = 0
    last = -1
    for t in range(horizon):
        if drive[t]:
            total_ones += 1
            ones += t >= horizon // 2
            if cells.get(-1, 0) != (1 ^ drive[t + 1]):
                total_violations += 1
                violations += t >= horizon // 2
                last = t
                longest = max(longest, since)
                since = 0
            else:
                since += 1
        cells[0] = drive[t]
        cells = {
            x: (30 >> (4 * cells.get(x - 1, 0) + 2 * cells.get(x, 0)
                       + cells.get(x + 1, 0))) & 1
            for x in range(-t - 1, 0)
        }
    return violations, ones, last, max(longest, since), total_violations, total_ones


def main():
    spec = importlib.util.spec_from_file_location("pin_lock_search_under_audit", TARGET)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    counts = []
    scalar_checks = 0
    for period in range(1, 9):
        old = {tuple(random.Random(7919 * sample + period).getrandbits(1)
                     for _ in range(24)) for sample in range(64)}
        new = {tuple(module.random_prefix(sample, period)) for sample in range(64)}
        forced = {(1,) + word[1:] for word in new}
        assert old == {(0,) * 24, (1,) * 24}
        assert len(new) == 64 and all(len(set(word)) == 2 for word in new)
        assert len(forced) == 64
        for sample in range(8):
            prefix = module.random_prefix(sample, period)
            assert prefix == module.random_prefix(sample, period)
            drive = [1] + prefix[1:] + [int(t % period == 0) for t in range(25)]
            assert module.lhp_run(1, drive, len(drive) - 1) == scalar_counts(drive)
            scalar_checks += 1
        counts.append({"period": period, "old_unique_words": len(old),
                       "corrected_unique_words": len(new),
                       "corrected_unique_words_after_initial_one": len(forced)})
    # A zero tail has no later pin tests; an all-one drive does have failures.
    for drive in ([1, 1] + [0] * 47, [1] * 49):
        result = module.lhp_run(1, drive, len(drive) - 1)
        assert result == scalar_counts(drive)
        assert (result[4] == 0) == (drive[2] == 0)
        scalar_checks += 1
    report = {
        "status": "PASS",
        "sampler_cases": counts,
        "independent_scalar_count_checks": scalar_checks,
        "target_sha256": hashlib.sha256(TARGET.read_bytes()).hexdigest(),
        "audit_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Sampling coverage and kernel/count controls only; no periodic-tail exclusion.",
    }
    (HERE / "pin-lock-sampling-audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
