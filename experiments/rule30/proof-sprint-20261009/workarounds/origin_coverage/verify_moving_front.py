from __future__ import annotations

import copy
import hashlib
import json
from itertools import product
from pathlib import Path

from verify_coverage import TABLE, full_step, reject
from verify_left_rank import forward, sig, dual

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WIDTH = 9


def step(z):
    bits = [(z >> j) & 1 for j in range(WIDTH)]
    return sum(TABLE[4 * (bits[j - 2] if j >= 2 else 0)
                     + 2 * (bits[j - 1] if j else 0) + bits[j]] << j
               for j in range(WIDTH))


def high(z):
    h = z.bit_length()
    assert h >= WIDTH
    return sum((z >> (h - 1 - j) & 1) << j for j in range(WIDTH))


def check_orbit(c, start):
    rows, mu, period = c["rows"], c["preperiod"], c["period"]
    assert rows and rows[0] == start and len(rows) == len(set(rows))
    assert 0 <= mu < len(rows) and period == len(rows) - mu
    assert all(step(s) == t for s, t in zip(rows, rows[1:]))
    assert step(rows[-1]) == rows[mu] == c["repeat"]


def value(c, age):
    assert age >= 0
    mu = c["preperiod"]
    return c["rows"][age if age < mu else mu + (age - mu) % c["period"]]


def theorem(d):
    assert d["width"] == WIDTH
    assert d["front_transition_table"] == [step(z) for z in range(512)]
    history = [int(z, 16) for z in d["complete_actual_H_hex"]]
    assert len(history) == 13 and history[0] == 1
    assert all(full_step(z, t) == history[t + 1] for t, z in enumerate(history[:-1]))
    actual = d["actual_front_orbit"]
    check_orbit(actual, history[WIDTH] & 511)
    assert actual["period"] == 4
    coalescence = []
    for a, bits in product(range(3), range(4)):
        state, out = a, 0
        for j in range(2):
            bit = bits >> j & 1
            out |= (bit ^ int(state != 0)) << j
            state = 2 if bit else int(state == 2)
        coalescence.append([a, bits, out, state])
    assert d["generator_two_bit_coalescence"] == coalescence
    assert all(len({c[3] for c in coalescence if c[1] == bits}) == 1 for bits in range(4))
    for a, z in product(range(3), range(256, 512)):
        out = forward(a, z)
        assert out.bit_length() == 11 and high(out) == step(high(z))
    expected = [(b,) + tail for b in (1, 2) for tail in product(range(3), repeat=4)]
    assert [tuple(c["core"]) for c in d["five_letter_seed_orbits"]] == expected
    for c in d["five_letter_seed_orbits"]:
        row = sig(c["core"])
        assert int(c["signature_hex"], 16) == row
        assert row.bit_length() == 10 - int(c["core"][0] == 1)
        check_orbit(c["front_orbit"], high(row))
    max_mu = max(c["front_orbit"]["preperiod"] for c in d["five_letter_seed_orbits"])
    periods = sorted({c["front_orbit"]["period"] for c in d["five_letter_seed_orbits"]})
    assert periods == d["seed_periods"] == [4]
    assert d["seed_max_preperiod"] == max_mu
    assert d["normalized_length_threshold"] == 5 + max_mu
    threshold = max(WIDTH + actual["preperiod"], 2 * (5 + max_mu))
    assert d["physical_clock_threshold"] == threshold
    assert d["eventual_clock_phase_fronts"] == [[r, value(actual, threshold + (r - threshold) % 4 - WIDTH)] for r in range(4)]
    assert d["all_onset_necessary_actual_front_entry_proved"] is True
    assert d["signature_front_formula_all_lengths_proved"] is True
    assert d["four_macro_clock_components_invariant"] is True
    centers = [row >> t & 1 for t, row in enumerate(history)]
    assert [c["onset"] for c in d["small_onset_mismatches"]] == list(range(WIDTH))
    for c in d["small_onset_mismatches"]:
        T = c["onset"]
        assert c["complete_H_T_hex"] == [hex(z) for z in history[:T + 1]]
        mismatch = next(t for t in range(T, len(history)) if centers[t] != (0, 0, 1, 1)[(t - T) % 4])
        assert c["first_mismatch"] == mismatch


def controls(d):
    actual = d["actual_front_orbit"]
    for c in d["rank_word_controls"]:
        word = tuple(c["dual"])
        core = tuple(reversed(word))
        n, row = len(core), sig(core)
        h = row.bit_length()
        assert n >= 5 and c["length"] == n and c["width"] == h
        assert h == 2 * n - int(core[0] == 1)
        seed = next(s for s in d["five_letter_seed_orbits"] if s["core"] == list(core[:5]))
        assert c["front"] == high(row) == value(seed["front_orbit"], n - 5)
        assert c["expected_front"] == value(actual, h - WIDTH)
        assert c["actual_clock_front_admitted"] == (c["front"] == c["expected_front"])
        following = dual(word)
        if following is not None:
            v = following[1]
            assert len(v) == n + 2 and sig(tuple(reversed(v))).bit_length() == h + 4
            assert (2 * len(v) - int(v[-1] == 1)) % 4 == h % 4


def scope(d):
    assert d["front_machine_is_full_right_controller"] is False
    assert d["all_onset_exclusion_proved"] is False and d["representatives_closed"] == []


def main():
    data = json.loads((HERE / "moving_front.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    theorem(data)
    controls(data)
    scope(data)
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    bad = copy.deepcopy(data)
    bad["front_transition_table"][3] ^= 1
    bad_case("moving-front original-rule transition altered", bad, theorem)
    bad = copy.deepcopy(data)
    bad["actual_front_orbit"]["rows"][0] ^= 1
    bad_case("actual early origin front replaced", bad, theorem)
    bad = copy.deepcopy(data)
    bad["generator_two_bit_coalescence"][0][3] = 2
    bad_case("generator independence before coalescence claimed", bad, theorem)
    bad = copy.deepcopy(data)
    bad["five_letter_seed_orbits"].pop()
    bad_case("possible five-letter seed omitted", bad, theorem)
    bad = copy.deepcopy(data)
    bad["eventual_clock_phase_fronts"][0][1] ^= 1
    bad_case("absolute clock phase changed", bad, theorem)
    bad = copy.deepcopy(data)
    bad["small_onset_mismatches"][0]["complete_H_T_hex"] = []
    bad_case("small onset discards complete singleton H", bad, theorem)
    bad = copy.deepcopy(data)
    bad["rank_word_controls"][0]["actual_clock_front_admitted"] ^= True
    bad_case("rank-word origin admission changed", bad, controls)
    bad = copy.deepcopy(data)
    bad["front_machine_is_full_right_controller"] = True
    bad_case("closed left front promoted to right-tail replacement", bad, scope)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("necessary phase entry promoted to exclusion", bad, scope)
    sources = (Path(__file__), HERE / "verify_left_rank.py", HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "all_onset_necessary_actual_front_entry_proved": True,
               "signature_front_formula_all_lengths_proved": True, "four_macro_clock_components_invariant": True,
               "original_rule_front_local_states": 512, "complete_five_letter_seed_orbits": 162,
               "rank_word_controls": len(data["rank_word_controls"]), "negative_controls_rejected": len(negatives),
               "negative_controls": negatives, "all_onset_exclusion_proved": False, "representatives_closed": [],
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"moving_front.json": hashlib.sha256((HERE / "moving_front.json").read_bytes()).hexdigest()}}
    (HERE / "moving_front_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "all_onset_necessary_actual_front_entry_proved", "rank_word_controls", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
