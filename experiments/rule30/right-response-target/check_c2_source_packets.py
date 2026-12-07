"""Check actual packets and bounded moving-edge normal forms; no RP claim.

All-time proofs and the exact remaining gap are in RIGHT_RESPONSE_TARGET.md,
sections 11--13. Integers represent complete rows with an infinite zero tail.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from check_targets import step_packed, step_table
from cross_domain_checks import DRIVE, forest_steps, forests, interaction, path_count


DEGREE = 192
MASK = (1 << (DEGREE + 1)) - 1


def multiply(first: int, second: int) -> int:
    result = 0
    while second:
        low = second & -second
        result ^= first << (low.bit_length() - 1)
        second ^= low
    return result & MASK


def powers(base: int, limit: int) -> list[int]:
    result = [1]
    for _ in range(limit):
        result.append(multiply(result[-1], base))
    return result


R = sum(1 << ((1 << height) - 1) for height in range(1, 9)
        if (1 << height) - 1 <= DEGREE)
RPOW = powers(R, DEGREE + 1)


def source(time: int, site: int) -> int:
    return (RPOW[site + 1] << time) & MASK


def boundary(time: int) -> int:
    return (R << time) & MASK


def project_visible(series: int) -> int:
    return sum(((series >> (4 * time)) & 1) << time
               for time in range(DEGREE // 4 + 1))


def project_transfer(time: int, exponent: int) -> int:
    assert time >= -1 and exponent >= 1
    arrival, half = time + exponent, exponent // 2
    residue = arrival % 4
    if exponent % 2 == 0:
        if residue:
            return 0
    elif residue == 2:
        arrival += 2
        half += 1
    elif residue:
        return 0
    return (powers(1 ^ R, half)[half] << (arrival // 4)) & ((1 << (DEGREE // 4 + 1)) - 1)


def check_visible_projection() -> dict:
    source_cases, boundary_cases, initial_cases = 0, 0, 0
    for time in range(16):
        for site in range(1, 33):
            projected = project_visible(source(time, site))
            independent = sum((path_count(4 * index - time - 1, site + 1) & 1) << index
                              for index in range(DEGREE // 4 + 1))
            assert projected == project_transfer(time, site + 1) == independent
            if (time + site) % 2 == 0:
                assert not projected
            assert bool(projected) == (bool(time % 2) if site % 2 == 0
                                       else (time + site + 1) % 4 == 0)
            source_cases += 1
        projected = project_visible(boundary(time))
        independent = sum((path_count(4 * index - time - 1, 1) & 1) << index
                          for index in range(DEGREE // 4 + 1))
        assert projected == project_transfer(time, 1) == independent
        assert source(time, 1) ^ source(time + 1, 2) == boundary(time + 1)
        assert boundary(time) ^ source(time + 1, 1) == 1 << (time + 1)
        boundary_cases += 1
    initial_mask = (1 << (DEGREE // 4)) - 1
    for site in range(1, 33):
        projected = project_visible(RPOW[site] >> 1) & initial_mask
        independent = sum((path_count(4 * index, site) & 1) << index
                          for index in range(DEGREE // 4))
        assert projected == project_transfer(-1, site) & initial_mask == independent
        initial_cases += 1
    invisible = [(2, 4), (6, 8), (9, 11), (4, 1)]
    assert all(project_visible(source(*label)) == 0 for label in invisible)
    return {"source_projection_cases": source_cases, "boundary_projection_cases": boundary_cases,
            "initial_projection_cases": initial_cases,
            "physical_coefficient_cutoff": DEGREE,
            "initial_physical_coefficient_cutoff": DEGREE - 4,
            "individually_invisible_controls": invisible}


def transfer_by_walk(time: int, site: int) -> int:
    live, series = set(), 0
    for observation in range(DEGREE + 1):
        if observation == time + 1:
            live.add(site + 1)
        if 1 in live:
            series |= 1 << observation
        following = set()
        for position in live:
            following.symmetric_difference_update({position + 1})
            if position > 1:
                following.symmetric_difference_update({position - 1})
        live = following
    return series


def check_observable_rewrites(first: dict) -> dict:
    actual = {(event["time"], event["site"]): event for event in first["events"]}
    labels = [(4, 3), (5, 4), (5, 2)]
    creators = [[0, 1, 1, 0], [1, 0, 1, 0], [1, 0, 1, 0]]
    expected = [R << 1, multiply(R, 1 ^ R) << 2, (1 ^ R) << 2]
    projected_mask = (1 << (DEGREE // 4 + 1)) - 1
    terms = []
    for label, creator, formula in zip(labels, creators, expected):
        event = actual[label]
        assert event["creator"] == creator and event["collision"] == 1
        assert event["boundary_correction"] == 0
        response = source(*label)
        assert response == transfer_by_walk(*label)
        projection = project_visible(response)
        assert projection == formula & projected_mask and projection
        first_visible = 4 * ((projection & -projection).bit_length() - 1)
        terms.append({"label": label, "actual_event": event, "projected_series_bits": projection,
                      "first_visible_time": first_visible})
    assert [term["first_visible_time"] for term in terms] == [8, 12, 8]
    assert source(4, 3) ^ source(5, 4) ^ source(5, 2) == 0
    assert (expected[0] ^ expected[1] ^ expected[2]) & projected_mask == 0
    new_leaves = {("source", time, site) for time, site in labels}
    prior_leaves = {("source", 4, 1), ("source", 5, 2), ("drive", 5, 1)}
    assert (4, 1) in actual and DRIVE[5 % 4] == 1

    def evaluate(leaves: set[tuple[str, int, int]]) -> int:
        result = 0
        for kind, time, site in leaves:
            if kind == "source":
                assert (time, site) in actual
                result ^= source(time, site)
            else:
                assert kind == "drive" and site == 1 and DRIVE[time % 4]
                result ^= boundary(time)
        return result

    assert evaluate(new_leaves) == evaluate(prior_leaves) == 0
    assert new_leaves & prior_leaves == {("source", 5, 2)}
    assert evaluate(new_leaves ^ prior_leaves) == 0
    assert evaluate(new_leaves | prior_leaves) == source(5, 2)
    assert project_visible(evaluate(new_leaves | prior_leaves)) != 0
    lifetime_sum = source(4, 1) ^ source(5, 2) ^ source(4, 3) ^ source(5, 4)
    assert lifetime_sum == source(4, 1) and project_visible(lifetime_sum) == 0
    for site in (1, 3):
        tail = first["rows"][5] >> site
        assert (tail & -tail).bit_length() == 2
        assert actual[4, site]["endpoint_change"] == 1
        assert actual[5, site + 1]["endpoint_change"] == -1
        assert project_visible(source(4, site) ^ source(5, site + 1) ^ boundary(5)) == 0
    derived_labels, replacement = [(5, 2), (6, 3)], (6, 1)
    assert all(label in actual for label in derived_labels) and replacement not in actual
    assert source(*derived_labels[0]) ^ source(*derived_labels[1]) == source(*replacement)
    row, drive = first["rows"][6], DRIVE[6 % 4]
    creator = [drive] + [(row >> index) & 1 for index in range(3)]
    collision = (creator[0] ^ creator[1]) * (creator[2] | creator[3])
    correction = drive * (1 ^ creator[1])
    assert row == 596 and collision == correction == 1
    assert not actual_step(row, drive)[1] & 1
    return {"history": {"seed": 8, "duration": 8, "drive": "0111"},
            "three_source_packet": terms,
            "zero_certificate_original_occurrence_ids": sorted(new_leaves),
            "effective_replacement": {"coordinate": [5, 2], "leaves": sorted(new_leaves - {("source", 5, 2)}),
                                      "canceled_by_actual_occurrence": ["source", 5, 2]},
            "overlap_with_C19": {"shared_occurrence": ["source", 5, 2],
                                  "xor_certificate_leaves": sorted(new_leaves ^ prior_leaves),
                                  "union_residue": ["source", 5, 2]},
            "unoccupied_effective_replacement": {"actual_leaves": derived_labels, "coordinate": replacement,
                                                 "physical_row": row, "creator": creator,
                                                 "collision": collision, "boundary_correction": correction,
                                                 "physical_source_present": False},
            "shared_lifetime_drive": {"births": [[4, 1], [4, 3]],
                                      "deaths": [[5, 2], [5, 4]], "drive_time": 5,
                                      "combined_drive_parity": 0,
                                      "unmasked_residue": ["source", 4, 1], "visible_residue": 0},
            "independent_walk_transfer_cases": 3, "boundary_rewrite_cases": 32}


def actual_step(row: int, drive: int) -> tuple[int, int]:
    following = step_table(row, drive, 30)
    assert following == step_packed(row, drive, 30)
    endpoints = row & ~(row >> 1)
    next_endpoints = following & ~(following >> 1)
    residual = next_endpoints ^ (endpoints << 1)
    assert residual == interaction(row, drive)
    return following, residual


def complete_return(seed: int, duration: int) -> dict:
    row, rows, events = seed, [seed], []
    for time in range(duration):
        drive = DRIVE[time % 4]
        following, residual = actual_step(row, drive)
        endpoints = row & ~(row >> 1)
        next_endpoints = following & ~(following >> 1)
        for site in range(1, residual.bit_length() + 1):
            if not (residual >> (site - 1)) & 1:
                continue
            creator = [drive if cell == 0 else (row >> (cell - 1)) & 1
                       for cell in range(site - 1, site + 3)]
            before = (endpoints >> (site - 2)) & 1 if site > 1 else 0
            after = (next_endpoints >> (site - 1)) & 1
            events.append({"time": time, "site": site, "row": row,
                           "boundary": drive, "creator": creator,
                           "collision": (creator[0] ^ creator[1]) *
                                        (creator[2] | creator[3]),
                           "boundary_correction": int(site == 1) * drive *
                                                  (1 ^ creator[1]),
                           "advected_endpoint": before, "next_endpoint": after,
                           "endpoint_change": after - before})
        row = following
        rows.append(row)
    macro = rows[::4]
    assert macro[0] % 32 in (8, 16, 24)
    assert macro[-1] % 32 in (8, 16, 24)
    assert all(value % 32 not in (8, 16, 24) for value in macro[1:-1])
    initial = seed | (seed << 1)
    total = 0
    for site in range(1, initial.bit_length() + 1):
        if (initial >> (site - 1)) & 1:
            total ^= RPOW[site] >> 1
    for time in range(duration):
        if DRIVE[time % 4]:
            total ^= boundary(time)
    for event in events:
        total ^= source(event["time"], event["site"])
    assert all(((total >> time) & 1) == (value & 1)
               for time, value in enumerate(rows))
    return {"seed": seed, "duration": duration, "tau": duration // 4,
            "rows": rows, "macro_rows": macro, "events": events}


def check_series() -> dict:
    assert R == ((1 << 1) ^ (multiply(R, R) << 1)) & MASK
    for selector, rule in ((0, 90), (1, 30)):
        for inputs in range(8):
            a, b, c = (inputs >> 2) & 1, (inputs >> 1) & 1, inputs & 1
            value = a ^ c ^ (selector * b * (1 ^ c))
            assert value == ((rule >> inputs) & 1)
            assert value == (a ^ (b | c) if selector else a ^ c)
    walk = {1: 1}
    comparisons = 0
    for age in range(129):
        for site in range(1, 33):
            count = walk.get(site, 0)
            assert count == path_count(age, site)
            assert (count & 1) == ((RPOW[site] >> (age + 1)) & 1)
            comparisons += 1
        walk = {site: walk.get(site - 1, 0) + walk.get(site + 1, 0)
                for site in range(1, age + 3)}
    packets = 0
    for distance in (1, 2, 4, 8, 16):
        for site in range(max(1, distance - 1), 33):
            for time in range(8):
                original = source(time, site) ^ source(time + distance, site + distance)
                expected = (RPOW[site + 1 - distance] << (time + distance)) & MASK
                assert original == expected
                packets += 1
    ray = source(1, 1)
    for time in range(4, DEGREE + 1):
        # The earliest possible arrival is 2*time-1.
        if 2 * time - 1 <= DEGREE:
            ray ^= source(time, time - 2)
    assert ray == 1 << 3
    return {"integer_walk_reflection_and_series_cases": comparisons,
            "dyadic_packet_cases": packets, "selector_truth_table_cases": 16,
            "series_degree": DEGREE}


def check_actual_packets(first: dict, second: dict) -> dict:
    def ensure(receipt: dict, labels: list[tuple[int, int]]) -> None:
        actual = {(event["time"], event["site"]) for event in receipt["events"]}
        assert all(label in actual for label in labels)

    old_first = [(1, 3), (2, 4), (5, 7), (6, 8)]
    old_second = [(0, 4), (1, 5), (4, 8), (5, 9)]
    ensure(first, old_first)
    ensure(second, old_second)
    assert source(1, 3) ^ source(5, 7) == 1 << 5
    assert source(2, 4) ^ source(6, 8) == boundary(6)
    assert all((site - time) % 2 == 0 for time, site in old_first + old_second)
    old_sum = 0
    for label in old_second:
        old_sum ^= source(*label)
    assert old_sum == 1 << 5
    # These whole-series cancellations contain individually visible terms.
    visible_first = [(4, 1), (5, 2)]
    ensure(first, visible_first)
    assert source(4, 1) ^ source(5, 2) ^ boundary(5) == 0
    assert (source(5, 2) >> 8) & 1
    assert (boundary(5) >> 8) & 1
    visible_second = [[(6, 1), (7, 2)], [(7, 4), (11, 8)]]
    for labels, drive_time in zip(visible_second, (7, 11)):
        ensure(second, labels)
        assert source(*labels[0]) ^ source(*labels[1]) ^ boundary(drive_time) == 0
        assert DRIVE[drive_time % 4] == 1
    assert not set(visible_second[0]) & set(visible_second[1])
    assert (source(7, 4) >> 12) & 1
    ensure(first, [(5, 2), (7, 4)])
    assert source(5, 2) ^ source(7, 4) ^ boundary(7) == 0
    # XOR of overlapping relations retains, rather than deletes, their common source.
    assert source(4, 1) ^ source(7, 4) ^ boundary(5) ^ boundary(7) == 0
    assert source(4, 1) ^ source(5, 2) ^ source(7, 4) ^ boundary(5) ^ boundary(7) == source(5, 2)
    visible_times = [time for time in range(0, DEGREE + 1, 4)
                     if (source(5, 2) >> time) & 1]
    assert visible_times == [8, 12, 20, 36, 68, 132]
    ensure(second, [(2, 4), (9, 11)])
    assert second["rows"][6] == 4048
    _, residual = actual_step(second["rows"][6], DRIVE[6 % 4])
    assert not (residual >> 7) & 1
    same_line = [(event["time"], event["site"]) for event in second["events"]
                 if event["site"] - event["time"] == 2 and event["time"] > 2]
    assert same_line[0] == (9, 11)
    return {"original_packets": [old_first, old_second],
            "visible_packets_seed8": [visible_first],
            "disjoint_visible_packets_seed56": visible_second,
            "visible_overlap_seed8": [(4, 1), (5, 2), (7, 4)],
            "overlap_residue_visible_times_through_degree": visible_times,
            "missing_mate": [6, 8], "next_actual_same_line": [9, 11]}


def paths(site: int, age: int) -> tuple[tuple[int, ...], ...]:
    numerator = age + 1 - site
    if numerator < 0 or numerator % 2:
        return ()
    return tuple(forest_steps(forest)[:-1]
                 for forest in forests(site, numerator // 2))


def check_zero_ray_involution() -> int:
    cases = 0
    for sink in range(18):
        family = {("B", 1, steps) for steps in paths(2, sink - 2)}
        for time in range(4, sink):
            family.update(("E", time, steps) for steps in paths(time - 1, sink - time - 1))
        if sink == 3:
            family.add(("W", 2, ()))

        def partner(term: tuple) -> tuple:
            tag, time, steps = term
            if tag == "W":
                return ("B", 1, (-1,))
            if tag == "E":
                return ("B", 1, (1,) * (time - 2) + (-1,) + steps)
            if steps == (-1,):
                return ("W", 2, ())
            if steps[:2] in ((-1, 1), (1, -1)):
                return ("B", 1, (-steps[0], -steps[1]) + steps[2:])
            initial_right = steps.index(-1)
            assert initial_right >= 2
            return ("E", initial_right + 2, steps[initial_right + 1:])

        for term in family:
            matched = partner(term)
            assert matched in family and matched != term
            assert partner(matched) == term
            cases += 1
    return cases


def check_initial_edge_matching() -> dict:
    firings, identities = 0, 0
    for width in (3, 4, 7, 16, 64):
        low_mask = (1 << (width - 3)) - 1
        for phase in (0, 1):
            for lower in (0, low_mask):
                row = (1 << (width - 1)) | (phase << (width - 3)) | ((1 ^ phase) << (width - 2)) | lower
                assert ((row | (row << 1)) >> width) & 1
                for time in range(66):
                    following, residual = actual_step(row, time.bit_count() & 1)
                    assert (residual >> (width + time - 2)) & 1
                    firings += 1
                    row = following
                for sink in range(66):
                    assert path_count(sink, width + 1) == sum(
                        path_count(sink - 1 - time, width + time) for time in range(sink))
                    identities += 1
    return {"actual_edge_ray_firings": firings, "integer_ray_matching_cases": identities,
            "widths": [3, 4, 7, 16, 64], "drive": "binary-digit parity of time"}


def reduce_q_power(exponent: int) -> tuple[set[int], set[int]]:
    first, second = {0}, set()
    for _ in range(exponent):
        first, second = {power + 2 for power in second}, first ^ second
    return first, second


def check_pole_example() -> dict:
    first, second = reduce_q_power(4)
    # R^4/v = q^4/v^5; conversion q=vR produces these Laurent powers.
    assert {power - 5 for power in first} == {-1, -3}
    assert {power - 4 for power in second} == {-4}
    ray = 0
    for time in range(DEGREE + 1):
        if 2 * time + 3 <= DEGREE:
            ray ^= source(time, time + 2)
    assert ray == (RPOW[4] >> 1)
    assert all(coefficient({-1, -3}, {-4}, time) ==
               ((ray >> time) & 1 if time >= 0 else 0)
               for time in range(-4, DEGREE + 1))
    return {"actual_seed": 6, "A_exponents": [-3, -1], "B_exponents": [-4],
            "first_arrival": 3}


def ray_normal_form(offset: int, start: int, period: int,
                    bits: list[int]) -> tuple[set[int], set[int]]:
    assert period > 0 and period & (period - 1) == 0
    first, second = set(), set()

    def add_term(shift: int, exponent: int) -> None:
        nonlocal first, second
        a, b = reduce_q_power(exponent)
        first ^= {power + shift for power in a}
        second ^= {power + shift + 1 for power in b}

    for time in range(start):
        if time + offset >= 1 and bits[time]:
            add_term(-offset - 1, time + offset + 1)
    for delay in range(period):
        if bits[start + delay]:
            add_term(-offset - 1 - 2 * period, start + delay + offset + 1 + period)
    return first, second


def coefficient(first: set[int], second: set[int], time: int) -> int:
    result = int(time in first)
    for shift in second:
        exponent = time - shift
        result ^= int(exponent >= 1 and (exponent + 1) & exponent == 0)
    return result


def check_edge_strips() -> dict:
    cases, normal_forms, negative_forms = 0, 0, 0
    drives = [lambda t: 0, lambda t: DRIVE[t % 4],
              lambda t: (t.bit_count() & 1)]
    for seed in (1, 2, 3, 6, 8, 12, 21, 56, 141, 513):
        width = seed.bit_length()
        for drive in drives:
            row, rows, fields = seed, [seed], []
            horizon = max(DEGREE, 2 * (1 << 7) + 8)
            for time in range(horizon):
                following, residual = actual_step(row, drive(time))
                assert following.bit_length() == width + time + 1
                fields.append(residual)
                rows.append(following)
                row = following
            for depth in range(1, 7):
                entry = max(0, depth - width + 1)
                period = 1 << depth
                for time in range(entry, horizon - period):
                    position = width + time - depth
                    old = (rows[time] >> (position - 1)) & 1
                    nxt = (rows[time + 1] >> position) & 1
                    inner = (rows[time] >> position) & 1
                    outer = (rows[time] >> (position + 1)) & 1
                    assert nxt == old ^ (inner | outer)
                    later = (rows[time + period] >> (position + period - 1)) & 1
                    assert old == later
                    cases += 1
                source_period = 1 << (depth + 1)
                start = max(0, depth - width + 2)
                offset = width - depth
                bits = [((field >> (time + offset - 1)) & 1)
                        if time + offset >= 1 else 0
                        for time, field in enumerate(fields)]
                assert all(bits[time] == bits[time + source_period]
                           for time in range(start, horizon - source_period))
                a, b = ray_normal_form(offset, start, source_period, bits)
                direct = 0
                for time in range(DEGREE + 1):
                    site = time + offset
                    if site >= 1 and bits[time] and time + site + 1 <= DEGREE:
                        direct ^= source(time, site)
                for time in range(min(a | b | {0}), DEGREE + 1):
                    assert coefficient(a, b, time) == ((direct >> time) & 1 if time >= 0 else 0)
                negative_forms += int(any(power < 0 for power in a | b))
                normal_forms += 1
    return {"physical_diagonal_recurrence_and_period_cases": cases,
            "ray_normal_forms": normal_forms, "forms_with_negative_laurent_powers": negative_forms,
            "seeds": 10, "drives": 3, "maximum_edge_depth": 6}


def main() -> None:
    first, second = complete_return(8, 8), complete_return(56, 12)
    assert len(first["events"]) == 22 and len(second["events"]) == 42
    root = Path(__file__).parent
    note = root / "C2_SOURCE_PACKET_CONTINUATION.md"
    panel = Path("/Users/davidcondrey/rule30-panels/2026-10-07/transcript.md")
    result = {"scope": "finite verification of proofs in RIGHT_RESPONSE_TARGET.md sections 11--13; RP open",
              "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "series": check_series(), "packets": check_actual_packets(first, second),
              "visible_projection": check_visible_projection(),
              "observable_rewrites": check_observable_rewrites(first),
              "zero_ray_involution_terms": check_zero_ray_involution(),
              "initial_edge_matching": check_initial_edge_matching(),
              "causal_pole_example": check_pole_example(),
              "edge_strips": check_edge_strips(), "complete_returns": [first, second],
              "discovery_corrections": [{"refuted": "J_(4,1) has a coefficient at time 8",
                                         "corrected": "J_(4,1) is phase-two-only; J_(5,2) is visible at time 8"}],
              "implementation_corrections": ["Advance the local row in the edge-strip checker; its first draft omitted this assignment."],
              "inputs": {"supplied_note_sha256": hashlib.sha256(note.read_bytes()).hexdigest(),
                         "panel_transcript_path": str(panel),
                         "panel_transcript_sha256": (hashlib.sha256(panel.read_bytes()).hexdigest()
                                                    if panel.is_file() else None)}}
    destination = root / "c2_source_packet_checks.json"
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key != "complete_returns"}, indent=2))


if __name__ == "__main__":
    main()
