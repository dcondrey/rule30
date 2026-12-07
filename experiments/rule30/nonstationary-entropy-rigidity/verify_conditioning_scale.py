"""Exact rational controls for RESULTS.md section 12; standard library only."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib
import json


HERE = Path(__file__).resolve().parent
F = Fraction


def gate(rule, left, center, right):
    return (rule >> (4 * left + 2 * center + right)) & 1


def step(row, rule):
    assert gate(rule, 0, 0, 0) == 0
    candidates = {i + offset for i in row for offset in (-1, 0, 1)}
    return frozenset(i for i in candidates
                     if gate(rule, int(i - 1 in row), int(i in row),
                             int(i + 1 in row)))


def image(law, rule):
    return [(step(row, rule), weight) for row, weight in law]


def sign(row, site):
    return 1 - 2 * int(site in row)


def word(row, first, length):
    return tuple(int(i in row) for i in range(first, first + length))


def conditional_means(observations):
    totals = defaultdict(lambda: [F(0), F(0)])
    for key, value, weight in observations:
        totals[key][0] += value * weight
        totals[key][1] += weight
    return {key: numerator / mass for key, (numerator, mass) in totals.items()}


def q(law, site, width):
    means = conditional_means(
        (word(row, site + 1, width), sign(row, site), weight)
        for row, weight in law)
    return sum((weight * means[word(row, site + 1, width)] ** 2
                for row, weight in law), F(0))


def projection_loss(law, rule, site, width):
    triples = [(old, step(old, rule), weight) for old, weight in law]
    old_means = conditional_means(
        (word(old, site, width + 2), sign(new, site), weight)
        for old, new, weight in triples)
    new_means = conditional_means(
        (word(new, site + 1, width), sign(new, site), weight)
        for old, new, weight in triples)
    return sum((weight * (old_means[word(old, site, width + 2)]
                          - new_means[word(new, site + 1, width)]) ** 2
                for old, new, weight in triples), F(0))


def total_variation(first, second):
    masses = defaultdict(F)
    for row, weight in first:
        masses[row] += weight
    for row, weight in second:
        masses[row] -= weight
    return sum(map(abs, masses.values()), F(0)) / 2


def trajectory(rule, horizon):
    rows = [frozenset({0})]
    for _ in range(horizon):
        rows.append(step(rows[-1], rule))
    return rows


def empirical(rows):
    return [(row, F(1, len(rows))) for row in rows]


def check_projection(law, rule, site, width):
    loss = projection_loss(law, rule, site, width)
    lhs = q(law, site - 1, width + 2) - q(image(law, rule), site, width)
    assert lhs == loss >= 0
    return loss


def check_telescope(law, rule, length):
    horizon = len(law)
    following = image(law, rule)
    assert total_variation(law, following) <= F(1, horizon)
    losses, errors = [], []
    for j in range(length):
        site, width = -j, 2 * j
        losses.append(check_projection(law, rule, site, width))
        error = q(following, site, width) - q(law, site, width)
        assert abs(error) <= F(4, horizon)
        errors.append(error)
    initial_bias_squared = q(law, 0, 0)
    final_energy = q(law, -length, 2 * length)
    assert final_energy - initial_bias_squared == sum(losses) + sum(errors)
    assert initial_bias_squared <= final_energy + F(4 * length, horizon)
    return {"T": horizon, "L": length,
            "center_bias_squared": str(initial_bias_squared),
            "left_conditional_energy": str(final_energy),
            "projection_loss_sum": str(sum(losses)),
            "exact_time_error_sum": str(sum(errors))}


def iid_cone(probability, width):
    sites = tuple(range(-1, width + 2))
    law = []
    for bits in product((0, 1), repeat=len(sites)):
        ones = sum(bits)
        weight = probability ** ones * (1 - probability) ** (len(sites) - ones)
        law.append((frozenset(i for i, bit in zip(sites, bits) if bit), weight))
    assert sum(weight for _, weight in law) == 1
    return law


def verify():
    for rule in (30, 90):
        for center, right in product((0, 1), repeat=2):
            assert gate(rule, 0, center, right) ^ gate(rule, 1, center, right) == 1

    rows = trajectory(30, 3)
    law3 = empirical(rows[:3])
    assert [int(0 in row) for row in rows[:3]] == [1, 1, 0]
    assert [word(row, 1, 2) for row in rows[1:]] == [(1, 0), (0, 1), (1, 1)]
    assert q(law3, 0, 0) == F(1, 9)
    assert check_projection(law3, 30, 0, 0) == F(8, 9)
    assert check_projection(law3, 30, 0, 2) == 0
    assert q(law3, -1, 4) == q(image(law3, 30), 0, 2) == 1
    assert check_projection(law3, 30, 0, 3) == 0
    telescope_cases = [check_telescope(law3, 30, length) for length in (1, 2)]

    # One fixed nonvacuous scale control. No period or correlation search.
    horizon, length, log_horizon = 64, 8, 6
    assert horizon == 2 ** log_horizon
    law64 = empirical(trajectory(30, horizon - 1))
    telescope_cases.append(check_telescope(law64, 30, length))
    target = q(law64, -length, 2 * length)
    chain = [q(law64, -length + j, length - j) for j in range(length + 1)]
    for j, term in enumerate(chain):
        wider = q(law64, -length + j, 2 * (length - j))
        assert term <= wider <= target + F(4 * j, horizon)
    assert sum(chain) >= length + 1 - log_horizon
    assert sum(chain) <= (length + 1) * target + F(2 * length * (length + 1), horizon)
    lower = 1 - F(log_horizon, length + 1) - F(2 * length, horizon)
    assert lower == F(1, 12) <= target

    iid_cases = []
    for probability in (F(1, 2), F(1, 3)):
        for width in (0, 1, 2):
            law = iid_cone(probability, width)
            loss = check_projection(law, 30, 0, width)
            if probability == F(1, 2):
                assert loss == q(law, -1, width + 2) == 0
            if probability == F(1, 3) and width == 0:
                assert loss == F(80, 729)
                # Incorrectly replacing the output law by the input law fails.
                assert q(law, -1, 2) - q(law, 0, 0) != loss
            iid_cases.append({"probability": str(probability), "M": width,
                              "projection_loss": str(loss)})

    rows90 = trajectory(90, 3)
    assert [int(0 in row) for row in rows90] == [1, 0, 0, 0]
    law90 = empirical(rows90[:3])
    for width in (0, 1, 2):
        check_projection(law90, 90, 0, width)
    telescope_cases.append(check_telescope(law90, 90, 2))

    # Two-point exact controls of the uniform squared-loss bound.
    point = [(frozenset(), F(1))]
    lipschitz_controls = []
    for epsilon in (F(1, 4), F(1, 8)):
        perturbed = [(frozenset(), 1 - epsilon), (frozenset({0}), epsilon)]
        tv = total_variation(point, perturbed)
        difference = abs(q(point, 0, 0) - q(perturbed, 0, 0))
        assert tv == epsilon
        assert difference == 4 * epsilon * (1 - epsilon)
        assert 2 * tv < difference <= 4 * tv
        lipschitz_controls.append({"TV": str(tv), "Q_difference": str(difference)})

    # A constant rule is not left permutive and violates (21).
    nonpermutive_law = [(frozenset(), F(1, 2)), (frozenset({-1}), F(1, 2))]
    wrong_lhs = q(nonpermutive_law, -1, 2) - q(image(nonpermutive_law, 0), 0, 0)
    assert wrong_lhs == -1
    assert projection_loss(nonpermutive_law, 0, 0, 0) == 0

    return {
        "status": "verified",
        "scope": "Exact rational finite controls for the written all-T, all-L proof in section 12; no upper cancellation estimate or P2 conclusion.",
        "actual_three_row_control": {"center_mean": "2/3", "center_bias_squared": "1/9",
                                     "D_M0": "8/9", "D_M2": "0", "D_M3": "0"},
        "exact_telescope_controls": telescope_cases,
        "nonvacuous_scale_control": {"T": horizon, "L": length,
                                     "lower_bound": str(lower), "actual_Q": str(target),
                                     "chain_energy_sum": str(sum(chain))},
        "iid_cone_controls": iid_cases,
        "rule90_projection_controls": 3,
        "lipschitz_controls_rejecting_constant_two": lipschitz_controls,
        "nonpermutive_rule_control": {"rule": 0, "incorrect_identity_lhs": "-1",
                                      "actual_projection_loss": "0"},
        "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                          for name in ("RESULTS.md", "verify_conditioning_scale.py")},
    }


if __name__ == "__main__":
    result = verify()
    (HERE / "conditioning-scale-verification.json").write_text(
        json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
