#!/usr/bin/env python3
"""Exhaustive binary-wedge horizon census past the length-20 frontier.

``binary_wedge_horizon.py`` enumerates sources as Python tuples and measures
each one's horizon in a per-scenario loop, which costs O(2^n) interpreted work
per length and stops being affordable around n=20.  The kernel is already
bit-sliced over scenarios, so the whole word set of one length can instead ride
through a single trace: fix scenario index == source word, build the source
bit-planes arithmetically, and replace the per-word loop by

    alive_{k+1} = alive_k AND binary_k,

where ``binary_k`` is the mask of scenarios whose k-th forced symbol lies in
{1,2}.  A state is ``2*high + low``, so that mask is exactly ``high XOR low``.
``M_c(n)`` is then the largest k with ``alive_k`` nonzero, and the horizon
histogram falls out of the popcount differences for free.

Chunking fixes the top ``--chunk-exponent`` source symbols and sweeps the rest,
which bounds memory by the chunk width rather than by 2^n.  Max and histogram
both compose over that partition exactly.

The kernel modules are imported read-only and are not modified.

Registered kill condition: ``M_c(n) >= n+2`` for any ``n >= 7`` and ``c`` in
{2,3} falsifies (BWH+), and with it the DLP implication chain, both
constant-tail separators, and the rank-zero separator.  Exit status is 1 if it
fires.
"""

from __future__ import annotations

import argparse
import time

from constant_tail_bitsliced_derivative import bitsliced_trace_states

PUBLISHED = {
    7: (7, 6), 8: (6, 7), 9: (5, 8), 10: (9, 9), 11: (9, 8), 12: (9, 11),
    13: (10, 10), 14: (11, 11), 15: (11, 16), 16: (14, 14), 17: (13, 13),
    18: (17, 18), 19: (18, 16), 20: (16, 17),
}


def varying_plane(index: int, width_exponent: int) -> int:
    """Bit ``s`` of the result is bit ``index`` of ``s``, over 2^width scenarios."""
    if index >= width_exponent:
        raise ValueError("plane index outside the chunk")
    block = 1 << index
    unit = ((1 << block) - 1) << block
    span = block << 1
    total = 1 << width_exponent
    while span < total:
        unit |= unit << span
        span <<= 1
    return unit


def chunk_sources(
    length: int, width_exponent: int, fixed: int, mask: int
) -> list[tuple[int, int]]:
    """Source states for one chunk; low positions sweep, high positions are fixed."""
    states = []
    for position in range(length):
        if position < width_exponent:
            plane = varying_plane(position, width_exponent)
        else:
            plane = mask if (fixed >> (position - width_exponent)) & 1 else 0
        states.append((plane, mask ^ plane))
    return states


def census_length(
    length: int, width_exponent: int, want_histogram: bool
) -> dict[int, tuple[int, str, dict[int, int]]]:
    """Exact ``M_c(n)`` plus witness and horizon histogram, for c in {2,3}."""
    width_exponent = min(width_exponent, length)
    mask = (1 << (1 << width_exponent)) - 1
    chunks = 1 << (length - width_exponent)
    best: dict[int, tuple[int, str, dict[int, int]]] = {
        tail: (-1, "", {}) for tail in (2, 3)
    }

    for fixed in range(chunks):
        sources = chunk_sources(length, width_exponent, fixed, mask)
        for tail in (2, 3):
            extension, _affines = bitsliced_trace_states(
                sources, length, tail, mask
            )
            alive = mask
            horizon = 0
            local_best, local_word, histogram = best[tail]
            for index, state in enumerate(extension):
                nxt = alive & (state[0] ^ state[1])
                if want_histogram:
                    died = alive.bit_count() - nxt.bit_count()
                    if died:
                        histogram[index] = histogram.get(index, 0) + died
                if not nxt:
                    break
                alive = nxt
                horizon = index + 1
            if horizon > local_best:
                scenario = (alive & -alive).bit_length() - 1
                bits = scenario | (fixed << width_exponent)
                local_best = horizon
                local_word = "".join(
                    str(1 + ((bits >> position) & 1)) for position in range(length)
                )
            best[tail] = (local_best, local_word, histogram)
    return best


