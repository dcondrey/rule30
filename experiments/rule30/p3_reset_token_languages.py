"""Exact reset-language and even-stream certificates for K.

This closes finite automata over all input words, rather than testing an
expanding rectangle of singleton queries. It does not establish a finite
token-family closure under arbitrarily many K passes.
"""
from __future__ import annotations

from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import time

from p3_dyadic_sections import independent_center, state_value


PERMS = ((0, 3, 2, 1), (1, 2, 3, 0), (3, 2, 1, 0))


def step(states, digit, arithmetic=False):
    following = []
    for state in states:
        digit = ((-digit if state == 0 else digit + 1 if state == 1 else 3 - digit) % 4
                 if arithmetic else PERMS[state][digit])
        following.append(min(digit, 2))
    return tuple(following), digit


def run(states, word, arithmetic=False):
    out = []
    for digit in word:
        states, digit = step(states, digit, arithmetic)
        out.append(digit)
    return states, out


def reset_automaton():
    def move(subset, digit):
        return tuple(sorted({3 * out[0] + out[1] for q in subset
                             for out in [step(divmod(q, 3), digit)[0]]}))
    start = tuple(range(9))
    subsets, words, index = [start], [""], {start: 0}
    transitions = []
    for subset in subsets:
        word = words[index[subset]]
        row = []
        for digit in range(4):
            out = move(subset, digit)
            if out not in index:
                index[out] = len(subsets)
                subsets.append(out)
                words.append(word + str(digit))
            row.append(index[out])
        transitions.append(row)
    assert len(subsets) == 22
    for number, subset in enumerate(subsets):
        for digit in range(4):
            independently = tuple(sorted({3 * out[0] + out[1] for q in subset
                for out in [step(divmod(q, 3), digit, True)[0]]}))
            assert independently == subsets[transitions[number][digit]]
    reset_words = [words[i] for i, subset in enumerate(subsets) if len(subset) == 1]
    assert min(reset_words, key=lambda s: (len(s), s)) == "12"
    # All prefixes of the actual even stream (02)^infinity avoid reset.
    subset, phase, seen, rows = start, 0, {}, []
    while (subset, phase) not in seen:
        seen[subset, phase] = len(rows)
        assert len(subset) > 1
        nxt = move(subset, 2 * phase)
        rows.append({"subset": list(subset), "phase": phase,
                     "next_subset": list(nxt), "next_phase": 1 - phase})
        subset, phase = nxt, 1 - phase
    mu = seen[subset, phase]
    assert (mu, len(rows) - mu) == (4, 2)
    return {"subsets": [list(s) for s in subsets], "transitions": transitions,
            "shortest_representatives": words, "shortest_reset_word": "12",
            "actual_02_stream_no_reset": {"rows": rows, "transient": mu,
                                         "period": len(rows) - mu}}


def even_stream_formula(bits):
    parity = low = 0
    result = []
    for bit in bits:
        parity ^= bit
        result.append(low + 2 * parity)
        low = (1 - parity) * (1 - low)
    return result


def four_pass_even_automaton():
    initial = (2,) * 4
    states, words, index = [initial], [""], {initial: 0}
    rows, bad = [], []
    for state in states:
        word = words[index[state]]
        row = []
        for digit in (0, 2):
            nxt, output = step(state, digit)
            assert (nxt, output) == step(state, digit, True)
            if nxt not in index:
                index[nxt] = len(states)
                states.append(nxt)
                words.append(word + str(digit))
            row.append({"input": digit, "output": output, "next": index[nxt]})
            if output & 1:
                bad.append(word + str(digit))
        rows.append(row)
    assert len(states) == 17
    witness = min(bad, key=lambda word: (len(word), word))
    assert witness == "200"
    _, output = run(initial, map(int, witness), True)
    assert output == [2, 0, 3]
    return {"states": [list(s) for s in states], "transitions": rows,
            "shortest_representatives": words,
            "shortest_bad_input": witness, "witness_output": "203",
            "shortest_bad_length": len(witness)}


def periodic_stream(period, layers):
    state, phase = (2,) * layers, 0
    seen, rows = {}, []
    while (state, phase) not in seen:
        seen[state, phase] = len(rows)
        nxt, out = step(state, period[phase])
        assert (nxt, out) == step(state, period[phase], True)
        rows.append({"states": list(state), "phase": phase, "output": out,
                     "next_states": list(nxt), "next_phase": (phase + 1) % len(period)})
        state, phase = nxt, (phase + 1) % len(period)
    mu = seen[state, phase]
    return {"input_period": list(period), "K_passes": layers,
            "rows": rows, "transient": mu, "period": len(rows) - mu,
            "output_prefix": [r["output"] for r in rows[:mu]],
            "output_cycle": [r["output"] for r in rows[mu:]]}


def h_gate_scan(x):
    bits = bin(x)[2:][::-1]
    def bit(j):
        return int(bits[j]) if j < len(bits) else 0
    out = [bit(j + 2) ^ (bit(j + 1) | bit(j)) for j in range(len(bits))]
    return int("".join(map(str, reversed(out))), 2)


