"""Exact staggered B factorization, with a paid supplied-grammar N compiler."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def psi(digit):
    return 0 if digit == 0 else 1 if digit == 1 else 2


def raw_B(digits, state=1):
    """Independent arithmetic digit permutations; actual initial state is B."""
    output = []
    for digit in digits:
        digit = ((-digit) if state == 0 else digit + 1 if state == 1 else 3 - digit) % 4
        output.append(digit)
        state = psi(digit)
    return output, state


def join_fields(P, Q):
    return [d for p, q in zip(P, Q)
            for d in ((q & 1) | ((p & 1) << 1), (p >> 1) | ((q >> 1) << 1))]


def split_fields(digits):
    return ([(digits[j] >> 1) | ((digits[j + 1] & 1) << 1) for j in range(0, len(digits), 2)],
            [(digits[j] & 1) | ((digits[j + 1] >> 1) << 1) for j in range(0, len(digits), 2)])


def n_step(q, r, c, h):
    """N_R(Q), previous Rhigh=c and previous output high=h."""
    q0, q1, a, b = q & 1, q >> 1, r & 1, r >> 1
    low = q0 ^ (c | h)
    high = q1 ^ (a | (b ^ low))
    return low | (high << 1), b, high


def N(Q, R, boundary=(1, 0)):
    c, h = boundary
    output = []
    for q, r in zip(Q, R):
        v, c, h = n_step(q, r, c, h)
        output.append(v)
    return output


def inverse_N(V, R, boundary=(1, 0)):
    c, h = boundary
    output = []
    for v, r in zip(V, R):
        a, b, low, high = r & 1, r >> 1, v & 1, v >> 1
        output.append((low ^ (c | h)) | ((high ^ (a | (b ^ low))) << 1))
        c, h = b, high
    return output


def M(P, Q, boundary=(1, 0)):
    """The nonlinear half is still constructed by a chronological scan."""
    c, h = boundary
    output = []
    for p, q in zip(P, Q):
        p0, p1, q0, q1 = p & 1, p >> 1, q & 1, q >> 1
        a = p0 ^ (h | q0)
        v0 = q0 ^ (c | h)
        b = p1 ^ (v0 | a)
        h = q1 ^ (a | p1)
        c = b
        output.append(a | (b << 1))
    return output


def inverse_M(R, Q, boundary=(1, 0)):
    V = N(Q, R, boundary)
    h = boundary[1]
    result = []
    for r, q, v in zip(R, Q, V):
        p0 = (r & 1) ^ (h | (q & 1))
        p1 = (r >> 1) ^ ((v & 1) | (r & 1))
        result.append(p0 | (p1 << 1))
        h = v >> 1
    return result


def marked_channel(n):
    """Return (field, even-time macro index, coarse digit, selected bit)."""
    if n < 2:
        raise ValueError("c0=c1=1 are direct boundary values")
    m, residue = divmod(n, 4)
    if residue == 0:
        return "R", m, m - 1, 1
    if residue == 1:
        return "U", m + 1, m - 1, 1
    if residue == 2:
        return "U", m + 1, m, 0
    return "R", m + 1, m, 0


def orbit(mapping, start):
    visited, where = [], {}
    while start not in where:
        where[start] = len(visited)
        visited.append(start)
        start = mapping[start]
    return visited, where[start], len(visited) - where[start]


def orbit_at(values, mu, period, count):
    return values[count] if count < len(values) else values[mu + (count - mu) % period]


class NCompiler:
    """Input is an already ALIGNED finite pair grammar (Q,R).

    Nodes: ("digit",Q,R), ("cat",left,right), ("repeat",child,count).
    All input construction, including alignment, is a supplied prerequisite.
    """
    def __init__(self, nodes):
        self.inputs = nodes
        self.maps, self.lengths = [], []
        self.outputs, self.out_lengths, self.intern = [], [], {}
        self.cache = {}
        self.context_requests = self.repeat_operand_bits = 0
        self.empty = self.output(("empty",), 0)
        for i, spec in enumerate(nodes):
            kind = spec[0]
            if kind == "digit":
                _, q, r = spec
                assert q in range(4) and r in range(4)
                mapping = []
                for state in range(4):
                    _, c, h = n_step(q, r, state & 1, state >> 1)
                    mapping.append(c | (h << 1))
                self.maps.append(tuple(mapping))
                self.lengths.append(1)
            elif kind == "cat":
                _, left, right = spec
                assert 0 <= left < i and 0 <= right < i
                self.maps.append(tuple(self.maps[right][s] for s in self.maps[left]))
                self.lengths.append(self.lengths[left] + self.lengths[right])
            elif kind == "repeat":
                _, child, count = spec
                assert 0 <= child < i and count >= 0
                self.repeat_operand_bits += count.bit_length()
                self.maps.append(tuple(orbit_at(*orbit(self.maps[child], s), count) for s in range(4)))
                self.lengths.append(self.lengths[child] * count)
            else:
                raise ValueError(kind)

    def output(self, key, length):
        if key not in self.intern:
            self.intern[key] = len(self.outputs)
            self.outputs.append(key)
            self.out_lengths.append(length)
        return self.intern[key]

    def concat(self, left, right):
        if left == self.empty:
            return right
        if right == self.empty:
            return left
        return self.output(("cat", left, right), self.out_lengths[left] + self.out_lengths[right])

    def repeat(self, child, count):
        if count == 0 or child == self.empty:
            return self.empty
        if count == 1:
            return child
        self.repeat_operand_bits += count.bit_length()
        return self.output(("repeat", child, count), self.out_lengths[child] * count)

    def transduce(self, node, state=1):
        self.context_requests += 1
        key = (node, state)
        if key in self.cache:
            return self.cache[key]
        spec = self.inputs[node]
        if spec[0] == "digit":
            _, q, r = spec
            v, c, h = n_step(q, r, state & 1, state >> 1)
            result = self.output(("digit", v), 1), c | (h << 1)
        elif spec[0] == "cat":
            left, middle = self.transduce(spec[1], state)
            right, end = self.transduce(spec[2], middle)
            result = self.concat(left, right), end
        else:
            _, child, count = spec
            states, mu, period = orbit(self.maps[child], state)
            output = self.empty
            for s in states[:min(count, mu)]:
                block, _ = self.transduce(child, s)
                output = self.concat(output, block)
            if count > mu:
                quotient, remainder = divmod(count - mu, period)
                cycle = self.empty
                for s in states[mu:mu + period]:
                    block, _ = self.transduce(child, s)
                    cycle = self.concat(cycle, block)
                output = self.concat(output, self.repeat(cycle, quotient))
                for s in states[mu:mu + remainder]:
                    block, _ = self.transduce(child, s)
                    output = self.concat(output, block)
            result = output, orbit_at(states, mu, period, count)
        assert result[1] == self.maps[node][state]
        assert self.out_lengths[result[0]] == self.lengths[node]
        self.cache[key] = result
        return result

    def digit_at(self, node, index):
        if not 0 <= index < self.out_lengths[node]:
            raise ValueError("query outside output grammar")
        visits = operand_bits = 0
        while True:
            visits += 1
            operand_bits += max(1, index.bit_length())
            spec = self.outputs[node]
            if spec[0] == "digit":
                return spec[1], {"node_visits": visits, "index_operand_bits": operand_bits}
            if spec[0] == "cat":
                left, right = spec[1:]
                if index < self.out_lengths[left]:
                    node = left
                else:
                    index -= self.out_lengths[left]
                    node = right
            else:
                node = spec[1]
                index %= self.out_lengths[node]


def verify():
    local_cases = affine_cases = inverse_cases = 0
    for c, h, p, q in itertools.product(range(2), range(2), range(4), range(4)):
        R = M([p], [q], (c, h))
        V = N([q], R, (c, h))
        raw, _ = raw_B(join_fields([p], [q]), psi(c | (h << 1)))
        assert split_fields(raw) == (R, V)
        assert inverse_M(R, [q], (c, h)) == [p]
        assert inverse_N(V, R, (c, h)) == [q]
        local_cases += 1
    for c, h, q, r in itertools.product(range(2), range(2), range(4), range(4)):
        v, _, hp = n_step(q, r, c, h)
        a, b, q0, q1 = r & 1, r >> 1, q & 1, q >> 1
        coefficient = (1 ^ c) & (1 ^ a)
        constant = q1 ^ a ^ ((1 ^ a) & (b ^ q0 ^ c))
        assert hp == ((coefficient & h) ^ constant)
        assert inverse_N([v], [r], (c, h)) == [q]
        affine_cases += 1
        inverse_cases += 1

    # Directed arbitrary words; these are not asserted to have actual ancestry.
    words = [([0, 1, 2, 3], [3, 2, 1, 0]),
             ([3, 0, 2], [0, 1, 3]), ([1, 1, 0], [2, 2, 0])]
    for P, Q in words:
        R = M(P, Q)
        V = N(Q, R)
        raw, _ = raw_B(join_fields(P, Q))
        assert split_fields(raw) == (R, V)
        assert inverse_N(V, R) == Q and inverse_M(R, Q) == P
        next_raw, _ = raw_B(raw)
        assert split_fields(next_raw)[0] == M(R, V)
        zeros = [0] * len(Q)
        alt = [q ^ 3 for q in Q]
        assert N([a ^ b for a, b in zip(Q, alt)], R) == [
            a ^ b ^ c for a, b, c in zip(N(Q, R), N(alt, R), N(zeros, R))]

    seed_output, seed_state = raw_B([0, 0])
    assert seed_output == [1, 1] and seed_state == 1
    assert split_fields(seed_output)[0] == [2]  # T(0)=(0,2) at every site.
    marked_index_checks = []
    for n in range(2, 18):
        h, e = divmod(n, 2)
        exponent, fine_index = h + 1 + e, h - 1
        coarse_index, d = divmod(fine_index, 2)
        if d == e:
            assert exponent % 2 == 0
            expected = ("U", exponent // 2, coarse_index, d)
        else:
            assert exponent % 2 == 1
            expected = ("R", (exponent - 1) // 2, coarse_index, d)
        assert marked_channel(n) == expected
        marked_index_checks.append({"center_index": n, "B_exponent": exponent,
                                    "fine_index": fine_index, "decoded": list(expected)})

    # Exact nonaffinity discriminator for M at fixed zero Q.
    m_witness = []
    for first in range(4):
        R = M([first, 0], [0, 0])
        m_witness.append(R[0] | (R[1] << 2))
    assert m_witness == [10, 15, 12, 13]
    assert m_witness[0] ^ m_witness[1] ^ m_witness[2] ^ m_witness[3] == 4

    # Q=0 still has an exact one-carry scan, despite this nonaffinity.
    special = []
    for P, _ in words:
        c, R = 0, []
        for p in P:
            a = (p & 1) ^ c
            R.append(a | (((p >> 1) ^ 1) << 1))
            c = a | (p >> 1)
        assert R == M(P, [0] * len(P))
        special.append({"P": P, "M_zero_Q": R})

    # One new B pass on the previously proved complete B8 seed ray.
    root = Path(__file__).resolve().parents[2]
    prior_path = root / "experiments/rule30/p3-b-two-channel-block.json"
    prior = json.loads(prior_path.read_text())
    for name, digest in prior["source_sha256"].items():
        dependency = prior_path.parent / name
        assert hashlib.sha256(dependency.read_bytes()).hexdigest() == digest
    certificate = next(x for x in prior["verification"]["actual_seed_ray_certificates"]
                       if x["B_exponent"] == 8)
    assert certificate["output_prefix"] == [0, 0, 3]
    assert certificate["output_period"] == [0, 3, 3, 2]
    prefix, state = raw_B(certificate["output_prefix"])
    first, state = raw_B(certificate["output_period"], state)
    cycle, end = raw_B(certificate["output_period"], state)
    assert prefix == [1, 1, 0] and first == [0, 1, 0, 2]
    assert state == end == 2 and cycle == [3, 0, 1, 3]
    b9_closed_state = state
    # One-period regrouping aligns fine pairs without losing the seam.
    paired_prefix, period_state = raw_B([0, 0, 3, 0, 3, 3])
    paired_period, paired_end = raw_B([2, 0, 3, 3], period_state)
    paired_cycle, paired_cycle_end = raw_B([2, 0, 3, 3], paired_end)
    assert period_state == 0 and paired_end == paired_cycle_end == 1
    Rprefix, _ = split_fields(paired_prefix)
    Rperiod, _ = split_fields(paired_period)
    Rcycle, _ = split_fields(paired_cycle)
    assert Rprefix == [2, 0, 0] and Rperiod == [3, 2]
    assert Rcycle == Rperiod
    carry_coefficients = []
    previous_high = 1
    for r in Rprefix + Rperiod:
        carry_coefficients.append((1 ^ previous_high) & (1 ^ (r & 1)))
        previous_high = r >> 1
    assert carry_coefficients[:4] == [0, 0, 1, 0]

    # Complete local positive-finite counter to an overstrong reset argument.
    H = lambda x: (x >> 2) ^ ((x >> 1) | x)
    assert H(13) == 12 and H(12) == 13
    assert split_fields([1, 0, 1, 0])[0] == [0, 0]

    # Supplied paired-grammar controls, not constructed actual orbit grammars.
    grammar_cases = []
    for count in (0, 1, 2, 5):
        nodes = [("digit", 0, 0), ("digit", 1, 2), ("cat", 0, 1),
                 ("repeat", 2, count), ("digit", 3, 1), ("cat", 3, 4)]
        compiler = NCompiler(nodes)
        pairs = [(0, 0), (1, 2)] * count + [(3, 1)]
        for state in range(4):
            out, end = compiler.transduce(5, state)
            expected = N([q for q, r in pairs], [r for q, r in pairs], (state & 1, state >> 1))
            assert [compiler.digit_at(out, j)[0] for j in range(len(pairs))] == expected
        assert len(compiler.cache) <= 4 * len(nodes)
        assert len(compiler.outputs) <= 36 * len(nodes) + 1
        grammar_cases.append({"repeat_count": count, "input_nodes": len(nodes),
                              "compiled_contexts": len(compiler.cache), "output_nodes": len(compiler.outputs)})
    huge = 10 ** 100 + 7
    compiler = NCompiler([("digit", 0, 0), ("repeat", 0, huge)])
    out, end = compiler.transduce(1)
    queries = []
    for j in (0, 1, huge // 2, huge - 1):
        digit, work = compiler.digit_at(out, j)
        assert digit == 3
        queries.append({"index": str(j), "digit": digit, **work})
    assert compiler.out_lengths[out] == huge
    assert len(compiler.cache) <= 8
    assert len(compiler.outputs) <= 73

    sources = [Path(__file__).resolve(),
               root / "docs/rule30/RESULTS-p3-staggered-affine-field.md",
               root / "docs/rule30/RESULTS-p3-actual-b-query.md",
               root / "docs/rule30/RESULTS-p3-b-two-channel-block.md",
               prior_path]
    return {
        "status": "PASS", "date": "2026-09-14",
        "scope": "Exact staggered factorization and conditional supplied-pair-grammar compilation; no fast actual B-power query",
        "complete_factorization_local_cases": local_cases,
        "complete_affine_carry_cases": affine_cases,
        "complete_local_inverse_cases": inverse_cases,
        "directed_word_controls": len(words),
        "actual_initial_staggered_pair": [0, 2],
        "marked_index_algebra_controls": marked_index_checks,
        "nonaffine_M_zero_Q": {"outputs": m_witness, "affine_rectangle_xor": 4,
                              "ancestry": "arbitrary-input control, not an actual orbit claim"},
        "zero_Q_one_carry_controls": special,
        "actual_B9_ray": {"source": "previously certified B8=003(0332)^infinity",
                         "fine_prefix": prefix + first, "fine_period": cycle,
                         "closed_B_state": b9_closed_state, "P_prefix": Rprefix, "P_period": Rperiod,
                         "first_affine_carry_coefficients": carry_coefficients,
                         "refuted": "all-spatial avoidance of 00 in P of odd B powers",
                         "not_refuted_by_this_witness": "at most one consecutive nonreset carry step"},
        "positive_finite_zero_P_ray": {"H_cycle": [13, 12], "itinerary_period": [1, 0], "P_period": [0]},
        "supplied_grammar_controls": grammar_cases,
        "huge_repeat_control": {"count": str(huge), "input_nodes": 2,
                                "compiled_contexts": len(compiler.cache),
                                "output_nodes": len(compiler.outputs),
                                "repeat_operand_bits_charged": compiler.repeat_operand_bits,
                                "marked_queries": queries, "expanded_word_materialized": False,
                                "query_counter_scope": "partial: node visits and index operand widths; length operands, memory access, and arithmetic implementation remain charged"},
        "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sources}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-staggered-affine-field.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "local_cases": result["complete_factorization_local_cases"],
                      "huge_repeat_contexts": result["huge_repeat_control"]["compiled_contexts"]}))
