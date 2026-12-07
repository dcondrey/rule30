"""Exact relay-normalized dynamics and finite-seed bounds on defect position."""

from __future__ import annotations

from collections import Counter
from functools import cache
import hashlib
import json
from pathlib import Path

from additive_rank import edge_output
from supports import evaluate, finite_seed_supports, nonnegative
from survivors import CAP_PATH, macro
from verify import numbered_block, numbered_rows


HERE = Path(__file__).resolve().parent


def normalize(row: int) -> tuple[int, int]:
    nonnegative(row, "row")
    layers = 0
    while row & 127 == 2:
        row >>= 7
        layers += 1
    return layers, row


def assemble(layers: int, core: int) -> int:
    nonnegative(layers, "layers")
    nonnegative(core, "core")
    if core & 127 == 2:
        raise ValueError("core must be relay-normalized")
    return (core << (7 * layers)) | sum(2 << (7 * j) for j in range(layers))


def advance(layers: int, core: int) -> tuple[int, int]:
    nonnegative(layers, "layers")
    nonnegative(core, "core")
    if core & 127 == 2:
        raise ValueError("core must be relay-normalized")
    if layers == 0:
        return normalize(macro(core))
    generated, successor = normalize(macro(2 | (core << 7)))
    return layers - 1 + generated, successor


def core_step(core: int) -> tuple[int, int]:
    layers, successor = advance(1, core)
    return layers - 1, successor


@cache
def bulk_gates(independent: bool) -> tuple[int, ...]:
    result = tuple(edge_output(edge, 1, independent) for edge in range(512))
    assert all(result[edge] ^ result[edge ^ 1] == 1 for edge in range(512))
    return result


def inverse_prefix(target: int, width: int, independent: bool = False) -> tuple[int, ...]:
    nonnegative(target, "target")
    if type(width) is not int or width < 4 or target.bit_length() > width:
        raise ValueError("prefix width must be an integer at least four and contain the target")
    gates = bulk_gates(independent)
    mask = (1 << width) - 1
    result = []
    for tail in range(256):
        source = tail << (width - 4)
        for output_position in range(width - 1, 3, -1):
            input_position = output_position - 4
            window = (source >> input_position) & 511
            if gates[window] ^ ((target >> output_position) & 1):
                source |= 1 << input_position
        if independent:
            output, _ = numbered_block(source & mask, source >> width, width, (0, 0, 1, 1))
        else:
            output = macro(source) & mask
        if output == target:
            result.append(source)
    return tuple(sorted(result))


def verify_relay_bound() -> dict:
    cases = []
    for layers in (3, 4):
        target = sum(2 << (7 * j) for j in range(layers))
        preimages = inverse_prefix(target, 7 * layers)
        assert preimages == inverse_prefix(target, 7 * layers, independent=True)
        if layers == 3:
            assert {source & 127 for source in preimages} == {2, 49, 81}
        else:
            assert all(source & 16383 == 258 for source in preimages)
        cases.append({"output_relay_layers": layers, "input_bits": 7 * layers + 4,
                      "preimages": list(preimages), "preimage_count": len(preimages)})
    rows = list(numbered_rows(9585922, 108, (0, 0, 1, 1)))
    cap = next(c for c in json.loads(CAP_PATH.read_text()) if c["name"] == "X")
    for block in range(28):
        packed = sum(bit << i for i, bit in enumerate(rows[4 * block]))
        assert packed & 1 == 0
        core = normalize(packed)[1]
        assert (core & 16383 in cap["states"]) == (block == 27)
    initial = normalize(9585922)
    successor = normalize(sum(bit << i for i, bit in enumerate(rows[4])))
    assert initial == (1, 74890) and successor == (3, 76)
    return {"inverse_cones": cases, "quiet_block_delta_bounds": [-1, 2],
            "sharp_clean_return_seed": 9585922, "sharp_initial": initial,
            "sharp_successor": successor, "sharp_cap_block": 27}


def verify_profile_collision() -> dict:
    rows = list(numbered_rows(4454, 92, (0, 0, 1, 1)))
    cap = next(c for c in json.loads(CAP_PATH.read_text()) if c["name"] == "X")
    packed = [sum(bit << i for i, bit in enumerate(rows[4 * block])) for block in range(24)]
    for block, row in enumerate(packed):
        assert row & 1 == 0
        assert (normalize(row)[1] & 16383 in cap["states"]) == (block == 23)
    for row in packed[2:18]:
        assert row & 31 in (2, 10)
    first, later = normalize(packed[2]), normalize(packed[17])
    assert first[0] == later[0] == 0
    assert first[1] & 16383 == later[1] & 16383 == 7138
    assert first[1] != later[1]
    return {"seed": 4454, "blocks": [2, 17], "relay_count": 0,
            "core_prefix_bits": 14, "core_prefix": 7138,
            "full_cores": [str(first[1]), str(later[1])],
            "core_widths": [first[1].bit_length(), later[1].bit_length()],
            "consecutive_uncaptured_clean_returns": 15, "cap_block": 23, "cap_prefix": 4618}


def clock_escape(row: int, limit: int) -> dict:
    nonnegative(row, "row")
    nonnegative(limit, "limit")
    width = row.bit_length()
    if limit >= width:
        raise ValueError("the core-width limit must be smaller than the physical row width")
    edge = tuple((row >> (width - j - 1)) & 1 for j in range(limit + 1))
    support = finite_seed_supports(edge, limit)[-1]
    sampled = frozenset(index >> 2 for index in support if index & 3 == 0)
    period = 1 << max(sampled, default=0).bit_length()
    assert period <= 1 << max(limit - 2, 0)
    for block in range(period + 6):
        expected = int((width + 4 * block - limit) % 7 == 2)
        actual = evaluate(sampled, block)
        assert actual == evaluate(support, 4 * block)
        if actual != expected:
            return {"seed": row, "initial_width": width, "core_width_limit": limit,
                    "sampled_support": sorted(sampled), "period_blocks": period,
                    "witness_block": block, "right_diagonal_cell": actual,
                    "relay_cell": expected, "maximum_bounded_core_run": period + 5}
    raise AssertionError("a power-of-two clock agreed with all seven relay phases")