def actual_core_control(exponent):
    x = 0
    for _ in range(exponent):
        next_x = x ^ ((x << 1) | (x << 2)) ^ (3 - 2 * (x & 1))
        assert next_x == state_value("C", x)
        x = next_x
    source = x
    seen, orbit = {}, []
    while x not in seen:
        assert len(orbit) < 20
        seen[x] = len(orbit)
        orbit.append(x)
        x = h_gate_scan(x)
    mu = seen[x]
    return {"C_exponent": exponent, "source_integer": source,
            "H_orbit": orbit, "transient": mu, "period": len(orbit) - mu,
            "output_prefix": [x & 3 for x in orbit[:mu]],
            "output_cycle": [x & 3 for x in orbit[mu:]]}


def verify():
    started = time.monotonic()
    # This is a finite proof-domain check of the two-state formula's local
    # induction step, not a sample used to infer arbitrary-word validity.
    local_formula = []
    for parity, low, bit in itertools.product(range(2), repeat=3):
        first = 2 if parity == 0 else 1
        second_options = (0,) if low else (1, 2)
        for second in second_options:
            states, out = step((first, second), 2 * bit, True)
            next_parity = parity ^ bit
            assert out == low + 2 * next_parity
            assert states[0] == (2 if next_parity == 0 else 1)
            assert int(states[1] == 0) == (1 - next_parity) * (1 - low)
            local_formula.append([parity, low, bit, second, out])
    formula_controls = []
    for word in ("", "0", "1", "00101", "10111000", "01010101"):
        bits = list(map(int, word))
        result = even_stream_formula(bits)
        assert run((2, 2), [2 * b for b in bits], True)[1] == result
        assert not result or result[0] & 1 == 0
        assert all((result[i + 1] & 1) == int(result[i] == 0)
                   for i in range(len(result) - 1))
        previous = 0
        rebuilt = []
        for digit in result:
            high = digit >> 1
            rebuilt.append(high ^ previous)
            previous = high
        assert rebuilt == bits
        formula_controls.append({"input_bits": word, "output_digits": result})
    sixth = periodic_stream((0, 2), 2)
    eighth = periodic_stream((0, 2), 4)
    assert sixth["output_prefix"] == [0, 3] and sixth["output_cycle"] == [2, 0, 1, 2]
    assert eighth["output_prefix"] == [0, 0, 2, 0, 2]
    assert eighth["output_cycle"] == [2, 0, 1, 3]
    fourth_core, eighth_core = actual_core_control(4), actual_core_control(8)
    assert fourth_core["output_prefix"] == [] and fourth_core["output_cycle"] == [0, 2]
    assert eighth_core["output_prefix"] == eighth["output_prefix"]
    assert eighth_core["output_cycle"] == eighth["output_cycle"]
    assert independent_center(14) == ((eighth["rows"][6]["output"] >> 1) & 1)
    assert independent_center(15) == (eighth["rows"][7]["output"] & 1)
    # For every periodic R word, the adjacency law implies N1+N3=N0.
    # The actual eventual period2013 contains each digit once, so no
    # alphabet permutation, phase shift, or finite-prefix decoration
    # puts its tail in R; it is also not a relabeling of a two-symbol E tail.
    decorated_controls = []
    for permutation in itertools.permutations(range(4)):
        cycle = [permutation[d] for d in eighth["output_cycle"]]
        counts = [cycle.count(d) for d in range(4)]
        assert counts == [1, 1, 1, 1]
        assert counts[1] + counts[3] != counts[0]
        assert len(set(cycle)) == 4
        decorated_controls.append(list(permutation))
    return {"two_pass_reset_automaton": reset_automaton(),
            "even_stream_local_induction_cases": local_formula,
            "even_stream_formula_controls": formula_controls,
            "four_pass_even_automaton": four_pass_even_automaton(),
            "actual_sixth_iterate_from_fourth": sixth,
            "actual_eighth_iterate_from_fourth": eighth,
            "independent_integer_core_controls": [fourth_core, eighth_core],
            "alphabet_permutation_controls": decorated_controls,
            "elapsed_seconds": time.monotonic() - started}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-reset-token-languages.md"
    paths = [here, here.with_name("p3_dyadic_sections.py"), report]
    result = {"schema": "rule30.p3-reset-token-languages.v1",
              "status": "Exact reset and even-stream languages; proposed four-pass return and decorated two-family closure refuted",
              "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in paths},
              "arbitrary_finite_token_closure_refuted": False,
              "uniform_small_grammar_under_K_iteration_proved": False,
              "sublinear_singleton_algorithm_proved": False}
    here.with_name("p3-reset-token-languages.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "reset_subset_states": 22,
                      "four_pass_even_states": 17, "shortest_bad_prefix": "200 -> 203",
                      "actual_K8": "00202(2013)^infinity",
                      "seconds": result["verification"]["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
