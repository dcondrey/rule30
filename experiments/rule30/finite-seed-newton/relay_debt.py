"""Remove the zero-counter boundary and certify all relay lengths."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path

from defect_rank import assemble, core_step, inverse_prefix, normalize
from supports import nonnegative
from survivors import CAP_PATH, cap_language, word
from verify import numbered_block, numbered_rows
from zero_suffix import (
    DRIVE, Stop, cap_prefix_width, cap_states, finite_predecessor, inverse_history,
    stopping_witness,
)


HERE = Path(__file__).resolve().parent


def core_width(core: int) -> int:
    nonnegative(core, "core")
    if core & 127 == 2:
        raise ValueError("core must be relay-normalized")
    return core.bit_length() if core else -5


def debt_orbit(core: int, blocks: int) -> tuple[tuple[int, int], ...]:
    core_width(core)
    nonnegative(blocks, "blocks")
    balance = 0
    result = [(balance, core)]
    for _ in range(blocks):
        change, core = core_step(core)
        balance += change
        result.append((balance, core))
    return tuple(result)


def core_predecessor(core: int) -> tuple[int, int] | None:
    core_width(core)
    result = None
    for output_layers in range(4):
        history = inverse_history(assemble(output_layers, core), 1)
        if history is None:
            continue
        input_layers, before = normalize(history[0])
        if input_layers != 1:
            continue
        if result is not None:
            raise AssertionError("two distinct normalized core predecessors violate finite-row injectivity")
        result = before, output_layers - 1
    return result


def required_buffer(core: int, blocks: int) -> int | None:
    orbit = debt_orbit(core, blocks)
    if any(cap_prefix_width(current) is not None for _, current in orbit):
        return None
    return 1 - min(balance for balance, _ in orbit)


def quiet_buffer(core: int, blocks: int) -> int | None:
    nonnegative(blocks, "blocks")
    orbit = debt_orbit(core, blocks + 1)
    if any(cap_prefix_width(current) is not None for _, current in orbit[:-1]):
        return None
    return -min(balance for balance, _ in orbit)


def bounded_quiet_minimum(width: int, blocks: int) -> tuple[int, int, int] | None:
    nonnegative(width, "width")
    nonnegative(blocks, "blocks")
    result = None
    for core in range(1 << width):
        if core & 127 == 2:
            continue
        layers = quiet_buffer(core, blocks)
        if layers is None:
            continue
        initial_width = 7 * layers + core_width(core)
        if initial_width <= width:
            candidate = initial_width, layers, core
            if result is None or candidate < result:
                result = candidate
    return result


def bounded_positive_minimum(width: int, blocks: int) -> tuple[int, int, int] | None:
    nonnegative(width, "width")
    nonnegative(blocks, "blocks")
    result = None
    for core in range(1 << max(width - 7, 0)):
        if core & 127 == 2:
            continue
        layers = required_buffer(core, blocks)
        if layers is None:
            continue
        initial_width = 7 * layers + core_width(core)
        if initial_width > width:
            continue
        candidate = initial_width, layers, core
        if result is None or candidate < result:
            result = candidate
    return result


def verify_prepend() -> dict:
    assert all(state & 127 != 2 for state in cap_states())
    for prefix in range(2, 256, 4):
        prefixed = 2 | (prefix << 7)
        outer, _ = numbered_block(prefixed & 2047, prefixed >> 11, 11, DRIVE)
        inner, _ = numbered_block(prefix & 15, prefix >> 4, 4, DRIVE)
        assert outer == 2 | (inner << 7)
        phases = list(numbered_rows(prefixed, 4, DRIVE))
        assert [row[6] for row in phases[:4]] == list(DRIVE)
    return {"complete_eight_cell_tail_cones": 64,
            "cap_words_disjoint_from_relay_head": len(cap_states())}


def verify_core_inverse(width: int = 12) -> dict:
    nonnegative(width, "width")
    target = sum(2 << (7 * j) for j in range(4))
    four_relays = inverse_prefix(target, 28)
    assert four_relays == inverse_prefix(target, 28, independent=True)
    assert len(four_relays) == 30 and all(source & 16383 == 258 for source in four_relays)
    checked = 0
    roots = 0
    for core in range(1 << width):
        if core & 127 == 2:
            continue
        change, successor = core_step(core)
        assert core_predecessor(successor) == (core, change)
        parent = core_predecessor(core)
        if parent is None:
            roots += 1
        else:
            before, change = parent
            final = list(numbered_rows(assemble(1, before), 4, DRIVE))[-1]
            packed = sum(bit << position for position, bit in enumerate(final))
            assert normalize(packed) == (change + 1, core)
        checked += 1
    return {"normalized_cores": checked, "roots_without_a_finite_core_predecessor": roots,
            "width_limit": width, "four_output_relay_cones": len(four_relays)}


def verify_positive_minima() -> list[dict]:
    capture = cap_language()
    result = []
    for blocks in range(4):
        minimum = bounded_positive_minimum(13, blocks)
        candidates = []
        for tail in range(64):
            seed = 2 | (tail << 7)
            rows = tuple(sum(bit << position for position, bit in enumerate(row))
                         for row in numbered_rows(seed, 4 * blocks, DRIVE))
            if all(normalize(row)[0] > 0 and not capture.accepts(word(row))
                   for row in rows[::4]):
                candidates.append(seed.bit_length())
        assert minimum is not None and minimum[0] == min(candidates)
        width, layers, core = minimum
        result.append({"blocks": blocks, "minimum_positive_counter_width": width,
                       "initial_counter": layers, "initial_core": core,
                       "witness_seed": assemble(layers, core),
                       "independent_initial_rows_through_width_13": 64})
    assert [row["minimum_positive_counter_width"] for row in result] == [2, 9, 12, 13]
    return result


def verify_quiet_minima() -> list[dict]:
    capture = cap_language()
    result = []
    for blocks in range(4):
        minimum = bounded_quiet_minimum(6, blocks)
        candidates = []
        for seed in range(2, 64, 4):
            rows = tuple(sum(bit << position for position, bit in enumerate(row))
                         for row in numbered_rows(seed, 4 * blocks, DRIVE))
            if all(not row & 1 and not capture.accepts(word(row)) for row in rows[::4]):
                candidates.append(seed.bit_length())
        assert minimum is not None and minimum[0] == min(candidates)
        width, layers, core = minimum
        result.append({"blocks": blocks, "minimum_quiet_width": width,
                       "initial_counter": layers, "initial_core": core,
                       "witness_seed": assemble(layers, core),
                       "independent_initial_01_rows_through_width_6": 16})
    assert [row["minimum_quiet_width"] for row in result] == [2, 2, 6, 6]
    return result


@dataclass(frozen=True)
class Shield:
    core: int
    stop: Stop


def build_shields(width: int = 8, layers: int = 6, block_limit: int = 1000) -> tuple[Shield, ...]:
    nonnegative(width, "width")
    nonnegative(layers, "layers")
    nonnegative(block_limit, "block_limit")
    if layers < 1:
        raise ValueError("a shield must contain at least one relay")
    result = []
    for core in range(1 << width):
        if core & 127 == 2:
            continue
        stop = stopping_witness(assemble(layers, core), block_limit)
        if stop.kind != "cap":
            raise RuntimeError(f"shield for core {core} rises at block {stop.block}")
        result.append(Shield(core, stop))
    return tuple(result)


def verify_shields(shields: tuple[Shield, ...], width: int, layers: int) -> dict:
    nonnegative(width, "width")
    nonnegative(layers, "layers")
    assert layers > 0
    expected = {core for core in range(1 << width) if core & 127 != 2}
    assert len(shields) == len(expected) == len({shield.core for shield in shields})
    assert {shield.core for shield in shields} == expected
    capture = cap_language()
    explicit = cap_language(finite_zero_suffix=False)
    cells = inverse_steps = core_steps = 0
    for shield in shields:
        core, stop = shield.core, shield.stop
        assert stop.seed == assemble(layers, core) and stop.kind == "cap"
        assert type(stop.block) is int and stop.block >= 0
        assert type(stop.prefix_width) is int and stop.prefix_width >= 14
        orbit = debt_orbit(core, stop.block)
        previous = None
        for time, row in enumerate(numbered_rows(stop.seed, 4 * stop.block, DRIVE)):
            packed = sum(bit << position for position, bit in enumerate(row))
            cells += len(row)
            if previous is not None:
                assert finite_predecessor(packed, DRIVE[(time - 1) % 4]) == previous
                inverse_steps += 1
            previous = packed
            if time % 4:
                continue
            block = time // 4
            balance, current = orbit[block]
            assert normalize(packed) == (layers + balance, current)
            assert layers + balance > 0
            assert core_width(current) == core_width(core) + 4 * block - 7 * balance
            core_steps += int(block > 0)
            captured = capture.accepts(word(packed))
            assert captured == capture.accepts(word(current))
            assert not packed & 1
            if block < stop.block:
                assert not captured
            else:
                assert captured and cap_prefix_width(packed) == stop.prefix_width
                prefix = tuple(row[:stop.prefix_width])
                prefix += (0,) * (stop.prefix_width - len(prefix))
                assert explicit.accepts(prefix)
    maximum = max(shield.stop.block for shield in shields)
    return {"initial_core_width_limit": width, "shield_layers": layers,
            "complete_normalized_cores": len(shields), "maximum_first_cap_block": maximum,
            "maximum_initial_core_cone": max(shield.stop.cone_width - 7 * layers
                                             for shield in shields),
            "sharp_cores": [shield.core for shield in shields if shield.stop.block == maximum],
            "numbered_rule_cells": cells, "zero_suffix_inverse_steps": inverse_steps,
            "complete_core_steps": core_steps}


def main() -> None:
    shields = build_shields()
    checked = verify_shields(shields, 8, 6)
    assert checked["complete_normalized_cores"] == 254
    assert checked["maximum_first_cap_block"] == 66
    artifact = json.dumps({"initial_core_width_limit": 8, "shield_layers": 6,
                           "shields": [{"core": shield.core,
                                        "stop": {**asdict(shield.stop), "seed": str(shield.stop.seed)}}
                                       for shield in shields]}, separators=(",", ":")) + "\n"
    name = "relay-shield-certificate.json"
    (HERE / name).write_text(artifact)
    report = {
        "status": "passed",
        "scope": "All-length lifting and deshielding; exact cap-or-unbounded-debt criterion with no zero-counter boundary. Every 01 seed whose initial complete normalized core has width at most eight rises or captures by block 66, for every initial relay count. General uncaptured-core debt remains unproved; entry to K union D remains unproved.",
        "local_induction_cones": verify_prepend(), "shields": checked,
        "exact_core_inverse": verify_core_inverse(),
        "positive_counter_minima": verify_positive_minima(),
        "quiet_minima_with_zero_counter": verify_quiet_minima(),
        "certificate": name, "certificate_sha256": hashlib.sha256(artifact.encode()).hexdigest(),
        "sha256": {filename: hashlib.sha256((HERE / filename).read_bytes()).hexdigest()
                   for filename in ("RESULTS.md", "relay_debt.py", "test_relay_debt.py",
                                    "defect_rank.py", "zero_suffix.py", "survivors.py", "verify.py")},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    (HERE / "relay-debt-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "shields": checked,
                      "local_induction_cones": report["local_induction_cones"],
                      "exact_core_inverse": report["exact_core_inverse"]}, indent=2))


if __name__ == "__main__":
    main()
