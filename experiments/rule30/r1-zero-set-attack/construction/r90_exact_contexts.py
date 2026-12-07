"""Exact finite carry closure of local contexts on the Rule 90 lone-seed orbit.

Every nonzero context is anchored at one of its 1 bits.  At that anchor,
t=u+v and x=u-v-j with u,v nonnegative and u&v=0.  Other active-parity
bits are P(u+d,v-d), where P(a,b) means a,b>=0 and a&b=0.

The LSD automaton reads the three disjoint digit pairs 00,10,01, retaining
the signed carries for each shift d, any overlap already seen, and the
coordinate residues.  All finite paths are allowed to terminate.  BFS to
transition closure is an exact computation over every finite u,v, not a
space-time cutoff.  All-zero contexts are added separately: each occurs
arbitrarily far outside the light cone at every clock phase/class.
"""
from __future__ import annotations

import argparse
from collections import deque
from functools import lru_cache
import hashlib
import json
from math import lcm
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent


def rule90(t: int, x: int) -> int:
    if t < abs(x) or (t + x) % 2:
        return 0
    return int(not (((t + x) // 2) & ((t - x) // 2)))


def context(t: int, x: int, radius: int) -> int:
    return sum(rule90(t, x + j) << (j + radius) for j in range(-radius, radius + 1))


def exact_column_patterns(radius: int, period: int, x: int, exclude_t0: bool = False):
    """Exact local patterns at one fixed spatial column, by a one-input DFA.

    Write t=2n+epsilon.  An active-parity feature at offset k is
    P(n+(epsilon+x+k)/2,n+(epsilon-x-k)/2).  Both signed additions
    read the same digit of n.  The nonzero-input flag distinguishes n=0.
    """
    result = {}
    state_count = 0
    for epsilon in (0, 1):
        active = [k for k in range(-radius, radius + 1) if (epsilon + x + k) % 2 == 0]
        start_carries = tuple(z for k in active for z in ((epsilon + x + k) // 2, (epsilon - x - k) // 2))

        @lru_cache(None)
        def step(carries, digit):
            new = []
            overlaps = 0
            for i in range(len(active)):
                a, b = digit + carries[2 * i], digit + carries[2 * i + 1]
                new.extend((a // 2, b // 2))
                overlaps |= ((a & 1) & (b & 1)) << i
            return tuple(new), overlaps

        @lru_cache(None)
        def terminal(carries, bad):
            while True:
                new, overlaps = step(carries, 0)
                bad |= overlaps
                if new == carries:
                    break
                carries = new
            return sum(
                int(carries[2 * i] == carries[2 * i + 1] == 0 and not ((bad >> i) & 1)) << (k + radius)
                for i, k in enumerate(active)
            )

        start = (start_carries, 0, 0, 1 % period, False)
        representatives = {start: (0, 0)}
        queue = deque([start])
        while queue:
            state = queue.popleft()
            carries, bad, residue, weight, nonzero = state
            n, depth = representatives[state]
            assert n % period == residue and bool(n) == nonzero
            if not (exclude_t0 and epsilon == 0 and not nonzero):
                pattern = terminal(carries, bad)
                t = 2 * n + epsilon
                assert context(t, x, radius) == pattern
                result.setdefault((t % period, pattern), t)
            for digit in (0, 1):
                new_carries, overlaps = step(carries, digit)
                successor = (new_carries, bad | overlaps, (residue + digit * weight) % period, 2 * weight % period, nonzero or bool(digit))
                if successor not in representatives:
                    representatives[successor] = (n + (digit << depth), depth + 1)
                    queue.append(successor)
        state_count += len(representatives)
    return result, {"states": state_count, "transitions": 2 * state_count, "patterns": len(result), "closure_complete": True}


def exact_contexts(radius: int, period: int, spatial: int, cap: int = 2_000_000):
    """Return complete (phase,xclass,pattern)->(t,x) witnesses.

    `radius` is the input-context radius, one larger than a factor radius.
    A cap aborts without returning a result, so cannot create false closure.
    """
    assert radius >= 0 and period > 0 and spatial > 0
    modulus = lcm(period, spatial)
    offsets = tuple(range(-radius, radius + 1))
    start_carries = tuple(z for d in offsets for z in (d, -d))

    @lru_cache(None)
    def step(carries, digit_u, digit_v):
        new = []
        overlaps = 0
        for i in range(len(offsets)):
            a = digit_u + carries[2 * i]
            b = digit_v + carries[2 * i + 1]
            new.extend((a // 2, b // 2))
            overlaps |= ((a & 1) & (b & 1)) << i
        return tuple(new), overlaps

    @lru_cache(None)
    def terminal(carries, bad):
        while True:
            new, overlaps = step(carries, 0, 0)
            bad |= overlaps
            if new == carries:
                break
            carries = new
        return sum(
            int(carries[2 * i] == carries[2 * i + 1] == 0 and not ((bad >> i) & 1)) << i
            for i in range(len(offsets))
        )

    # The representative finite integers are not part of the automaton state.
    start = (start_carries, 0, 0, 0, 1 % modulus)
    representatives = {start: (0, 0, 0)}
    queue = deque([start])
    feature_representatives = {}
    transitions = 0
    max_depth = 0
    while queue:
        state = queue.popleft()
        carries, bad, ru, rv, weight = state
        u, v, depth = representatives[state]
        features = terminal(carries, bad)
        feature_representatives.setdefault((features, ru, rv), (u, v))
        for digit_u, digit_v in ((0, 0), (1, 0), (0, 1)):
            new_carries, overlaps = step(carries, digit_u, digit_v)
            successor = (
                new_carries, bad | overlaps,
                (ru + digit_u * weight) % modulus,
                (rv + digit_v * weight) % modulus,
                2 * weight % modulus,
            )
            transitions += 1
            if successor not in representatives:
                if len(representatives) >= cap:
                    raise RuntimeError(f"State cap {cap} reached; closure NOT certified")
                representatives[successor] = (
                    u + (digit_u << depth), v + (digit_v << depth), depth + 1,
                )
                max_depth = max(max_depth, depth + 1)
                queue.append(successor)
        if transitions % 300000 == 0:
            print(json.dumps({"processed_states": transitions // 3, "reached_states": len(representatives)}), flush=True)

    result = {}
    for (features, ru, rv), (u, v) in feature_representatives.items():
        assert u >= 0 and v >= 0 and u & v == 0
        assert u % modulus == ru and v % modulus == rv
        direct = sum(
            int(u + d >= 0 and v - d >= 0 and not ((u + d) & (v - d))) << i
            for i, d in enumerate(offsets)
        )
        assert direct == features
        assert (features >> radius) & 1  # The chosen anchor is a 1.
        for anchor in range(-radius, radius + 1):
            pattern = 0
            for k in range(-radius, radius + 1):
                difference = k - anchor
                if difference % 2 == 0:
                    d = difference // 2
                    pattern |= ((features >> (d + radius)) & 1) << (k + radius)
            t, x = u + v, u - v - anchor
            key = ((ru + rv) % period, (ru - rv - anchor) % spatial, pattern)
            result.setdefault(key, (t, x))
    for phase in range(period):
        for xclass in range(spatial):
            t = phase
            x = xclass + spatial * (t + radius + 1)
            result.setdefault((phase, xclass, 0), (t, x))
    for (phase, xclass, pattern), (t, x) in result.items():
        assert t % period == phase and x % spatial == xclass
        assert context(t, x, radius) == pattern
    metadata = {
        "evidence": "C", "context_radius": radius, "period": period, "spatial": spatial,
        "modulus": modulus, "states": len(representatives), "transitions": transitions,
        "max_representative_digit_length": max_depth,
        "terminal_feature_residue_triples": len(feature_representatives),
        "contexts": len(result), "closure_complete": True,
        "every_context_has_directly_verified_actual_orbit_witness": True,
        "every_terminal_feature_vector_has_directly_verified_integer_witness": True,
    }
    assert transitions == 3 * len(representatives)
    return result, metadata


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--radius", type=int, default=3, help="Context radius (factor radius+1)")
    parser.add_argument("--period", type=int, default=4)
    parser.add_argument("--spatial", type=int, default=14)
    parser.add_argument("--cap", type=int, default=2_000_000)
    args = parser.parse_args()
    output = HERE / f"r90-exact-contexts-r{args.radius}-T{args.period}-q{args.spatial}.json"
    assert not output.exists(), "Preserve previous outputs."
    start = time.monotonic()
    contexts, metadata = exact_contexts(args.radius, args.period, args.spatial, args.cap)
    metadata["seconds"] = time.monotonic() - start
    metadata["witnesses"] = [dict(phase=p, xclass=x, pattern=s, t=t, x=xx) for (p, x, s), (t, xx) in sorted(contexts.items())]
    output.write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({k: v for k, v in metadata.items() if k != "witnesses"}), flush=True)
    print(json.dumps({"path": str(output), "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
