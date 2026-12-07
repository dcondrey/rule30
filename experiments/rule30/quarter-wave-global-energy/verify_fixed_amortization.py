"""Exact finite controls for RESULTS §8; the all-k proof is written there."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIN = (0, 1, 0, -1)
COS = (1, 0, -1, 0)


def scalar_step(ones):
    if not ones:
        return set()
    return {i for i in range(min(ones) - 1, max(ones) + 2)
            if (30 >> (4 * int(i - 1 in ones)
                       + 2 * int(i in ones) + int(i + 1 in ones))) & 1}


def evolve(ones, steps):
    ones = set(ones)
    for _ in range(steps):
        ones = scalar_step(ones)
    return ones


def quadratures(ones, positive=False):
    selected = [i for i in ones if not positive or i >= 1]
    return tuple(sum(weight[i % 4] for i in selected) for weight in (SIN, COS))


def inverse_prefix(bits):
    recovered = []
    for value in bits:
        previous = recovered[-1] if recovered else 0
        earlier = recovered[-2] if len(recovered) > 1 else 0
        recovered.append(value ^ (previous | earlier))
    return recovered


def program(physical_target, age, inverse_time=None):
    bits = [int(age - j in physical_target) for j in range(age)]
    for _ in range(age if inverse_time is None else inverse_time):
        bits = inverse_prefix(bits)
    return {-j for j, value in enumerate(bits) if value}


def packed_rows(seed, steps):
    assert seed and max(seed) == 0
    state = sum(1 << -i for i in seed)
    for age in range(steps + 1):
        yield {age - j for j in range(state.bit_length()) if (state >> j) & 1}
        state ^= (state << 1) | (state << 2)


def correction(ones):
    """r=3, B=1; nontrivial spatial-period-three correction."""
    if not ones:
        return 0
    return sum(((i % 3) - 1) * int((i in ones) ^ (i + 2 in ones))
               for i in range(min(ones) - 2, max(ones) + 1))


def fixed_amortization_controls():
    k = 8
    z = {0, 2}
    output = evolve(z, k)
    assert output == {-8, -7, -4, 0, 1, 2, 8, 10}
    assert quadratures(z) == (0, 0)
    assert quadratures(output) == (2, 2)
    # Proper positive controls: identity and Boolean spatial-copy shifts.
    identity = z.copy()
    assert quadratures(identity) == (0, 0)
    for displacement in range(4):
        assert quadratures({i + displacement for i in z}) == (0, 0)

    # Finite cones independently check phase covariance and noninteraction.
    pulse_controls = []
    for phase in range(4):
        a = {phase}
        left = evolve(a, k)
        assert quadratures({i + 4 for i in left}) == quadratures(left)
        for other_phase in range(4):
            b = {40 + other_phase}
            union_image = evolve(a | b, k)
            assert union_image == evolve(a, k) | evolve(b, k)
            assert quadratures(union_image) == tuple(
                x + y for x, y in zip(quadratures(evolve(a, k)),
                                      quadratures(evolve(b, k))))
            pulse_controls.append([phase, other_phase])

    L = 24
    pattern = {12, 14}
    image_pattern = evolve(pattern, k)
    assert min(image_pattern) > 1 and max(image_pattern) < L
    assert quadratures(pattern) == (0, 0)
    assert quadratures(image_pattern) == (2, 2)
    # Independent cyclic table, including wraparound, versus the isolated cone.
    ring = set(pattern)
    for _ in range(k):
        ring = {i for i in range(L)
                if (30 >> (4 * int((i - 1) % L in ring)
                           + 2 * int(i in ring)
                           + int((i + 1) % L in ring))) & 1}
    assert ring == image_pattern

    cases = []
    physical_packed_states = 0
    for copies in (1, 2, 3):
        age = copies * L
        target = {i for i in range(1, age + 1) if i % L in pattern} | {age}
        seed = program(target, age)
        assert 0 in seed and min(seed) >= 1 - age and max(seed) == 0
        assert len(seed) <= age and max(seed) - min(seed) + 1 <= age
        scalar = set(seed)
        snapshots = {}
        for t, packed in enumerate(packed_rows(seed, age + k)):
            assert scalar == packed
            physical_packed_states += 1
            if t in (age, age + k):
                snapshots[t] = scalar.copy()
            scalar = scalar_step(scalar)
        before, after = snapshots[age], snapshots[age + k]
        assert {i for i in before if i > 0} == target
        assert quadratures(before, positive=True) == (0, 1)
        for i in range(k + 1, age - k):
            assert (i in after) == (i % L in image_pattern)
        after_pair = quadratures(after, positive=True)
        assert abs(after_pair[0] - 2 * copies) <= 3 * k + 1
        assert min(before) >= 1 - 2 * age and max(before) <= age
        assert min(after) >= 1 - 2 * age - k and max(after) <= age + k
        q_before, q_after = correction(before), correction(after)
        correction_bound = 6 * age + 2 * k + 4
        assert abs(q_after - q_before) <= correction_bound
        bound = max(2 * copies - 3 * k - 1, 0) ** 2 - 1 - correction_bound
        for epsilon in (0, 1):
            actual = (after_pair[0] ** 2 + epsilon * after_pair[1] ** 2
                      - epsilon + q_after - q_before)
            assert actual >= bound
        cases.append({"copies": copies, "age": age,
                      "seed": sorted(seed), "mass": len(seed),
                      "initial_span": max(seed) - min(seed) + 1,
                      "before_quadratures": [0, 1],
                      "after_quadratures": list(after_pair),
                      "correction_values": [q_before, q_after],
                      "boundary_error": after_pair[0] - 2 * copies})

    wrong = program({12, 14, 24}, 24, inverse_time=23)
    wrong_output = {i for i in evolve(wrong, 24) if i > 0}
    assert wrong_output != {12, 14, 24}
    return {
        "status": "PASS",
        "scope": "Finite controls only. All k and unbounded N follow from the written width-growth and programming proof, not these three examples.",
        "neutral_pattern": sorted(z), "k": k,
        "neutral_pattern_image": sorted(output),
        "neutral_pattern_image_quadratures": [2, 2],
        "period": L, "programmed_origins": cases,
        "physical_packed_states": physical_packed_states,
        "separated_phase_pairs": len(pulse_controls),
        "independent_periodic_cone": True,
        "identity_and_four_shift_controls": True,
        "wrong_inverse_time_rejected": True,
    }


def main():
    result = fixed_amortization_controls()
    names = [HERE / "RESULTS.md", Path(__file__).resolve(),
             ROOT / "experiments/rule30/additive-width-growth/RESULTS.md",
             ROOT / "docs/rule30/RESULTS-other/RESULTS-quarter-wave-origin-obstruction.md"]
    result["source_sha256"] = {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in names}
    output = HERE / "fixed_amortization_verification.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in
                     ("status", "k", "period", "physical_packed_states",
                      "separated_phase_pairs", "wrong_inverse_time_rejected")}))


if __name__ == "__main__":
    main()
