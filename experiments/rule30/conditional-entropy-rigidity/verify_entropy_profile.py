"""Independent finite controls for the written entropy-profile theorem."""

import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import combinations, product
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def image(word, rule=30):
    return tuple((rule >> (4 * a + 2 * b + c)) & 1
                 for a, b, c in zip(word, word[1:], word[2:]))


def conditional_entropy(rows, value, given):
    joint = Counter()
    marginal = Counter()
    for row, weight in rows:
        key = given(row)
        joint[key, value(row)] += weight
        marginal[key] += weight
    total = sum(marginal.values())
    return sum(count * math.log2(marginal[key] / count)
               for (key, _), count in joint.items()) / total


def finite_fibers_and_entropy():
    reconstruction_cases = 0
    max_fibers = []
    for length in range(1, 13):
        fibers = defaultdict(list)
        for word in product((0, 1), repeat=length + 2):
            out = image(word)
            rebuilt = list(word[-2:])
            for bit in reversed(out):
                rebuilt.insert(0, bit ^ (rebuilt[0] | rebuilt[1]))
            require(tuple(rebuilt) == word, "backward reconstruction differs")
            fibers[out].append(word)
            reconstruction_cases += 1
        require(all(len(fiber) == 4 for fiber in fibers.values()),
                "finite characteristic fiber is not exactly four")
        max_fibers.append(4)
    identities = []
    for n in range(1, 6):
        m = n + 2
        for profile in range(3):
            rows = []
            for index, word in enumerate(product((0, 1), repeat=m + 2)):
                weight = (index * index + 3 * index + profile * 7) % 19 + 1
                if profile == 2 and index % 3 == 0:
                    continue
                rows.append(((word, image(word)), weight))
            before = conditional_entropy(rows, lambda r: r[0][1:n + 1],
                                         lambda r: r[0][n + 1:])
            after = conditional_entropy(rows, lambda r: r[1][:n],
                                        lambda r: r[1][n:])
            finer = conditional_entropy(rows, lambda r: r[1][:n],
                                        lambda r: r[0][n:])
            e0 = conditional_entropy(rows, lambda r: r[0][0],
                                     lambda r: r[0][1:])
            en = conditional_entropy(rows, lambda r: r[0][n],
                                     lambda r: r[0][n + 1:])
            defect = after - finer
            residual = after - before - defect - e0 + en
            require(abs(residual) < 1e-11, "block entropy identity differs")
            require(-1e-11 <= defect <= 2 + 1e-11,
                    "finite-fiber information bound differs")
            require(-1 - 1e-11 <= after - before <= 3 + 1e-11,
                    "one-step rate conservation bound differs")
            identities.append(dict(n=n, profile=profile, defect=defect,
                                   residual=residual))
    return dict(reconstruction_cases=reconstruction_cases,
                finite_output_lengths=list(range(1, 13)),
                maximum_fiber_sizes=max_fibers, entropy_identities=identities)


def reset_maps():
    def transform(y, state):
        b, c = divmod(state, 2)
        return 2 * (y ^ (b | c)) + b

    results = {}
    for word in ((0, 0, 1, 0), (1, 0, 1, 0), (0, 1, 0, 0)):
        values = []
        for state in range(4):
            for y in reversed(word):
                state = transform(y, state)
            values.append(state)
        results["".join(map(str, word))] = values
    require(results == {"0010": [3] * 4, "1010": [1] * 4,
                        "0100": [3, 2, 2, 2]}, "reset orientation differs")
    return results


def avoiding_language():
    counts = []
    transitions = ((0, 1), (None, 2), (0, 2))
    population = [0, 0, 1]
    for length in range(15):
        direct = sum((0, 1, 0) not in tuple(word[i:i + 3]
                                          for i in range(length - 2))
                     for word in product((0, 1), repeat=length))
        require(direct == sum(population), "avoidance automaton count differs")
        counts.append(direct)
        next_population = [0, 0, 0]
        for state, choices in enumerate(transitions):
            for target in choices:
                if target is not None:
                    next_population[target] += population[state]
        population = next_population
    lo, hi = 1.0, 2.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if mid * (mid - 1) ** 2 < 1:
            lo = mid
        else:
            hi = mid
    lam = (lo + hi) / 2
    vector = (1, lam - 1, lam * (lam - 1))
    for state, choices in enumerate(transitions):
        require(abs(sum(vector[j] for j in choices if j is not None)
                    - lam * vector[state]) < 1e-12,
                "positive eigenvector identity differs")
    return dict(lengths=list(range(15)), counts=counts, lambda_value=lam,
                entropy_threshold=math.log2(lam), positive_eigenvector=vector)


