"""Verify physical endpoint mates, compatible packets and sparse-front algebra.

Written all-time proofs are in RIGHT_RESPONSE_TARGET.md, sections 14--17.
Rows are arbitrary-precision integers with a bi-infinite zero exterior on
the omitted right sites. No prize statement or RP theorem is asserted.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from check_targets import step_packed, step_table
from cross_domain_checks import DRIVE, cap, interaction, path_count
from check_c2_source_packets import DEGREE, MASK, RPOW, boundary, multiply, paths, source


VISIBLE = sum(1 << time for time in range(0, DEGREE + 1, 4))


def positions(row: int) -> list[int]:
    result = []
    while row:
        bit = row & -row
        result.append(bit.bit_length())
        row ^= bit
    return result


def endpoints(row: int) -> int:
    return row & ~(row >> 1)


def gap(row: int, site: int) -> int | None:
    assert (endpoints(row) >> (site - 1)) & 1
    tail = row >> site
    return (tail & -tail).bit_length() if tail else None


def potential(row: int) -> int:
    return sum(distance // 2 for site in positions(endpoints(row))
               if (distance := gap(row, site)) is not None)


def actual_step(row: int, drive: int) -> tuple[int, int]:
    following = step_table(row, drive, 30)
    assert following == step_packed(row, drive, 30)
    residual = endpoints(following) ^ (endpoints(row) << 1)
    assert residual == interaction(row, drive)
    return following, residual


@dataclass(frozen=True)
class Token:
    kind: str
    time: int
    site: int
    distance: int | None

    @property
    def lifetime(self) -> int | None:
        return self.distance // 2 if self.distance is not None else None


def annotate(seed: int, drive, horizon: int, scope: int = 0) -> dict:
    row = seed
    labels = {site: Token("initial", 0, site, gap(row, site))
              for site in positions(endpoints(row))}
    episodes, credits, rows = [], [], [seed]
    event_count, births, deaths = 0, 0, 0
    for time in range(horizon):
        following, residual = actual_step(row, drive(time))
        new_labels, represented, credit = {}, set(), 0
        old_inner = max(0, endpoints(row).bit_count() - 1)
        for site, token in labels.items():
            if (endpoints(following) >> site) & 1:
                new_labels[site + 1] = token
                actual_gap = gap(following, site + 1)
                remaining = token.lifetime
                if remaining is None:
                    assert actual_gap is None
                else:
                    assert actual_gap is not None
                    assert actual_gap // 2 == remaining - (time + 1 - token.time)
            else:
                assert token.lifetime is not None
                assert (time, site + 1) == (token.time + token.lifetime - 1,
                                          token.site + token.lifetime)
                assert (residual >> site) & 1
                represented.add(site + 1)
                episodes.append({"kind": token.kind,
                                 "birth": [token.time - 1, token.site],
                                 "birth_physical_time": token.time,
                                 "initial_gap": token.distance, "lifetime": token.lifetime,
                                 "death": [time, site + 1], "death_row": row})
                deaths += 1
        for site in positions(endpoints(following)):
            if site in new_labels:
                continue
            assert (residual >> (site - 1)) & 1
            assert site not in represented
            represented.add(site)
            token = Token("birth", time + 1, site, gap(following, site))
            if token.lifetime is None:
                assert row == 0
            else:
                credit += token.lifetime
                assert token.lifetime <= (following.bit_length() - site) // 2
            new_labels[site] = token
            births += 1
        assert represented == set(positions(residual))
        assert set(new_labels) == set(positions(endpoints(following)))
        assert potential(following) == potential(row) - old_inner + credit
        assert potential(following) <= max(0, (following.bit_length() - 1) // 2)
        event_count += len(represented)
        credits.append(credit)
        labels, row = new_labels, following
        rows.append(row)
    pending = [{"kind": token.kind, "birth": [token.time - 1, token.site],
                "initial_gap": token.distance, "lifetime": token.lifetime,
                "predicted_death": ([token.time + token.lifetime - 1,
                                      token.site + token.lifetime]
                                     if token.lifetime is not None else None)}
               for token in labels.values()]
    result = {"seed": seed, "horizon": horizon, "actual_events": event_count,
              "births": births, "deaths": deaths, "pending_tokens": len(pending),
              "total_regenerated_credit": sum(credits)}
    if scope:
        result.update({"scope_duration": scope, "rows": rows[:scope + 1],
                       "episodes_born_within_scope": [episode for episode in episodes
                                                       if 0 <= episode["birth"][0] < scope],
                       "initial_token_deaths_within_scope": [episode for episode in episodes
                                                               if episode["kind"] == "initial"
                                                               and episode["death"][0] < scope]})
    if seed == 0 and all(drive(t) == DRIVE[t % 4] for t in range(horizon)):
        for time in range(12, horizon, 4):
            assert rows[time] & 8191 in cap()
            assert endpoints(rows[time]).bit_count() - 1 >= 2
        lower = 2 * max(0, (horizon - 9) // 4)
        assert sum(credits[2:]) >= lower
        result["regenerated_credit_lower_bound_from_cap"] = lower
    return result


def check_gap_law() -> dict:
    truth_cases, lifetime_cases = 0, 0
    for rule in (30, 90):
        for second in (0, 1):
            for third in (0, 1):
                new_left = (rule >> (4 + second)) & 1
                new_right = (rule >> (2 * second + third)) & 1
                assert new_left * (1 ^ new_right) == int(second == third == 0)
                truth_cases += 1
    for site in (1, 2, 5, 17):
        for distance in range(2, 34):
            for exterior in (0, 5, 15):
                for left in (0, (1 << (site - 1)) - 1):
                    row = left | (1 << (site - 1)) | (1 << (site + distance - 1))
                    row |= exterior << (site + distance)
                    lifetime = distance // 2
                    for elapsed in range(lifetime):
                        assert gap(row, site + elapsed) == distance - 2 * elapsed
                        row, _ = actual_step(row, (elapsed.bit_count() & 1))
                    assert not (endpoints(row) >> (site + lifetime - 1)) & 1
                    lifetime_cases += 1
    return {"causally_complete_endpoint_truth_cases": truth_cases,
            "physical_gap_lifetime_cases": lifetime_cases,
            "tested_initial_gap_distances": [2, 33]}


def walk_count(age: int, site: int) -> int:
    return path_count(age, site) if age >= 0 else 0


def check_prefix_matching() -> dict:
    counts, explicit = 0, 0
    for site in range(1, 13):
        for lifetime in range(1, 13):
            for age in range(81):
                assert walk_count(age, site + 1) == (
                    walk_count(age - lifetime, site + lifetime + 1) +
                    sum(walk_count(age - delay - 1, site + delay)
                        for delay in range(lifetime)))
                counts += 1
    for site in range(1, 5):
        for lifetime in range(1, 6):
            for age in range(13):
                images = set()
                for steps in paths(site + 1, age):
                    if steps[:lifetime] == (1,) * lifetime:
                        target = ("death", 0, steps[lifetime:])
                    else:
                        delay = steps.index(-1)
                        assert delay < lifetime
                        target = ("emission", delay, steps[delay + 1:])
                    assert target not in images
                    images.add(target)
                    explicit += 1
                expected = {("death", 0, steps)
                            for steps in paths(site + lifetime + 1, age - lifetime)}
                for delay in range(lifetime):
                    expected.update(("emission", delay, steps)
                                    for steps in paths(site + delay, age - delay - 1))
                assert images == expected
    return {"integer_partial_first_down_identities": counts,
            "explicit_bijection_paths": explicit}


def polynomial_powers(limit: int) -> tuple[list[int], list[int]]:
    first, second = [1], [0]
    for _ in range(limit):
        first.append(second[-1] << 1)
        second.append(first[-2] ^ second[-1])
    return first, second


A, B = polynomial_powers(4096)


def drive_packet(time: int, site: int, lifetime: int) -> set[int]:
    if (time + site + 1) % 2:
        return set()
    if time < site - 1:
        raise ValueError("The source requires a separate initial-time remainder")
    degree = site + 1
    first, second = A[degree] ^ A[degree + lifetime], B[degree] ^ B[degree + lifetime]
    assert first & 3 == 0 and second & 1 == 0
    pulses, drive_coefficients = first >> 1, second >> 1
    shift = (time - site + 1) // 2
    result = {2 * (shift + index - 1) + 1 for index in positions(drive_coefficients)}
    for index in positions(pulses):
        observation = 2 * (shift + index - 1)
        if observation % 4 == 0:
            result.symmetric_difference_update({observation - 1})
    assert all(1 <= value <= time + lifetime and value % 2 == 1 for value in result)
    assert all(DRIVE[value % 4] == 1 for value in result)
    return result


def check_packet_normalization() -> dict:
    cases = 0
    for site in range(1, 10):
        for time in range(site - 1, 19):
            for lifetime in range(1, 17):
                packet = drive_packet(time, site, lifetime)
                result = source(time, site) ^ source(time + lifetime, site + lifetime)
                for drive_time in packet:
                    result ^= boundary(drive_time)
                assert result & VISIBLE == 0
                cases += 1
    assert drive_packet(0, 1, 3) == {1, 3}
    assert drive_packet(0, 1, 7) == {1, 3, 7}
    assert drive_packet(6, 1, 1) == {7}
    assert drive_packet(0, 1, 7) ^ drive_packet(6, 1, 1) == {1, 3}
    assert drive_packet(4, 1, 1) == drive_packet(4, 3, 1) == {5}
    assert drive_packet(4, 1, 1) ^ drive_packet(4, 3, 1) == set()
    return {"finite_visible_packet_identities": cases,
            "seed16383_packets": [{"birth": [0, 1], "death": [7, 8], "drive": [1, 3, 7]},
                                  {"birth": [6, 1], "death": [7, 2], "drive": [7]}],
            "combined_drive_by_parity": [1, 3],
            "seed8_visible_three_source_lifetime_packets": [
                {"birth": [4, 1], "death": [5, 2], "drive": [5]},
                {"birth": [4, 3], "death": [5, 4], "drive": [5]}],
            "seed8_combined_drive_by_parity": []}


def check_stern_support() -> dict:
    stern = [0, 1] + [0] * 4095
    z = sum(1 << (1 << height) for height in range(8) if (1 << height) <= DEGREE)
    z_power = 1
    for exponent in range(4097):
        if exponent >= 2:
            stern[exponent] = (stern[exponent // 2] if exponent % 2 == 0 else
                               stern[exponent // 2] + stern[exponent // 2 + 1])
        assert B[exponent].bit_count() == stern[exponent]
        assert stern[exponent] ** 4 <= 16 * (exponent + 1) ** 3
        if exponent:
            assert A[exponent].bit_count() == stern[exponent - 1]
            assert not A[exponent] & 1 and B[exponent] & 1
        if exponent >= 2:
            assert (A[exponent] >> 1) & 1
        if exponent <= 64:
            assert z_power == (A[exponent] ^ multiply(B[exponent], z)) & MASK
            z_power = multiply(z_power, z)
    fibonacci = [0, 1]
    for _ in range(13):
        fibonacci.append(sum(fibonacci[-2:]))
    maxima = []
    for height in range(13):
        actual = max(stern[:1 << height])
        assert actual <= fibonacci[height + 1]
        maxima.append(actual)
    return {"exact_stern_polynomial_support_cases": 4097,
            "independent_series_power_cases": 65, "dyadic_support_maxima": maxima}


def check_selector() -> int:
    cases = 0
    for selector, rule in ((0, 90), (1, 30)):
        for row in range(256):
            for drive in (0, 1):
                following = step_table(row, drive, rule)
                assert following == step_packed(row, drive, rule)
                q = endpoints(row)
                residual = endpoints(following) ^ (q << 1)
                z, z_next = row | (row << 1), following | (following << 1)
                expected = step_packed(z, drive, 90) ^ (residual << 1)
                expected ^= (1 ^ selector) * q
                assert z_next == expected
                cases += 1
    return cases


def check_front_tail_partition() -> dict:
    cases, nonzero_cases, crossings = 0, 0, 0
    for seed in (0, 5, 8, 56):
        width = seed.bit_length() if seed else -1
        rows, residuals, row = [seed], [], seed
        for time in range(DEGREE + 128):
            row, residual = actual_step(row, DRIVE[time % 4])
            rows.append(row)
            residuals.append(residual)
        for depth in range(1, 6):
            characteristic, period = width - depth, 1 << (depth + 1)
            start = max(2, depth - width + 2) + period
            rho = lambda time: (residuals[time] >> (time + characteristic - 1)) & 1
            for time in range(start, len(residuals) - period):
                assert rho(time) == rho(time + period)
            direct, paired = 0, 0
            for time in range(start, DEGREE + 1):
                site = time + characteristic
                if not rho(time):
                    continue
                if time + site + 1 <= DEGREE:
                    direct ^= source(time, site)
                if (endpoints(rows[time + 1]) >> (site - 1)) & 1:
                    distance = gap(rows[time + 1], site)
                    assert distance is not None and distance <= depth + 1
                    lifetime = distance // 2
                    if time + site + 1 <= DEGREE:
                        paired ^= source(time, site)
                    if time + site + 1 + 2 * lifetime <= DEGREE:
                        paired ^= source(time + lifetime, site + lifetime)
            crossing = 0
            endpoint_site = start + characteristic - 1
            if (endpoints(rows[start]) >> (endpoint_site - 1)) & 1:
                distance = gap(rows[start], endpoint_site)
                assert distance is not None
                lifetime = distance // 2
                death_time, death_site = start + lifetime - 1, endpoint_site + lifetime
                assert (residuals[death_time] >> (death_site - 1)) & 1
                if death_time + death_site + 1 <= DEGREE:
                    crossing = source(death_time, death_site)
                crossings += 1
            assert direct == paired ^ crossing
            normalized = set()
            offset = -characteristic - 1 - 2 * period
            for phase in range(period):
                if not rho(start + phase):
                    continue
                exponent = start + characteristic + 1 + phase + period
                for index in positions(A[exponent]):
                    position = offset + 2 * (index - 1)
                    if position <= DEGREE:
                        normalized.symmetric_difference_update({position})
                for index in positions(B[exponent]):
                    shift = offset + 2 * (index - 1) + 1
                    height = 1
                    while (position := shift + (1 << height) - 1) <= DEGREE:
                        normalized.symmetric_difference_update({position})
                        height += 1
            assert all(position >= 0 for position in normalized)
            assert sum(1 << position for position in normalized) == direct
            nonzero_cases += bool(direct)
            cases += 1
    return {"physical_periodic_tail_normalizations": cases,
            "nonzero_tail_cases": nonzero_cases, "crossing_token_cases": crossings,
            "scope": "arbitrary post-onset cutoffs, degree 192; validates C37 and the one-crossing partition, not asymptotic C38"}


def check_special_families() -> dict:
    row = 63
    source_rows, cap_entry = [], None
    for time in range(25):
        source_rows.append(row)
        if time == 24:
            assert row == 1070962852 and row & 8191 in cap()
            cap_entry = {"seed": 63, "time": time, "row": row, "prefix": row & 8191}
        else:
            row, _ = actual_step(row, DRIVE[time % 4])
    _, first_r = actual_step(source_rows[0], DRIVE[0])
    _, mate_r = actual_step(source_rows[3], DRIVE[3])
    assert first_r & 1 and (mate_r >> 3) & 1
    unmatched = source(0, 1) ^ source(3, 4) ^ boundary(3)
    assert [time for time in range(0, DEGREE + 1, 4) if (unmatched >> time) & 1] == [4, 8, 16, 32, 64, 128]
    assert (unmatched ^ boundary(1)) & VISIBLE == 0
    row, labels = 16383, {}
    actual_shared_drive_pairs = []
    for time in range(9):
        following, residual = actual_step(row, DRIVE[time % 4])
        for birth, site, lifetime, death_site in ((0, 1, 7, 8), (6, 1, 1, 2)):
            if time == birth:
                assert (residual >> (site - 1)) & 1
                assert not ((endpoints(row) << 1) >> (site - 1)) & 1
                assert gap(following, site) == 2 * lifetime
                labels[birth] = [time, site, row, following]
            if time == birth + lifetime:
                assert (residual >> (death_site - 1)) & 1
                assert (endpoints(row) >> (death_site - 2)) & 1
                assert not (endpoints(following) >> (death_site - 1)) & 1
                actual_shared_drive_pairs.append({"birth": [birth, site],
                                                  "death": [time, death_site],
                                                  "birth_row": labels[birth][2],
                                                  "death_row": row,
                                                  "gap": 2 * lifetime,
                                                  "drive_packet": sorted(drive_packet(birth, site, lifetime))})
        row = following
    row = 5
    foldbacks = []
    for time in range(65):
        following, residual = actual_step(row, DRIVE[time % 4])
        assert (residual >> time) & 1
        if time % 2 == 0 and time < 32:
            assert gap(following, time + 1) == 2
            packet = drive_packet(time, time + 1, 1)
            assert 1 in packet
            foldbacks.append({"birth": [time, time + 1], "claimed_drive_time": 1})
        row = following
    initial_term = RPOW[3] >> 1
    ray = 0
    for time in range(DEGREE + 1):
        if 2 * time + 2 <= DEGREE:
            ray ^= source(time, time + 1)
    assert ray == initial_term
    block_bits = (0, 0, 1, 0, 0, 0, 0)
    row, extended_rows = 0, [0]
    for bit in block_bits:
        for boundary_bit in (bit, 1, 1, 1):
            row, _ = actual_step(row, boundary_bit)
            extended_rows.append(row)
    assert extended_rows[::4] == [0, 6, 100, 1634, 25614, 420968, 6609549, 107321424]
    assert block_bits[6] == 0 and extended_rows[24] & 1
    row = 106
    for boundary_bit in (1, 1, 1, 1):
        row, _ = actual_step(row, boundary_bit)
    assert row & 8191 == 1706 and row & 8191 not in cap()
    return {"single_death_drive_repair": {"seed": 63, "birth": [0, 1], "death": [3, 4],
                                         "single_drive_visible_times": [4, 8, 16, 32, 64, 128],
                                         "correct_drive_packet": [1, 3]},
            "full_orbit_cap_entry": cap_entry,
            "actual_shared_drive_pairs_seed16383": actual_shared_drive_pairs,
            "extended_drive_zero_safety_counterexample": {"seed": 0,
                                                         "periodic_block_bits": block_bits,
                                                         "single_update_rows": extended_rows,
                                                         "first_visible_one_time": 24},
            "extended_drive_cap_failure": {"seed": 106, "block": "1111", "next_prefix": 1706},
            "repeated_old_drive_claims_seed5": foldbacks,
            "seed5_grouped_actual_ray_cancels_initial_site": 3}


def main() -> None:
    drives = [lambda t: DRIVE[t % 4], lambda t: (0, 0, 1, 1)[t % 4],
              lambda t: 0, lambda t: t.bit_count() & 1]
    histories = []
    for seed in (0, 1, 5, 6, 8, 12, 21, 56, 63, 255, 1023, 16383):
        for index, drive in enumerate(drives):
            scope = 8 if seed == 8 and index == 0 else 12 if seed == 56 and index == 0 else 0
            histories.append(annotate(seed, drive, 96, scope))
    result = {"scope": "finite checks of sections 14--17; compatible partial matching, no RP or prize solution",
              "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "source_packet_checker_sha256": hashlib.sha256(
                  Path(__file__).with_name("check_c2_source_packets.py").read_bytes()).hexdigest(),
              "gap_law": check_gap_law(), "path_matching": check_prefix_matching(),
              "packet_normalization": check_packet_normalization(),
              "sparse_front_algebra": check_stern_support(),
              "physical_front_partition": check_front_tail_partition(),
              "selector_dilation_cases": check_selector(),
              "special_families": check_special_families(), "physical_histories": histories}
    destination = Path(__file__).with_name("c2_endpoint_lifetime_checks.json")
    destination.write_text(json.dumps(result, indent=2) + "\n")
    summary = {key: value for key, value in result.items() if key != "physical_histories"}
    summary["physical_history_count"] = len(histories)
    summary["physical_transitions"] = len(histories) * 96
    summary["actual_source_events"] = sum(history["actual_events"] for history in histories)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
