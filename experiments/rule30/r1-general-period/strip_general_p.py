"""General-period strip method: does the family-seam sound over-approximation
transfer from period 2 to arbitrary period p?

Reuses experiments/rule30/family-seam/strip_sets.py's `micro` function
READ-ONLY (imported, not edited, not reimplemented): `micro(rows, phase,
width, rule)` already takes `phase` as the literal centre-bit VALUE at one
micro-step (0 or 1) and retains BOTH exterior-bit choices, so its soundness
argument never assumed period 2 -- it only ever consumed one bit at a time.
What strip_sets.py's own `block()` hardcodes is the *schedule* of phases
(exactly [0, 1] repeating, i.e. period 2). This file replaces only that
schedule, generalizing it to an arbitrary period-p centre word, and reuses
`micro` verbatim underneath.

Generalized rho: sample column 1 at every time whose centre bit is 0, in
increasing time order (matches RESULTS-alt-trace-fiber.md's definition,
generalized from "the zero set is one parity class" to "the zero set is a
union of some of the p residues mod p").
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FAMILY_SEAM = HERE.parent / "family-seam"
sys.path.insert(0, str(FAMILY_SEAM))
sys.dont_write_bytecode = True

from strip_sets import micro  # noqa: E402  (frozen, read-only import)


def zero_phase_schedule(centre_word):
    """For a period-p centre word (list of 0/1, at least one 0), return the
    list of "inter-sample" bit sequences: schedules[i] is the list of
    centre bits to feed via `micro` (in order) to advance from the (i-1)-th
    zero-phase occurrence (cyclically, wrapping to the previous period for
    i=0) to the i-th zero-phase occurrence, ending exactly at that
    occurrence (where the next rho sample is then taken). Also returns the
    sorted zero-phase positions within one period.
    """
    p = len(centre_word)
    zero_positions = [i for i, b in enumerate(centre_word) if b == 0]
    if not zero_positions:
        raise ValueError("centre word has no zero phase; rho is empty")
    schedules = []
    for idx in range(len(zero_positions)):
        cur = zero_positions[idx]
        prev = zero_positions[idx - 1] if idx > 0 else zero_positions[-1] - p
        bits = [centre_word[(prev + k) % p] for k in range(cur - prev)]
        schedules.append(bits)
    return schedules, zero_positions


def block_general(rows, target_rho_bits, schedules, width, rule=30):
    """Advance a strip state set through len(target_rho_bits) further rho
    samples, filtering to match each prescribed sample in turn. `schedules`
    is zero_phase_schedule(centre_word)[0]; the caller tracks which
    canonical zero-phase index the state set is currently AT (assumed 0,
    i.e. the first listed zero phase, for every call in this module -- see
    `fixed_point_general`, which always starts and ends calls aligned to
    index 0 by using a target length that is a multiple of z)."""
    z = len(schedules)
    for i, bit in enumerate(target_rho_bits):
        sched = schedules[i % z]
        for b in sched:
            rows = micro(rows, b, width, rule)
        rows = rows[(rows & 1) == int(bit)]
        if not len(rows):
            break
    return rows


def fixed_point_general(width, centre_word, rho_word, rule=30, max_iters=64):
    """Analogue of strip_sets.fixed_point: iterate B_{rho_word} from the
    full universe (states with low bit 1, i.e. "just sampled rho=1") until
    the reachable set stabilizes (or empties). `rho_word` must have length
    a multiple of z = number of zero phases per period, so that repeated
    application stays aligned to canonical zero-phase index 0."""
    schedules, zero_positions = zero_phase_schedule(centre_word)
    z = len(schedules)
    assert len(rho_word) % z == 0, "rho_word length must be a multiple of the zero-phase count"
    rows = np.arange(1, 1 << width, 2, dtype=np.uint32)
    counts = [len(rows)]
    for _ in range(max_iters):
        nxt = block_general(rows, rho_word, schedules, width, rule)
        assert np.all(np.isin(nxt, rows, assume_unique=True)), "unsound: image not a subset (bug)"
        counts.append(len(nxt))
        if len(nxt) == 0 or np.array_equal(nxt, rows):
            return nxt, counts
        rows = nxt
    return rows, counts


def scan(rows, target_rho_bits, schedules, width, rule=30):
    """Like block_general but returns the count after EVERY prescribed
    sample (a trace), not just the final set."""
    z = len(schedules)
    out = [len(rows)]
    for i, bit in enumerate(target_rho_bits):
        sched = schedules[i % z]
        for b in sched:
            rows = micro(rows, b, width, rule)
        rows = rows[(rows & 1) == int(bit)]
        out.append(len(rows))
        if not len(rows):
            break
    return rows, out
