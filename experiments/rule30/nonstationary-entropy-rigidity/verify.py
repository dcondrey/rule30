#!/usr/bin/env python3
"""Finite gate audits for the written, uniform entropy-gradient proof."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def words(n):
    return list(product((0, 1), repeat=n))


def rule(number, a, b, c):
    return (number >> (4 * a + 2 * b + c)) & 1


def characteristic(number, z):
    return tuple(rule(number, *z[j:j + 3]) for j in range(len(z) - 2))


def sign(number, z):
    # Derive the right-context XOR bit from the numbered rule, rather than
    # importing OR or the asserted sign formula.
    return 1 - 2 * rule(number, 0, z[0], z[1])


def norm(family):
    return max(abs(value) for table in family for value in table.values())


def defect(family, m):
    return max(abs(family[i][characteristic(30, z)[:m]]
                   - sign(30, z) * family[(i - 1) % len(family)][z[:m]])
               for i in range(len(family)) for z in words(max(m + 2, 2)))


def peel(family, m):
    new_m = max(0, m - 2)
    anchor = (0, 1) if m >= 2 else (0,)
    return [{v: table[v + anchor] for v in words(new_m)}
            for table in family], new_m


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def entropy_product(counts):
    """Return exp2(total count times conditional entropy), exactly."""
    result = Q(1)
    for zeros, ones in counts:
        total = zeros + ones
        result *= Q(total ** total, zeros ** zeros * ones ** ones)
    return result


def empirical_profile_controls():
    # Finite controls of the all-time occupied-edge proof. No floating-point
    # entropy approximation: products of integer powers encode the logarithms.
    profiles = sites = 0
    for number in (30, 90):
        assert rule(number, 0, 0, 0) == 0
        assert rule(number, 1, 0, 0) == 1
        rows = [{0}]
        for t in range(1, 9):
            old = rows[-1]
            rows.append({i for i in range(-t, t + 1)
                         if rule(number, i - 1 in old, i in old, i + 1 in old)})
        for duration in range(1, 9):
            whole_entropy_product = Q(1)
            maximum = Q(1)
            for i in range(-duration, duration + 1):
                fibers = {}
                for row in rows[:duration]:
                    tail = tuple(j for j in sorted(row) if j > i)
                    fibers.setdefault(tail, [0, 0])[i in row] += 1
                if i < 0:
                    assert len(fibers) == duration
                    assert all(sum(v) == 1 for v in fibers.values())
                    expected = Q(1)
                elif i < duration:
                    assert fibers[()] == [i, 1]
                    assert all(sum(v) == 1 for tail, v in fibers.items() if tail)
                    assert len(fibers) == duration - i
                    k = i + 1
                    expected = Q(k ** k, (k - 1) ** (k - 1))
                else:
                    assert fibers == {(): [duration, 0]}
                    expected = Q(1)
                actual = entropy_product(fibers.values())
                assert actual == expected
                whole_entropy_product *= actual
                maximum = max(maximum, actual)
                sites += 1
            assert whole_entropy_product == duration ** duration
            assert maximum == Q(duration ** duration,
                                (duration - 1) ** (duration - 1))
            profiles += 1
    return {'profiles': profiles, 'site_fiber_checks': sites,
            'numbered_rules': [30, 90], 'arithmetic': 'exact rational entropy products'}


def binary_mealy(state, bits, inverse=False):
    """Independent binary recursion A=(A,C), B=swap(A,C), C=swap(B,C)."""
    out = []
    for bit in bits:
        source = bit ^ (state != 0) if inverse else bit
        target = source ^ (state != 0)
        out.append(int(source if inverse else target))
        state = 2 if source else (1 if state == 2 else 0)
    return tuple(out)


def integer_generator(x, generator):
    a = x ^ ((x << 1) | (x << 2))
    if generator == 0:
        return a
    if generator == 1:
        return a ^ 1
    return a ^ 1 ^ (2 * (1 - (x & 1)))


def chronological_value(word):
    x = 0
    for generator in word:
        x = integer_generator(x, int(generator))
    return x


def cocycle_products(z, count):
    values = [1]
    current = z
    for _ in range(count):
        assert len(current) >= 2
        values.append(values[-1] * sign(30, current))
        current = characteristic(30, current)
    return values


def averaging_cocycle(n, z):
    return Q(sum(cocycle_products(z, n - 1)), n)


def signed_graph_controls():
    # Compare scalar numbered-rule gates with independent Mealy recursions.
    # No graph-distance census is made.
    edge_checks = 0
    vertex_checks = 0
    for m in range(1, 6):
        for w in words(m):
            for parity in (0, 1):
                mealy_input = tuple(reversed(w)) + (parity,)
                all_generators = {binary_mealy(s, mealy_input) for s in range(3)}
                scalar_outputs = set()
                for d, e in words(2):
                    z = w + (d, e)
                    scalar = tuple(reversed(characteristic(30, z))) + (
                        parity ^ rule(30, 0, z[0], z[1]),)
                    state = 2 if d else e
                    assert scalar == binary_mealy(state, mealy_input)
                    scalar_outputs.add(scalar)
                    edge_checks += 1
                assert scalar_outputs == all_generators
                vertex_checks += 1

    formula_checks = 0
    for width in range(1, 7):
        mask = (1 << width) - 1
        for x in range(1 << width):
            bits = tuple((x >> j) & 1 for j in range(width))
            for s in range(3):
                output = binary_mealy(s, bits)
                integer = sum(b << j for j, b in enumerate(output))
                assert integer == integer_generator(x, s) & mask
                assert binary_mealy(s, output, inverse=True) == bits
                formula_checks += 1

    collision = [chronological_value(w) for w in ('11001', '11100')]
    assert collision == [443, 443]
    parent_words = ('2100', '2110', '2111')
    parents = [chronological_value(w) for w in parent_words]
    assert parents == [204, 203, 202]
    assert [integer_generator(x, s) for x, s in zip(parents, (1, 0, 2))] == [885] * 3

    # The written radius-two localization proof bounds this conjugate's
    # support by five bits. Hence this finite check proves the displayed
    # whole-stream counterexample, rather than just a congruence.
    bits = tuple((2 >> j) & 1 for j in range(5))
    bits = binary_mealy(0, binary_mealy(0, bits, inverse=True), inverse=True)
    bits = (bits[0] ^ 1,) + bits[1:]
    bits = binary_mealy(0, binary_mealy(0, bits))
    conjugate_value = sum(b << j for j, b in enumerate(bits))
    assert conjugate_value == 3

    # Omitting the reversal changes an actual edge, rather than merely its
    # notation. A parity flip edge also need not have integer degree zero.
    z = (1, 0, 0, 0)
    true_output = tuple(reversed(characteristic(30, z))) + (1,)
    assert binary_mealy(0, z[:2] + (0,)) != true_output
    assert binary_mealy(1, (0,)) == (1,)  # a positive, degree-one edge

    rational_checks = 0
    maximum_defects = {}
    for n in range(1, 6):
        observed = Q(0)
        for z in words(2 * n):
            fn = averaging_cocycle(n, z)
            shifted = averaging_cocycle(n, characteristic(30, z))
            chi = sign(30, z)
            p_n = cocycle_products(z, n)[-1]
            actual = shifted - chi * fn
            assert actual == Q(chi * (p_n - 1), n)
            assert abs(actual) <= Q(2, n)
            assert abs(fn) <= 1
            assert fn == averaging_cocycle(n, z[:2 * n - 2] + (0, 0))
            observed = max(observed, abs(actual))
            rational_checks += 1
        assert averaging_cocycle(n, (0,) * (2 * n)) == 1
        assert observed == Q(2, n)
        maximum_defects[str(n)] = str(observed)
    # Reversing the sign of the telescoping endpoint is detected at n=1.
    z = (1, 0)
    actual = averaging_cocycle(1, ()) - sign(30, z) * averaging_cocycle(1, z)
    wrong_endpoint = -sign(30, z) * (cocycle_products(z, 1)[-1] - 1)
    assert actual == 2 and wrong_endpoint == -2 and actual != wrong_endpoint

    return {
        'scalar_vs_mealy_edge_checks': edge_checks,
        'complete_vertex_generator_checks': vertex_checks,
        'integer_formula_and_inverse_checks': formula_checks,
        'positive_binary_collision': {'words': ['11001', '11100'], 'value': 443},
        'three_distinct_actual_parents': {
            'words': list(parent_words), 'values': parents,
            'next_generators': [1, 0, 2], 'common_output': 885},
        'conjugated_root_flip': {'input': 2, 'output': conjugate_value,
                                 'proved_support_bound_bits': 5},
        'rational_telescoping_cases': rational_checks,
        'maximum_defects_in_finite_controls': maximum_defects,
        'negative_controls': ['unreversed_graph_encoding_rejected',
                              'parity_flip_does_not_imply_degree_zero',
                              'reversed_telescoping_sign_rejected'],
        'scope': 'All-width statements and the degree-zero polynomial criterion have written proofs. Orbital growth is an unproved premise; no graph diameter or orbit-growth census is used.'}


def literal_lift_controls():
    alphabet = 'ABCabc'

    def act(g, bits):
        return binary_mealy('ABC'.index(g.upper()), bits, inverse=g.islower())

    def free_reduce(w):
        stack = []
        for g in w:
            if stack and stack[-1] == g.swapcase():
                stack.pop()
            else:
                stack.append(g)
        return ''.join(stack)

    def degree(w):
        return sum(1 if g.isupper() else -1 for g in w)

    # All six signed generators are distinct on four-bit inputs. Derive
    # each one-bit section by its complete action on those inputs, without
    # importing the displayed section/forced-bit table.
    signatures = {g: tuple(act(g, tail) for tail in words(4)) for g in alphabet}
    assert len(set(signatures.values())) == 6
    transition = {}
    edge_checks = 0
    for g in alphabet:
        for bit in (0, 1):
            outputs = [act(g, (bit,) + tail) for tail in words(4)]
            root = outputs[0][0]
            assert all(out[0] == root for out in outputs)
            section = next(h for h in alphabet
                           if signatures[h] == tuple(out[1:] for out in outputs))
            assert degree(g) == degree(section)
            transition[g, bit] = root, section
            edge_checks += len(outputs)

    options = {h: {(bit, root) for (g, bit), (root, sec) in transition.items()
                   if sec == h} for h in alphabet}
    expected = {'A': {(0, 0), (0, 1)}, 'B': {(0, 1)},
                'C': {(1, 0), (1, 1)}, 'a': {(0, 0), (1, 0)},
                'b': {(1, 0)}, 'c': {(0, 1), (1, 1)}}
    assert options == expected
    starts = {h: {b for b, _ in options[h]} for h in alphabet}
    ends = {h: {b for _, b in options[h]} for h in alphabet}
    bad_pairs = {g + h for g in alphabet for h in alphabet
                 if not ends[g] & starts[h]}
    assert bad_pairs == {'aC', 'ab', 'bC', 'bb', 'BA', 'BB', 'cA', 'cB'}

    def bad(w):
        return sum(g + h in bad_pairs for g, h in zip(w, w[1:]))

    def section(w, root):
        result = ''
        for g in w:
            root, h = transition[g, root]
            result += h
        return root, free_reduce(result)

    flip_checks = 0
    for tau in ('aB', 'bA'):
        for root in (0, 1):
            assert section(tau, root) == (root ^ 1, '')
            assert section(tau + tau, root) == (root, '')
            flip_checks += 1

    def shortest_lift(w, requested):
        # Exact additive shortest path for the literal one-flip mechanism.
        dp = {requested: ''}
        for h in w:
            new = {}
            for root, out in dp.items():
                for prefix in ('', 'aB', 'bA'):
                    entered = root ^ bool(prefix)
                    for g in alphabet:
                        nxt, sec = transition[g, entered]
                        if sec != h:
                            continue
                        candidate = out + prefix + g
                        if nxt not in new or (len(candidate), candidate) < (
                                len(new[nxt]), new[nxt]):
                            new[nxt] = candidate
            dp = new
        return min((out + ('' if root == requested else 'aB')
                    for root, out in dp.items()), key=lambda w: (len(w), w))

    short_cost_checks = 0
    for length in (1, 2):
        for letters in product(alphabet, repeat=length):
            w = ''.join(letters)
            for root in (0, 1):
                lifted = shortest_lift(w, root)
                expected_length = len(w) + 2 * (bad(w)
                    + (root not in starts[w[0]]) + (root not in ends[w[-1]]))
                assert len(lifted) == expected_length
                assert section(lifted, root) == (root, free_reduce(w))
                assert degree(lifted) == degree(w)
                short_cost_checks += 1

    witnesses = []
    for n in range(1, 5):
        for w, root, lifted in (
                ('aB' * n, 0, 'aC' + 'bC' * (n - 1) + 'aB'),
                ('aB' * n, 1, 'bC' * n),
                ('aBC' * n + 'a' * n, 0, 'aCC' * n + 'a' * n)):
            assert bad(w) == 0 and degree(w) == 0
            assert bad(lifted) == n
            assert section(lifted, root) == (root, free_reduce(w))
            assert degree(lifted) == 0
            assert len(lifted) == len(shortest_lift(w, root))
            if w.endswith('a'):
                assert free_reduce(w) == w
                assert section(w, 0)[0] == 0 and section(w, 1)[0] == 1
            # Independent whole-word Mealy scan of the complete root+tail.
            for tail in words(4):
                left, right = (root,) + tail, tail
                for g in lifted:
                    left = act(g, left)
                for g in w:
                    right = act(g, right)
                assert left == (root,) + right
            witnesses.append({'n': n, 'root': root, 'input': w,
                              'lift': lifted, 'output_bad_pairs': n})

    # Allow up to four root flips at arbitrary junctions, including multiple
    # flips at one junction. This tests the more permissive all-q bound,
    # rather than silently restricting it to the one-flip implementation.
    permissive_cases = 0
    tau_words = {q: [''.join(t) for t in product(('aB', 'bA'), repeat=q)]
                 for q in range(5)}
    for n in range(1, 5):
        for w in ('aB' * n, 'aBC' * n + 'a' * n):
            for requested in (0, 1):
                dp = {(requested, '', 0): (0, '')}
                for h in w:
                    new = {}
                    for (root, last, used), (cost, out) in dp.items():
                        for q in range(5 - used):
                            for prefix in tau_words[q]:
                                entered = root ^ (q % 2)
                                for g in alphabet:
                                    nxt, sec = transition[g, entered]
                                    if sec != h:
                                        continue
                                    segment = prefix + g
                                    value = cost + bad(last + segment), out + segment
                                    key = nxt, g, used + q
                                    if key not in new or value < new[key]:
                                        new[key] = value
                    dp = new
                for (root, last, used), (cost, out) in dp.items():
                    for q in range(5 - used):
                        if root ^ (q % 2) != requested:
                            continue
                        for tail in tau_words[q]:
                            lifted = out + tail
                            actual = cost + bad(last + tail)
                            assert actual == bad(lifted)
                            assert actual >= n - used - q
                            assert len(lifted) == len(w) + 2 * (used + q)
                            assert section(lifted, requested) == (requested, free_reduce(w))
                            permissive_cases += 1

    cancellation_cases = 0
    for left in ('',) + tuple(alphabet):
        for g in alphabet:
            for right in ('',) + tuple(alphabet):
                before, after = left + g + g.swapcase() + right, left + right
                assert bad(after) <= bad(before) + 1
                assert len(after) + 2 * bad(after) <= len(before) + 2 * bad(before)
                cancellation_cases += 1
    assert bad('aaAC') == 0 and free_reduce('aaAC') == 'aC' and bad('aC') == 1

    return {
        'independent_root_section_cones': edge_checks,
        'signed_section_edges': len(transition),
        'bad_pairs': sorted(bad_pairs),
        'root_flip_and_square_controls': flip_checks,
        'short_minimum_cost_cases': short_cost_checks,
        'explicit_counterfamily_lifts': witnesses,
        'permissive_inserted_flip_cases': permissive_cases,
        'local_free_cancellation_cases': cancellation_cases,
        'negative_controls': ['raw_bad_count_can_increase_under_free_reduction',
                              'tau_power_family_is_group_redundant'],
        'scope': 'Finite controls of the written all-length literal-lift obstruction. No obstruction to group-aware normalization, actual marked ancestry, or polynomial endpoint paths is asserted.'}


def main():
    # Independent numbered truth table for all local left-permutive gates.
    left_gates = 0
    for number in (30, 90):
        for b, c in words(2):
            assert rule(number, 0, b, c) ^ rule(number, 1, b, c) == 1
            left_gates += 1
    images = {}
    for b in (0, 1):
        images[str(b)] = sorted({characteristic(30, (b, 0, d, e))
                                for d, e in words(2)})
    assert set(images['0']) == {(0, 0), (0, 1), (1, 1)}
    assert set(images['1']) == {(1, 0), (1, 1), (0, 1)}

    # Find witnesses by exhaustive numbered-rule fibers, independently of
    # the proof's prescribed b=0/1 and backwards-solve construction.
    fiber_counts = {}
    for number in (30, 90):
        count = 0
        for m in range(2, 7):
            fibers = {}
            for z in words(m + 2):
                fibers.setdefault(z[:m], {})[characteristic(number, z)] = z
            for v in words(m - 2):
                for eta in words(2):
                    target, canonical = v + eta, v + (0, 1)
                    candidates = [outputs for outputs in fibers.values()
                                  if target in outputs and canonical in outputs]
                    assert candidates, (number, m, v, eta)
                    outputs = candidates[0]
                    first, second = outputs[target], outputs[canonical]
                    assert first[:m] == second[:m]
                    assert sign(number, first) == sign(number, second)
                    count += 1
        fiber_counts[str(number)] = count

    one_bit = 0
    for number in (30, 90):
        for b in (0, 1):
            first, second = (b, 0, 0), (b, 0, 1)
            assert characteristic(number, first)[0] ^ characteristic(number, second)[0] == 1
            assert sign(number, first) == sign(number, second)
            one_bit += 1

    # The wrong canonical pair 00 cannot connect to 10 in a single m=2
    # fixed-input-prefix fiber, even when all four prefixes are allowed.
    wrong_anchor_pairs = []
    for prefix in words(2):
        image = {characteristic(30, prefix + exterior) for exterior in words(2)}
        wrong_anchor_pairs.append((0, 0) in image and (1, 0) in image)
    assert not any(wrong_anchor_pairs)
    # Using a shifted OR sign instead loses the sign-fixed property.
    z, zz = (0, 0, 0), (0, 0, 1)
    assert (z[1] | z[2]) != (zz[1] | zz[2])
    assert sign(30, z) == sign(30, zz)

    affine_conditional_cases = 0
    for b, c in words(2):
        for p in (Q(1, 7), Q(1, 3), Q(1, 2), Q(4, 5)):
            q = (1 - p) * rule(30, 0, b, c) + p * rule(30, 1, b, c)
            a = b | c
            assert q == a + (1 - 2 * a) * p
            assert q in (p, 1 - p)
            affine_conditional_cases += 1

    families = 0
    peel_count = 0
    for m in range(7):
        for kind in range(3):
            original = []
            for i in range(3):
                table = {}
                for w in words(m):
                    integer = sum((j + 1) * bit for j, bit in enumerate(w))
                    table[w] = Q(((integer * (kind + 1) + 3 * i + kind) % 13) - 6, 7)
                original.append(table)
            initial_defect = defect(original, m)
            initial_norm = norm(original)
            assert initial_norm <= Q(3 * 5 ** ((m + 1) // 2) - 1, 2) * initial_defect
            family, width = original, m
            while width:
                current_defect = defect(family, width)
                reduced, new_width = peel(family, width)
                error = max(abs(family[i][w] - reduced[i][w[:new_width]])
                            for i in range(3) for w in words(width))
                assert error <= 2 * current_defect
                assert defect(reduced, new_width) <= 5 * current_defect
                family, width = reduced, new_width
                peel_count += 1
            assert norm(family) <= defect(family, 0)
            families += 1
    assert defect([{(): Q(0)}], 0) == 0

    # These two local gates prove the singleton right edge is exactly t
    # by induction; no finite horizon is used for the empirical-time control.
    assert rule(30, 0, 0, 0) == 0
    assert rule(30, 1, 0, 0) == 1
    empirical_profiles = empirical_profile_controls()
    signed_graph = signed_graph_controls()
    literal_lifts = literal_lift_controls()

    # Exact constant-family base: both signs are realized by numbered gates.
    base_cases = 0
    for left in (Q(-2, 3), Q(0), Q(4, 5)):
        for current in (Q(-1, 7), Q(0), Q(6, 7)):
            d = max(abs(current - left), abs(current + left))
            assert abs(current) <= d
            base_cases += 1

    receipt = {
        'status': 'pass',
        'left_permutive_contexts': left_gates,
        'numbered_rule30_two_bit_images': images,
        'all_short_fixed_prefix_fiber_controls': fiber_counts,
        'separate_one_bit_controls': one_bit,
        'rational_conditional_xor_controls': affine_conditional_cases,
        'rational_inhomogeneous_families': families,
        'quantitative_peels': peel_count,
        'constant_base_cases': base_cases,
        'right_edge_induction_gates': 2,
        'finite_empirical_entropy_profile_controls': empirical_profiles,
        'signed_graph_and_coercivity_controls': signed_graph,
        'literal_section_lift_controls': literal_lifts,
        'negative_controls': [
            'canonical_00_cannot_join_10_in_any_memory_two_input_fiber',
            'shifted_sign_is_not_constant_on_the_one_bit_comparison',
        ],
        'scope': 'Independent finite audits of numbered local gates and rational elimination bounds. The all-site compactness, conditional-KL identity and infinite-memory theorem have written proofs; no sampled entropy limit is inferred.',
        'report_sha256': fingerprint(HERE / 'RESULTS.md'),
        'verifier_sha256': fingerprint(Path(__file__)),
        'dependencies': {str(p.relative_to(ROOT)): fingerprint(p) for p in [
            ROOT / 'experiments/rule30/conditional-entropy-rigidity/RESULTS.md',
            ROOT / 'experiments/rule30/markov-gibbs-rigidity/RESULTS.md',
            ROOT / 'experiments/rule30/exponential-gibbs-rigidity/RESULTS.md',
            ROOT / 'docs/rule30/AUDIT/AUDIT-rule22-sparse-sector-and-ensemble.md',
            ROOT / 'docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md',
            ROOT / 'docs/rule30/RESULTS-p3/RESULTS-p3-balanced-defect-normal-form.md',
        ]},
    }
    (HERE / 'verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