def ambiguity_language():
    pairs = tuple(combinations(range(4), 2))
    edges = set()
    for target in pairs:
        for bit in (0, 1):
            source = []
            for state in target:
                b, c = divmod(state, 2)
                candidates = [a for a in (0, 1)
                              if ((30 >> (4 * a + 2 * b + c)) & 1) == bit]
                require(len(candidates) == 1, "numbered rule not left permutive")
                source.append(2 * candidates[0] + b)
            if source[0] != source[1]:
                edges.add((tuple(sorted(source)), bit, target))
    core = set(pairs)
    while True:
        remaining = {state for state in core
                     if any(a == state and b in core for a, _, b in edges)
                     and any(b == state and a in core for a, _, b in edges)}
        if core == remaining:
            break
        core = remaining
    states = ((0, 1), (0, 2), (0, 3), (1, 2))
    require(core == set(states), "recurrent ambiguity states differ")
    core_edges = sorted(edge for edge in edges if edge[0] in core and edge[2] in core)
    matrix = [[sum(a == left and b == right for a, _, b in core_edges)
               for right in states] for left in states]
    require(matrix == [[0, 0, 0, 1], [2, 0, 0, 0],
                       [0, 1, 1, 0], [0, 1, 1, 0]], "core matrix differs")
    paths = [(state, (), state) for state in states]
    growth = []
    for length in range(1, 13):
        paths = [(start, word + (bit,), target)
                 for start, word, current in paths
                 for source, bit, target in core_edges if source == current]
        words = Counter(word for _, word, _ in paths)
        terminal_words = Counter((word, end) for _, word, end in paths)
        require(max(terminal_words.values()) == 1,
                "word and terminal pair fail to determine path")
        require(max(words.values()) <= 4, "label multiplicity bound differs")
        growth.append(dict(length=length, paths=len(paths), words=len(words),
                           maximum_label_multiplicity=max(words.values())))
    lo, hi = 1.0, 2.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if mid ** 3 - mid ** 2 - 2 < 0:
            lo = mid
        else:
            hi = mid
    lam = (lo + hi) / 2
    vector = (1, 2 / lam, 2 / (lam * (lam - 1)), lam)
    for row, value in zip(matrix, vector):
        require(abs(sum(a * b for a, b in zip(row, vector)) - lam * value) < 1e-12,
                "ambiguity positive eigenvector identity differs")
    return dict(states=states, edges=core_edges, matrix=matrix, finite_growth=growth,
                lambda_value=lam, entropy_threshold=math.log2(lam),
                positive_eigenvector=vector)