def bounded_core_ranks(width: int) -> dict[int, int]:
    if type(width) is not int or not 0 <= width <= 14:
        raise ValueError("certificate width must be an integer from zero through fourteen")
    states = {core for core in range(1 << width) if core & 127 != 2}
    ranks = {}
    for core in sorted(states):
        path = []
        active = set()
        current = core
        while current in states and current not in ranks:
            if current in active:
                raise AssertionError("a finite normalized-core cycle contradicts the diagonal clock")
            path.append(current)
            active.add(current)
            current = core_step(current)[1]
        rank = ranks.get(current, 0)
        for current in reversed(path):
            rank += 1
            ranks[current] = rank
    return ranks


def verify_core_ranks(width: int, ranks: dict[int, int]) -> dict:
    assert set(ranks) == {core for core in range(1 << width) if core & 127 != 2}
    exits = 0
    for core, rank in ranks.items():
        assert type(rank) is int and rank > 0
        initial = 2 | (core << 7)
        final = list(numbered_rows(initial, 4, (0, 0, 1, 1)))[-1]
        numbered = sum(bit << i for i, bit in enumerate(final))
        generated, successor = normalize(numbered)
        assert (generated - 1, successor) == core_step(core)
        if successor in ranks:
            assert ranks[successor] < rank
        else:
            assert successor.bit_length() > width
            exits += 1
    return {"width": width, "states": len(ranks), "numbered_rule_transitions": len(ranks),
            "maximum_rank": max(ranks.values()), "rank_distribution": dict(sorted(Counter(ranks.values()).items())),
            "exits": exits}


def verify_normalized_dynamics() -> dict:
    checked = 0
    for seed in (0, 2, 14, 138, 258, 570, 2050, 35234, 539146):
        state = normalize(seed)
        rows = list(numbered_rows(seed, 24, (0, 0, 1, 1)))
        for time in range(0, 25, 4):
            row = sum(bit << i for i, bit in enumerate(rows[time]))
            assert assemble(*state) == row and normalize(row) == state
            checked += 1
            if time < 24:
                state = advance(*state)
    for layers in (1, 2, 4, 8):
        for core in (0, 14, 16, 34, 138, 570):
            seed = assemble(layers, core)
            assert assemble(*advance(layers, core)) == macro(seed)
            checked += 1
    return {"cases": checked, "regenerated_relay": [list(normalize(row)) for row in (138, 2050, 35234)]}


def verify_clock_witness(saved: dict) -> dict:
    seed, limit = saved["seed"], saved["core_width_limit"]
    period = saved["period_blocks"]
    sampled = frozenset(saved["sampled_support"])
    rows = list(numbered_rows(seed, 4 * (2 * period), (0, 0, 1, 1)))
    cells = []
    for block in range(2 * period + 1):
        row = rows[4 * block]
        position = len(row) - limit
        actual = row[position - 1]
        assert actual == evaluate(sampled, block)
        cells.append(actual)
    assert cells[:period] == cells[period:2 * period]
    if period > 1:
        assert cells[:period // 2] != cells[period // 2:period]
    block = saved["witness_block"]
    row = sum(bit << i for i, bit in enumerate(rows[4 * block]))
    core_width = normalize(row)[1].bit_length()
    assert core_width > limit
    assert cells[block] == saved["right_diagonal_cell"] != saved["relay_cell"]
    return {**saved, "witness_core_width": core_width, "numbered_rule_clock_samples": len(cells)}


def main() -> None:
    width = 14
    ranks = bounded_core_ranks(width)
    artifact = json.dumps({"width": width, "ranks": {str(core): rank for core, rank in sorted(ranks.items())}}, separators=(",", ":")) + "\n"
    (HERE / "defect-rank-certificate.json").write_text(artifact)
    clocks = []
    for core in (0, 16, 32, 33, 34, 37, 138, 570):
        seed = assemble(3, core)
        clocks.append(verify_clock_witness(clock_escape(seed, 8)))
    clocks.append(verify_clock_witness(clock_escape(66434, 14)))
    report = {"status": "passed", "scope": "Exact relay-normalized dynamics, at most two regenerated relays per quiet block, seed-specific core-width escape certificates, a decreasing complete-core rank through fourteen cells, and a certified quiet profile collision; no total capture theorem.",
              "normalized_dynamics": verify_normalized_dynamics(),
              "relay_creation_bound": verify_relay_bound(), "profile_collision": verify_profile_collision(),
              "bounded_core_rank": verify_core_ranks(width, ranks), "clock_witnesses": clocks,
              "certificate_sha256": hashlib.sha256(artifact.encode()).hexdigest(),
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("RESULTS.md", "defect_rank.py", "supports.py", "additive_rank.py", "quiet_returns.py", "survivors.py", "verify.py", "test_defect_rank.py")},
              "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}
    (HERE / "defect-rank-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "bounded_core_rank": report["bounded_core_rank"],
                      "clock_witnesses": [{key: row[key] for key in ("seed", "period_blocks", "witness_block", "witness_core_width")} for row in clocks]}, indent=2))


if __name__ == "__main__":
    main()
