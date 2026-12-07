#!/usr/bin/env python3
"""Verify the TP3-011 internal-run refill identities and controls."""

from collections import deque
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
from period3_011_zero_tail_dual import generator_action, word_action, zero_transition

TABLE = (
    ((0, 0), (7, 2), (7, 2)),
    ((7, 2), (0, 0), (6, 2)),
    ((6, 2), (5, 2), (5, 2)),
    ((5, 2), (6, 2), (0, 0)),
    ((4, 2), (3, 1), (3, 1)),
    ((3, 1), (4, 2), (2, 1)),
    ((2, 1), (1, 0), (1, 0)),
    ((1, 0), (2, 1), (4, 2)),
)
PREFIX = ((2, 0, 0), (2, 0, 2))


def word(text):
    return tuple(map(int, text))


def act(w, state):
    output = []
    for symbol in w:
        state, emitted = TABLE[state][symbol]
        output.append(emitted)
    return state, tuple(output)


def transition(w):
    choices = []
    for branch, start in enumerate((0, 7)):
        finish, section = act(w, start)
        if finish == 0:
            choices.append((branch, PREFIX[branch] + section))
    assert len(choices) <= 1
    return choices[0] if choices else None


def normalized(w):
    end = len(w)
    while end and w[end - 1] == 0:
        end -= 1
    return w[:end]


def legal(w):
    return all(w[i:i + 2] not in ((0, 1), (1, 1)) for i in range(len(w) - 1)) and all(
        w[i:i + 3] != (2, 2, 0) for i in range(len(w) - 2)
    )


def run_lengths(w):
    return [len(list(group)) for symbol, group in groupby(w) if symbol == 0]


def cascade(w, state):
    outputs = [[], [], []]
    state = list(state)
    for symbol in w:
        emitted = symbol
        for layer in range(3):
            state[layer], emitted = TABLE[state[layer]][emitted]
            outputs[layer].append(emitted)
    return tuple(state), tuple(tuple(row) for row in outputs)


def witness_search():
    def monitor(count, seen, symbol):
        return (min(3, count + 1), seen) if symbol == 0 else (0, seen or count == 3)

    def advance(state, symbol):
        q1, q2, q3, history, input_zeros, output_zeros, seen = state
        if history[-1:] + (symbol,) in ((0, 1), (1, 1)) or history + (symbol,) == (2, 2, 0):
            return None
        input_zeros = input_zeros + 1 if symbol == 0 else 0
        if input_zeros > 2:
            return None
        q1, emitted1 = TABLE[q1][symbol]
        q2, emitted2 = TABLE[q2][emitted1]
        q3, _ = TABLE[q3][emitted2]
        output_zeros, seen = monitor(output_zeros, seen, emitted2)
        return q1, q2, q3, (history + (symbol,))[-2:], input_zeros, output_zeros, seen

    count, seen = 0, False
    for symbol in word("200202"):
        count, seen = monitor(count, seen, symbol)
    initial = (0, 7, 3, (), 0, count, seen)
    for symbol in PREFIX[0]:
        initial = advance(initial, symbol)
    previous = {initial: None}
    labels = {}
    queue = deque([initial])
    while queue:
        state = queue.popleft()
        if state[:3] == (0, 0, 0) and state[-1]:
            tail = []
            while previous[state] is not None:
                tail.append(labels[state])
                state = previous[state]
            return PREFIX[0] + tuple(reversed(tail)), len(previous)
        for symbol in range(3):
            following = advance(state, symbol)
            if following is not None and following not in previous:
                previous[following] = state
                labels[following] = symbol
                queue.append(following)
    raise AssertionError("expected accepting run-refill witness was absent")


def verify_mortality_certificate():
    certificate = json.loads((HERE / "mortality-certificate.json").read_text())
    assert len(certificate) == 7
    first = certificate[0]
    assert (first["prefix"], first["body"], first["suffix"]) == (
        "20020021210", "00", "222121"
    )
    assert (first["k_scale"], first["k_offset"]) == (2, 1)
    checked_orbits = 0
    for depth, family in enumerate(certificate):
        assert family["depth"] == depth
        prefix, body, suffix = (word(family[key]) for key in ("prefix", "body", "suffix"))
        accepted = []
        for branch, start in enumerate((0, 7)):
            initial, prefix_section = word_action(prefix, start)
            state = initial
            orbit, sections = [], []
            while state not in orbit:
                orbit.append(state)
                state, section = word_action(body, state)
                sections.append(section)
            assert state == initial
            suffix_results = [word_action(suffix, state) for state in orbit]
            record = family["branches"][branch]
            assert record == {
                "branch": branch,
                "initial": initial,
                "orbit": orbit,
                "terminal_outputs": [result[0] for result in suffix_results],
            }
            checked_orbits += 1
            for residue, (terminal, suffix_section) in enumerate(suffix_results):
                if terminal != 0:
                    continue
                following_suffix = sum(sections[:residue], ()) + suffix_section
                assert any(following_suffix)
                accepted.append({
                    "prefix": "".join(map(str, PREFIX[branch] + prefix_section)),
                    "body": "".join(map(str, sum(sections, ()))),
                    "suffix": "".join(map(str, normalized(following_suffix))),
                    "k_scale": family["k_scale"] * len(orbit),
                    "k_offset": family["k_offset"] + family["k_scale"] * residue,
                })
        if depth == 6:
            assert accepted == []
        else:
            following = certificate[depth + 1]
            assert accepted == [{key: following[key] for key in accepted[0]}]

    controls = {}
    for parameter, expected in ((1, 3), (7, 4), (63, 5), (31, 6)):
        current = word("2002002121") + (0,) * parameter + word("222121")
        for step in range(expected):
            result = zero_transition(current)
            assert result is not None and result[0] == 0
            current = normalized(result[1])
        assert zero_transition(current) is None
        controls[str(parameter)] = expected
    return {
        "all_parameter_family_substitutions": 6,
        "complete_branch_orbits_checked": checked_orbits,
        "seventh_transition_accepting_residues": 0,
        "direct_sharp_lifetime_controls": controls,
    }