def nonattainment_controls(graph):
    def add(*polys):
        result = [0] * max(map(len, polys))
        for poly in polys:
            for index, coefficient in enumerate(poly):
                result[index] += coefficient
        return result

    def reduce_cubic(poly):
        result = list(poly)
        for degree in range(len(result) - 1, 2, -1):
            coefficient = result[degree]
            result[degree] = 0
            result[degree - 1] += coefficient
            result[degree - 3] += 2 * coefficient
        return result[:3] + [0] * max(0, 3 - len(result))

    matrix = graph["matrix"]
    left = ((2,), (0, 1), (0, 1), (0, -1, 1))
    residuals = []
    for column in range(4):
        actual = add(*([coefficient * matrix[row][column]
                        for coefficient in left[row]] for row in range(4)))
        residual = reduce_cubic(add(actual, [0] + [-x for x in left[column]]))
        require(residual == [0, 0, 0], "left eigenvector polynomial identity differs")
        residuals.append(residual)
    states = graph["states"]
    edges = graph["edges"]

    def initial_states(word):
        result = []
        for initial in states:
            current = {initial}
            for bit in word:
                current = {target for source, label, target in edges
                           if source in current and label == bit}
            if current:
                result.append(initial)
        return result

    require(initial_states((0,)) == [states[1], states[2]],
            "zero cylinder supports incorrect hidden states")
    require(initial_states((1, 1, 0)) == [states[0]],
            "110 cylinder does not force state A")
    lam = graph["lambda_value"]
    left_values = [sum(a * lam ** i for i, a in enumerate(poly)) for poly in left]
    reverse = []
    for index, target in enumerate(states):
        probability = sum(left_values[states.index(source)] / (lam * left_values[index])
                          for source, label, end in edges if end == target and label == 1)
        reverse.append(probability)
    q = 1 - 1 / lam
    require(all(abs(a - b) < 1e-12 for a, b in zip(reverse, (0.5, q, q, 1))),
            "reverse kernel probabilities differ")
    gate_images = [image((0, 0, 1, 1, bit)) for bit in (0, 1)]
    require(gate_images == [(1, 1, 0)] * 2, "uniform front induction gate differs")
    c, b, a, d = states[2], states[1], states[0], states[3]
    require((c, 0, c) in edges, "zero padding loop missing")
    require(all(edge in edges for edge in ((c, 0, b), (b, 1, a),
                                           (a, 1, d), (d, 1, c))),
            "0111 return path missing")
    return dict(left_eigenvector_scaled_polynomials=left,
                exact_polynomial_residuals=residuals,
                reverse_kernel_by_state=reverse, zero_cylinder_kernel=q,
                cylinder_110_kernel=0.5, front_gate_images=gate_images,
                all_length_support="C has a zero loop and the return C-0-B-1-A-1-D-1-C.",
                scope="Local gates and exact algebra support the written all-return proof; no return-time cutoff is used.")


def controls():
    mirror_checks = 0
    for width in range(1, 9):
        outputs = Counter()
        for bits in product((0, 1), repeat=width + 1):
            row = tuple(bits[abs(i) - 1] if i else 0
                        for i in range(-width - 1, width + 2))
            out = image(row, 90)
            require(out[width] == 0, "Rule90 center is not fixed zero")
            require(out == tuple(reversed(out)), "Rule90 mirror broken")
            outputs[out[width + 1:]] += 1
            mirror_checks += 1
        require(len(outputs) == 2 ** width and set(outputs.values()) == {2},
                "Rule90 right half is not iid fair on tested cylinders")
    interface_outputs = [image((0, 0, bit))[0] for bit in (0, 1)]
    require(interface_outputs == [0, 1], "noninvariance control differs")
    return_controls = 0
    for bits in product((0, 1), repeat=3):
        word = tuple(value for bit in bits for value in (1, 1, bit))
        first = image(word)
        second = image(first)
        d0, d1 = 1 - bits[0], 1 - bits[1]
        require(first[2:5] == (d0, 0, 0), "Cantor first image differs")
        require(second[1:4] == (d0, d0, d1), "Cantor two-step return differs")
        return_controls += 1
    return dict(rule90_mirror_input_blocks=mirror_checks,
                rule90_mirror_widths=list(range(1, 9)),
                noninvariant_rule30_zero_left_fair_right_center=interface_outputs,
                cantor_two_step_return_seams=return_controls,
                scope="Finite controls; the all-width laws and theorem are proved in the report.")


def verify():
    graph = ambiguity_language()
    result = dict(status="PASS", finite_fibers=finite_fibers_and_entropy(),
                  reset_maps=reset_maps(), avoiding_language=avoiding_language(),
                  ambiguity_language=graph,
                  nonattainment_controls=nonattainment_controls(graph),
                  controls=controls(),
                  proof_status="Written infinite theorem; this receipt checks finite controls only.")
    paths = [HERE / "RESULTS-ENTROPY-PROFILE.md", Path(__file__),
             HERE / "RESULTS.md",
             HERE.parent / "nonstationary-entropy-rigidity/RESULTS.md",
             HERE.parent / "no-reset-classification/RESULTS.md",
             ROOT / "docs/rule30/RESULTS-r1/RESULTS-r1-inverse-ambiguity.md"]
    result["sha256"] = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                        for path in paths}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    receipt = verify()
    if args.write:
        (HERE / "entropy_profile_verification.json").write_text(
            json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))
