"""An autonomous triangular affine CA with a non-2-automatic finite-seed orbit.

This checks a four-track counterexample, not Rule 30 or a Newton iterate.
The all-length routing and elementary language proof are in the companion
report.  Bounded controls compare the destination-based CA rule with a
separate source-routing implementation and the proved piecewise trajectory.

Run: uv run --offline --no-project python experiments/rule30/p3_triangular_ca_automaticity.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def route(o: int, b: int, right: int, left: int) -> tuple[int, int]:
    """Right/left departures at one source cell; arithmetic is over F_2."""
    return ((1 ^ b) & right) ^ (o & left), (b & right) ^ ((1 ^ o) & left)


def routed_by_cases(o: int, b: int, right: int, left: int) -> tuple[int, int]:
    departures = [0, 0]
    if right:
        departures[int(bool(b))] ^= 1
    if left:
        departures[0 if o else 1] ^= 1
    return tuple(departures)


def step(rows: tuple[list[int], ...]) -> tuple[list[int], ...]:
    """Literal destination-based radius-two CA on a zero-padded interval."""
    o, b, right, left = rows
    width = len(o)
    out = [[0] * width for _ in range(4)]
    for x in range(width):
        out[0][x] = o[x]
        out[1][x] = b[x - 1] if x else 0
        if x >= 2:
            out[2][x] = ((1 ^ b[x - 2]) & right[x - 2]) ^ (o[x - 2] & left[x - 2])
        if x + 2 < width:
            out[3][x] = (b[x + 2] & right[x + 2]) ^ ((1 ^ o[x + 2]) & left[x + 2])
    return tuple(out)


def step_by_routing(rows: tuple[list[int], ...]) -> tuple[list[int], ...]:
    """Independent source-based rule, including marker evolution."""
    width = len(rows[0])
    out = [[0] * width for _ in range(4)]
    for x in range(width):
        if rows[0][x]:
            out[0][x] ^= 1
        if rows[1][x] and x + 1 < width:
            out[1][x + 1] ^= 1
        if rows[2][x]:
            target, direction = (x - 2, 3) if rows[1][x] else (x + 2, 2)
            if 0 <= target < width:
                out[direction][target] ^= 1
        if rows[3][x]:
            target, direction = (x + 2, 2) if rows[0][x] else (x - 2, 3)
            if 0 <= target < width:
                out[direction][target] ^= 1
    return tuple(out)


def claimed_particle(time: int) -> tuple[int, str]:
    assert time >= 0
    if time == 0:
        return 0, "R"
    origin_time = 0
    while 3 * origin_time + 2 < time:
        origin_time = 3 * origin_time + 2
    collision = 2 * origin_time + 1
    next_origin = 3 * origin_time + 2
    if time <= collision:
        return 2 * (time - origin_time), "R"
    return 2 * (next_origin - time), "L"


def origin_bit(time: int) -> int:
    """Exact query in O(log^2(time+2)) conservative bit work, no CA replay."""
    if time < 0:
        raise ValueError("time must be nonnegative")
    q = time + 1
    while q > 1 and q % 3 == 0:
        q //= 3
    return int(q == 1)


def symbolic_itinerary_checks() -> dict:
    """Affine pairs (coefficient of T, constant) certify identities for all T."""
    def plus(a, b):
        return a[0] + b[0], a[1] + b[1]

    def minus(a, b):
        return a[0] - b[0], a[1] - b[1]

    def scale(k, a):
        return k * a[0], k * a[1]

    initial, collision, returned = (1, 0), (2, 1), (3, 2)
    wall_at_collision = plus(collision, (0, 1))
    outward_distance = scale(2, minus(collision, initial))
    return_distance = scale(2, minus(returned, collision))
    assert outward_distance == wall_at_collision == return_distance == (2, 2)
    assert minus(collision, initial) == minus(returned, collision) == (1, 1)
    # Outbound gap x(t)-b(t)=t-2T-1 has slope one in t: first zero is C.
    assert minus(scale(2, minus(collision, initial)), plus(collision, (0, 1))) == (0, 0)
    # If T=3^k-1, then 3T+2=3^(k+1)-1, coefficientwise in 3^k.
    assert plus(scale(3, (1, -1)), (0, 2)) == (3, -1)
    return {
        "collision_time_affine_in_T": list(collision),
        "next_origin_time_affine_in_T": list(returned),
        "both_leg_durations": [1, 1],
        "collision_position": [2, 2],
        "outbound_gap_formula": "t - 2*T - 1",
        "T_k": "3^k - 1",
    }


def verify() -> dict:
    local_table = []
    linearity_cases = 0
    for o in range(2):
        for b in range(2):
            for z in range(4):
                right, left = z & 1, z >> 1
                result = route(o, b, right, left)
                assert result == routed_by_cases(o, b, right, left)
                if z in (1, 2):
                    assert sum(result) == 1
                local_table.append([o, b, right, left, *result])
                for w in range(4):
                    u = route(o, b, w & 1, w >> 1)
                    v = route(o, b, (z ^ w) & 1, (z ^ w) >> 1)
                    assert v == tuple(a ^ c for a, c in zip(result, u))
                    linearity_cases += 1
            assert route(o, b, 0, 0) == (0, 0)

    horizon = 82
    origin = 2 * horizon + 3
    width = 2 * origin + 1
    rows = tuple([0] * width for _ in range(4))
    rows[0][origin] = rows[2][origin] = 1
    rows[1][origin + 1] = 1
    visits, collisions = [], []
    for t in range(horizon + 1):
        assert [x - origin for x, bit in enumerate(rows[0]) if bit] == [0]
        assert [x - origin for x, bit in enumerate(rows[1]) if bit] == [t + 1]
        particles = [(x - origin, direction) for track, direction in ((2, "R"), (3, "L"))
                     for x, bit in enumerate(rows[track]) if bit]
        assert particles == [claimed_particle(t)]
        position, direction = particles[0]
        observed = rows[2][origin] ^ rows[3][origin]
        assert observed == origin_bit(t)
        if observed:
            visits.append(t)
        if direction == "R" and position == t + 1:
            collisions.append({"time": t, "position": position})
        if t < horizon:
            direct = step(rows)
            assert direct == step_by_routing(rows)
            rows = direct
    assert visits == [0, 2, 8, 26, 80]
    assert collisions == [{"time": 1, "position": 2}, {"time": 5, "position": 6},
                          {"time": 17, "position": 18}, {"time": 53, "position": 54}]

    arithmetic_controls = []
    for exponent in (0, 1, 2, 5, 20, 1000):
        visit = 3 ** exponent - 1
        assert origin_bit(visit) == 1
        if exponent >= 1:
            assert origin_bit(visit - 1) == origin_bit(visit + 1) == 0
        arithmetic_controls.append({"exponent": exponent, "time_bit_length": visit.bit_length(),
                                    "visit": 1, "neighbors": [0, 0] if exponent else None,
                                    "validation": "integer query only; no trajectory generation"})

    root = Path(__file__).resolve().parents[2]
    paths = [Path(__file__).resolve(), root / "docs/rule30/RESULTS-p3-triangular-ca-automaticity.md"]
    return {
        "status": "PASS",
        "scope": "Autonomous four-track triangular affine CA counterexample; not Rule 30 or actual Newton",
        "all_length_proof": "Report: exact bouncing itinerary and irrational accepted-length density",
        "local_routing_truth_cases": len(local_table),
        "routing_table_columns": ["o", "b", "R", "L", "right_departure", "left_departure"],
        "routing_table": local_table,
        "upper_linearity_cases": linearity_cases,
        "symbolic_itinerary": symbolic_itinerary_checks(),
        "finite_controls": {"horizon": horizon, "complete_rows": horizon + 1,
                            "independent_step_comparisons": horizon,
                            "origin_visits": visits, "wall_collisions": collisions},
        "large_index_arithmetic_controls": arithmetic_controls,
        "nonautomaticity": {"binary_lengths": "ceil(k*log_2(3)), k>=1; plus the finite t=0 exception",
                             "length_set_density": "1/log_2(3), irrational",
                             "external_nonautomaticity_theorem_required": False},
        "query_complexity": "O(log^2(t+2)) conservative bit work; O(log(t+2)) space",
        "sources": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
    }


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-triangular-ca-automaticity.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "local_cases": result["local_routing_truth_cases"],
                      "finite_controls": result["finite_controls"]}))