def main():
    for state in range(8):
        for symbol in range(3):
            assert TABLE[state][symbol] == generator_action(symbol, state)
    for terminal in range(8):
        emissions = {
            emitted for row in TABLE for finish, emitted in row if finish == terminal
        }
        assert emissions == {0 if terminal < 2 else 1 if terminal < 4 else 2}
    assert sorted(row[0][0] for row in TABLE) == list(range(8))
    assert TABLE[0][0] == (0, 0)
    assert transition(()) == (0, word("200"))
    assert all(transition(word(w)) is None for w in ("1", "2", "21"))

    controls = 0
    padding_checks = 0
    suffix_checks = 0
    for size in range(9):
        for w in product(range(3), repeat=size):
            result = transition(w)
            assert result == zero_transition(w)
            controls += 1
            if size <= 5:
                for branch, start in enumerate((0, 7)):
                    end, section = act(w, start)
                    for k in range(4):
                        padded_end, padded_section = act(w + (0,) * k, start)
                        assert (padded_end == 0) == (end == 0)
                        if end == 0:
                            assert padded_section == section + (0,) * k
                        padding_checks += 1
            if w and normalized(w) == w and legal(w) and result is not None:
                raw = result[1]
                normal = normalized(raw)
                removed = len(raw) - len(normal)
                assert removed == (1 if w[-1] == 2 else 2)
                assert normal[-1] == 3 - w[-1]
                assert len(normal) == len(w) + 3 - removed
                suffix_checks += 1

    initial2, first_prefix_section = act(PREFIX[0], 0)
    initial3, _ = act(PREFIX[0] + first_prefix_section, 0)
    assert (initial2, initial3) == (7, 3)
    state, outputs = cascade(word("2002002121"), (0, 7, 3))
    assert state == (0, 0, 7)
    assert outputs[:2] == (word("2022221200"), word("2210221000"))
    assert cascade((0,), (0, 0, 7))[0] == (0, 0, 1)
    assert cascade((0,), (0, 0, 1))[0] == (0, 0, 7)
    state, outputs = cascade(word("222121"), (0, 0, 1))
    assert state == (0, 0, 0)
    assert outputs[:2] == (word("221200"), word("221000"))
    assert cascade(word("222121"), (0, 0, 7))[0][2] != 0

    samples = []
    for k in (1, 3, 5, 17, 101):
        w = word("2002002121") + (0,) * k + word("222121")
        first = transition(w)
        assert first[0] == 0
        w1 = normalized(first[1])
        assert w1 == word("20020222212") + (0,) * (k + 2) + word("2212")
        second = transition(w1)
        assert second[0] == 0
        w2 = normalized(second[1])
        assert w2 == word("2002022210221") + (0,) * (k + 3) + word("221")
        assert all(legal(v) for v in (w, w1, w2))
        assert transition(w2)[0] == 0
        energy_before = sum(n * n for n in run_lengths(w))
        energy_after = sum(n * n for n in run_lengths(w2))
        assert energy_before == k * k + 8
        assert energy_after == (k + 3) ** 2 + 6
        samples.append({"k": k, "energy_before": energy_before, "energy_after": energy_after})

    small = word("202021022")
    small1 = normalized(transition(small)[1])
    small2 = normalized(transition(small1)[1])
    assert small1 == word("20020212221")
    assert small2 == word("200202221202")
    assert transition(small2)[0] == 0
    assert [sum(n * n for n in run_lengths(w)) for w in (small, small2)] == [3, 6]
    found, states = witness_search()
    assert found == word("20020021210222121")
    assert states == 4229
    mortality = verify_mortality_certificate()
    files = [HERE / "RESULTS.md", HERE / "SCOPE.md", Path(__file__), HERE / "mortality-certificate.json", HERE.parent / "period3_011_zero_tail_dual.py"]
    report = {
        "status": "pass",
        "proof_scope": "all-length written normalization, suffix, refill and sharp uniform family-mortality proofs; finite complete loop certificates",
        "recursive_oracle_word_controls": controls,
        "branch_padding_controls": padding_checks,
        "accepted_normalized_residual_suffix_controls": suffix_checks,
        "symbolic_prefix_zero_loop_suffix": "pass",
        "even_parameter_branch_zero_negative_control": "pass",
        "refill_family_samples": samples,
        "reachability_witness": "".join(map(str, found)),
        "reachability_states_discovered": states,
        "uniform_family_mortality": mortality,
        "source_sha256": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in files},
    }
    (HERE / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