def maximiser_continuations(
    length: int, tail: int, width_exponent: int
) -> tuple[int, list[str], list[str]]:
    """Every source attaining ``M_c(n)``, with its forced continuation.

    Section 5 of RESULTS-BINARY-WEDGE-HORIZON.md records that at n=15, c=3 the
    18 maximisers all share one continuation Q.  This recomputes that count at
    any length, which is the distinct-Q measurement section 4a leaves open.
    """
    width_exponent = min(width_exponent, length)
    mask = (1 << (1 << width_exponent)) - 1
    chunks = 1 << (length - width_exponent)

    survivors: list[tuple[int, int, tuple[tuple[int, int], ...]]] = []
    horizon_best = -1
    for fixed in range(chunks):
        sources = chunk_sources(length, width_exponent, fixed, mask)
        extension, _affines = bitsliced_trace_states(sources, length, tail, mask)
        alive = mask
        horizon = 0
        for index, state in enumerate(extension):
            nxt = alive & (state[0] ^ state[1])
            if not nxt:
                break
            alive = nxt
            horizon = index + 1
        if horizon > horizon_best:
            horizon_best = horizon
            survivors = []
        if horizon == horizon_best and alive:
            survivors.append((fixed, alive, extension[:horizon]))

    words: list[str] = []
    continuations: list[str] = []
    for fixed, alive, extension in survivors:
        remaining = alive
        while remaining:
            low = remaining & -remaining
            scenario = low.bit_length() - 1
            remaining ^= low
            bits = scenario | (fixed << width_exponent)
            words.append("".join(
                str(1 + ((bits >> position) & 1)) for position in range(length)
            ))
            continuations.append("".join(
                str(2 * ((state[0] >> scenario) & 1) + ((state[1] >> scenario) & 1))
                for state in extension
            ))
    return horizon_best, words, continuations


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-n", type=int, default=7)
    parser.add_argument("--last-n", type=int, default=20)
    parser.add_argument("--chunk-exponent", type=int, default=18)
    parser.add_argument("--histogram", action="store_true")
    parser.add_argument(
        "--continuations", action="store_true",
        help="list maximisers and count their distinct forced continuations",
    )
    parser.add_argument(
        "--skip-control", action="store_true",
        help="skip the replay of the published n=7..20 census",
    )
    args = parser.parse_args()

    if not 1 <= args.first_n <= args.last_n:
        parser.error("invalid length range")

    if args.continuations:
        print("maximisers and their distinct forced continuations", flush=True)
        for length in range(args.first_n, args.last_n + 1):
            for tail in (2, 3):
                horizon, words, conts = maximiser_continuations(
                    length, tail, args.chunk_exponent
                )
                distinct = sorted(set(conts))
                print(f"  n={length:3d} c={tail}  M={horizon:3d}  "
                      f"maximisers={len(words):5d}  distinct Q={len(distinct):5d}"
                      f"  ratio={len(words) / len(distinct):6.1f}", flush=True)
                if len(distinct) <= 2:
                    for q in distinct:
                        print(f"        Q = {q}", flush=True)
        return

    if not args.skip_control:
        print("control: replay of the published census", flush=True)
        mismatches = 0
        for length in sorted(PUBLISHED):
            result = census_length(length, args.chunk_exponent, False)
            got = (result[2][0], result[3][0])
            agree = got == PUBLISHED[length]
            mismatches += not agree
            print(f"  n={length:3d} got M2={got[0]:3d} M3={got[1]:3d}  "
                  f"published {PUBLISHED[length]}  {'OK' if agree else 'MISMATCH'}",
                  flush=True)
        if mismatches:
            raise SystemExit(f"control failed on {mismatches} lengths")
        print("  control PASS\n", flush=True)

    failures = 0
    for length in range(args.first_n, args.last_n + 1):
        started = time.monotonic()
        result = census_length(length, args.chunk_exponent, args.histogram)
        elapsed = time.monotonic() - started
        fields = []
        for tail in (2, 3):
            horizon, word, histogram = result[tail]
            if length >= 7 and horizon > length + 1:
                failures += 1
            fields.append(f"c{tail}=M{horizon} W={word}")
            if args.histogram:
                tail_counts = " ".join(
                    f"{k}:{histogram[k]}" for k in sorted(histogram) if k >= length - 6
                )
                fields.append(f"hist(c{tail}, k>=n-6) {tail_counts}")
        margin = max(result[2][0], result[3][0]) - length
        print(f"exact n={length:3d} " + " | ".join(fields)
              + f" | max-n={margin:+d} | {elapsed:7.1f}s", flush=True)

    print(f"\n(BWH+) failures, M_c(n) >= n+2: {failures}", flush=True)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
