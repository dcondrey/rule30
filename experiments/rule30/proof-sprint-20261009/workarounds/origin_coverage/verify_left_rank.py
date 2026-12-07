from __future__ import annotations

import copy
import hashlib
import json
from collections import deque
from itertools import product
from pathlib import Path

from verify_coverage import TABLE, cells, full_step, integer, reject
from verify_origin_defects import generic_inverse, verify_right

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
DRIVE = (0, 0, 1, 1)
BAD = {(0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2), (1, 0, 1),
       (1, 1, 0), (1, 1, 1), (1, 1, 2), (2, 0, 1), (2, 1, 1), (2, 2, 0)}
PREFIXES = ((2, 0, 0, 0), (2, 0, 0, 2))


def trim(word):
    word = tuple(word)
    while word and word[0] == 0:
        word = word[1:]
    return word


def scan(word):
    carry, out = 0, []
    table = ((0, 0, 1), (2, 2, 2))
    for a in word:
        out.append(table[carry][a])
        carry ^= int(a != 0)
    return tuple(out), carry


def quotient(word, c):
    out, carry = scan(trim(word))
    return trim(out + (2 if carry else c,))


def forward(a, z):
    out = 0
    for j in range(z.bit_length()+2):
        bit = z >> j & 1
        out |= (bit ^ int(a != 0)) << j
        a = 2 if bit else int(a == 2)
    assert a == 0
    return out


def sig(word):
    z = 0
    for a in word:
        z = forward(a, z)
    return z


def inverse(a, q):
    out = 0
    for j in range(4):
        recovered = (q >> j & 1) ^ int(a != 0)
        out |= recovered << j
        a = 2 if recovered else int(a == 2)
    return out, a


INV = {(a, q): inverse(a, q) for a in range(3) for q in range(16)}


def word_inverse(word, q):
    section = []
    for a in word:
        q, b = INV[a, q]
        section.append(b)
    return q, tuple(section)


def dual(word):
    accepted = []
    for d in range(2):
        q, section = word_inverse(word, 15*d)
        if q == 0:
            out = PREFIXES[d]+section
            while out and out[-1] == 0:
                out = out[:-1]
            accepted.append((d, out))
    assert len(accepted) <= 1
    return accepted[0] if accepted else None


def macro(word):
    out = trim(word)
    for i, c in enumerate(DRIVE):
        if i and sig(out) & 1 != (0, 0, 1)[i-1]:
            return None
        out = quotient(out, c)
    return out


def left_step(z, c):
    bits = cells(z, max(1, z.bit_length())) + [0]
    out = []
    for j in range(len(bits)):
        far = bits[j+1] if j+1 < len(bits) else 0
        near = c if j == 0 else bits[j-1]
        out.append(TABLE[4*far+2*bits[j]+near])
    return integer(out)


def left_block(z):
    out = [z]
    for c in DRIVE:
        out.append(left_step(out[-1], c))
    return out


def rank(word):
    n = len(word)
    padded = tuple(word)+(0, 0)
    places = [i for i in range(n) if padded[i:i+3] in BAD]
    return len(places), sum(n-i for i in places)


def edge(s, a):
    q1, b = INV[a, s[0]]
    q2, _ = INV[b, s[1]]
    target = (q1, q2, s[3], a, s[5], b)
    cost = int(s[4:6]+(b,) in BAD)-int(s[2:4]+(a,) in BAD)
    return target, cost


def padding(s):
    s, x = edge(s, 0)
    _, y = edge(s, 0)
    return x+y


def check_potential(cert):
    assert cert["empty"] is False and "positive_cycle" not in cert
    d, e = cert["first"], cert["second"]
    q2, _ = word_inverse(PREFIXES[d], 15*e)
    initial = (15*d, q2, 3, 3, *PREFIXES[d][-2:])
    saved = {tuple(s): h for s, h in cert["potential"]}
    assert len(saved) == len(cert["potential"]) == 2308
    assert saved[initial] == 0 and all(type(h) is int and h <= 0 for h in saved.values())
    queue, reached = deque([initial]), {initial}
    edges, terminal_bounds, first_bounds = {}, [], []
    while queue:
        s = queue.popleft()
        outgoing = tuple(edge(s, a) for a in range(3))
        edges[s] = outgoing
        for target, cost in outgoing:
            assert target in saved and saved[target] >= saved[s]+cost
            if target not in reached:
                reached.add(target)
                queue.append(target)
        if s[0] == 0:
            assert s[4:] == (0, 0) and padding(s) <= 0
            first_bounds.append(saved[s]+padding(s))
        if s[:2] == (0, 0):
            terminal_bounds.append(saved[s]+padding(s))
    assert reached == set(saved)
    assert cert["reachable_states"] == cert["live_states"] == len(reached)
    assert cert["terminal_states"] == len(terminal_bounds) == 9
    assert cert["max_rank_difference"] == max(terminal_bounds) == max(first_bounds) == 0
    return initial, edges, saved


def check_strict(cert, model):
    assert cert["empty"] is True and cert["terminals"] == [] and cert["second_branch"] == 0
    initial, edges, potential = model
    saved = {(tuple(s), flag) for s, flag in cert["reachable_augmented_states"]}
    assert len(saved) == len(cert["reachable_augmented_states"]) == 2308
    assert all(type(flag) is bool for _, flag in saved)
    start = (initial, False)
    assert start in saved
    queue, reached = deque([start]), {start}
    while queue:
        s, flag = queue.popleft()
        bad_pad = s[2:4]+(0,) in BAD or (s[3], 0, 0) in BAD
        accepting = s[0] == 0 and s[3] in (1, 2) and (flag or bad_pad) and potential[s]+padding(s) == 0
        assert not accepting
        for a, (target, cost) in enumerate(edges[s]):
            if potential[target] == potential[s]+cost:
                augmented = (target, flag or s[2:4]+(a,) in BAD)
                assert augmented in saved
                if augmented not in reached:
                    reached.add(augmented)
                    queue.append(augmented)
    assert reached == saved
    return len(reached)


def check_trajectory(case):
    words = [tuple(w) for w in case["words"]]
    assert case["signatures_hex"] == [hex(sig(w)) for w in words]
    assert case["successful_macros"] == len(words)-1
    assert len(case["physical_left_blocks_hex"]) == len(words)-1
    for w, following, saved in zip(words, words[1:], case["physical_left_blocks_hex"]):
        assert macro(w) == following
        rows = left_block(sig(w))
        assert saved == [hex(z) for z in rows] and rows[-1] == sig(following)
        step = dual(tuple(reversed(w)))
        assert step is not None and tuple(reversed(step[1])) == following
    assert case["terminated"] == (macro(words[-1]) is None)
    return words


def check_origin(case):
    assert case["infinite_center_compatibility"] is False
    T = case["onset"]
    history = [int(x, 16) for x in case["complete_singleton_history_hex"]]
    assert history[0] == 1 and len(history) == T+65
    for t, z in enumerate(history[:-1]):
        assert full_step(z, t) == history[t+1]
    cores, core = [()], ()
    for t, z in enumerate(history[:T]):
        core = quotient(core, z >> t & 1)
        L = sum((history[t+1] >> (t+1-j) & 1) << (j-1) for j in range(1, t+2))
        assert sig(core) == L
        cores.append(core)
    assert [list(w) for w in cores] == case["actual_origin_cores"]
    left = [sig(core)]
    future_cores = [core]
    for t in range(64):
        core = quotient(core, DRIVE[t % 4])
        left.append(left_step(left[-1], DRIVE[t % 4]))
        assert sig(core) == left[-1]
        future_cores.append(core)
    assert case["driven_left_rows_hex"] == [hex(x) for x in left]
    assert case["driven_left_cores"] == [list(w) for w in future_cores]
    right = [int(x, 16) for x in case["driven_right_rows_hex"]]
    verify_right(right, history[T] >> (T+1))
    columns = generic_inverse(right)
    assert case["inverse_columns_hex"] == [hex(integer(xs)) for xs in columns]
    defects = [history[T] >> T & 1]
    defects += [xs[0] ^ (history[T] >> (T-j) & 1 if j <= T else 0)
                for j, xs in enumerate(columns[1:], 1)]
    errors = [(z >> (T+t) & 1) ^ DRIVE[t % 4] for t, z in enumerate(history[T:])]
    assert case["origin_defects"] == defects and case["actual_center_errors"] == errors
    first = next(j for j, bit in enumerate(errors) if bit)
    assert first == next(j for j, bit in enumerate(defects) if bit) == (6 if T == 6 else 4)
    assert case["A0_entry_block"] == next(k for k, z in enumerate(right[::4]) if z & 3)
    return {"onset": T, "complete_singleton_rows": len(history), "first_mismatch": first}


def check_flat(case):
    assert case["empty"] is False
    words = [tuple(w) for w in case["word_chain"]]
    branches = case["branches"]
    assert case["word"] == list(words[0]) and len(words) == len(branches)+1
    for w, v, d in zip(words, words[1:], branches):
        assert dual(w) == (d, v)
    assert case["rank_chain"] == [rank(w)[0] for w in words]
    assert len({rank(w)[0] for w in words[:-1]}) == 1
    left = [sig(tuple(reversed(words[0])))]
    for d in branches:
        assert left[-1] & 15 == 15*d
        left.extend(left_block(left[-1])[1:])
    assert case["complete_left_rows_hex"] == [hex(x) for x in left]
    assert left[::4] == [sig(tuple(reversed(w))) for w in words]
    pair = case["paired_control"]
    if pair is not None:
        assert pair["singleton_origin"] is False and pair["infinite_center_compatibility"] is False
        N = 4*len(branches)
        assert pair["center_matches_through"] == N
        seed = pair["right_seed"]
        right = [int(z, 16) for z in pair["right_rows_hex"]]
        assert len(right) == N+1
        verify_right(right, seed)
        assert [z & 1 for z in right[:-1:4]] == branches
        offset = pair["initial_low_position"]
        width = -offset
        full = [int(z, 16) for z in pair["full_rows_hex"]]
        initial = sum((left[0] >> i & 1) << (width-1-i) for i in range(width)) | (seed << (width+1))
        assert full[0] == initial and len(full) == N+1 and initial != 1
        for t, z in enumerate(full[:-1]):
            physical = [0, 0]+cells(z, max(1, z.bit_length()))+[0, 0]
            updated = integer([TABLE[4*physical[i]+2*physical[i+1]+physical[i+2]]
                               for i in range(len(physical)-2)])
            assert full[t+1] == updated
        assert all((z >> (width+t) & 1) == DRIVE[t % 4] for t, z in enumerate(full))
    elif branches == [0, 1, 0]:
        assert pair is None
    return {"branches": branches, "left_rows": len(left), "paired_seed": pair and pair["right_seed"]}


def check_claims(data):
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert data["all_finite_left_mortality_proved"] is False
    for result in data["flat_composition_attempts"]:
        for case in result["cases"]:
            if case["empty"] is None:
                assert case["computation_complete"] is False and result["computation_complete"] is False
                assert result["all_branch_cases_empty"] is False
                assert case["reached_states"] == case["state_cap"] == 250000
            elif case["empty"] is False:
                check_flat(case)
                assert result["all_branch_cases_empty"] is False
            else:
                raise AssertionError("unexpected unverified emptiness claim")


def check_guard(data):
    assert data["drive"] == list(DRIVE) and data["all_onset_exclusion_proved"] is False
    assert data["physical_pins"] == {"1": 0, "2": 0, "3": 1}
    assert len(data["guard_cases"]) == 16
    for x, case in enumerate(data["guard_cases"]):
        rows = left_block(x)
        assert case == {"input": x, "rows_hex": [hex(z) for z in rows],
                        "trace": [z & 1 for z in rows[:4]], "accepted": x in (0, 15)}
        assert (tuple(z & 1 for z in rows[:4]) == (x & 1, 0, 0, 1)) == (x in (0, 15))
    totals, statistics = [], {"phi_drops": 0, "flat_positive_phi_position_drops": 0, "zero_phi_steps": 0}
    factor_list = tuple(f for f in product(range(3), repeat=3) if f != (0, 0, 0))
    factor_increases, factor_decreases, two = [0]*26, [0]*26, 0
    flat_counts = {str(a): [0, 0, 0] for a in (1, 2)}
    flat_two_counts = {str(a): [0, 0, 0] for a in (1, 2)}
    flat_two_pairs = {}
    for n in range(11):
        words = [()] if n == 0 else ((a,)+rest for a in (1, 2) for rest in product(range(3), repeat=n-1))
        tested, accepted, changes = 0, 0, {}
        for w in words:
            tested += 1
            value = sig(w)
            step = dual(tuple(reversed(w)))
            assert (step is not None) == (value & 15 in (0, 15))
            following = macro(w)
            assert (following is not None) == (step is not None)
            if following is None:
                continue
            assert following == tuple(reversed(step[1]))
            rows = left_block(value)
            assert sig(following) == rows[-1]
            accepted += 1
            delta = len(following)-n
            changes[str(delta)] = changes.get(str(delta), 0)+1
            assert delta == (2 if n else 1)
            r, s = rank(tuple(reversed(w))), rank(tuple(reversed(following)))
            if r[0]:
                assert s[0] < r[0]
                statistics["phi_drops"] += 1
            else:
                assert s == r == (0, 0)
                statistics["zero_phi_steps"] += 1
                if w:
                    for a in (1, 2):
                        diff = following.count(a)-w.count(a)
                        flat_counts[str(a)][1+(diff > 0)-(diff < 0)] += 1
            if macro(following) is not None:
                two += 1
                if r[0] == 0 and w:
                    pair = str(sig(w) & 1)+str(sig(following) & 1)
                    flat_two_pairs[pair] = flat_two_pairs.get(pair, 0)+1
                    for a in (1, 2):
                        diff = following.count(a)-w.count(a)
                        flat_two_counts[str(a)][1+(diff > 0)-(diff < 0)] += 1
                u, v = tuple(reversed(w))+(0, 0), tuple(reversed(following))+(0, 0)
                for i, f in enumerate(factor_list):
                    a = sum(u[j:j+3] == f for j in range(len(u)-2))
                    b = sum(v[j:j+3] == f for j in range(len(v)-2))
                    factor_increases[i] += b > a
                    factor_decreases[i] += b < a
        totals.append({"length": n, "tested": tested, "accepted": accepted, "length_changes": changes})
    assert data["normalized_length_census"] == totals
    assert data["rank_statistics"] == statistics and data["position_drop_trajectory"] is None
    probe = data["factor_rank_probe"]
    assert probe["two_macro_transitions"] == two == 1000
    assert probe["increase_counts"] == factor_increases and probe["decrease_counts"] == factor_decreases
    words = check_trajectory(probe["dominance_witness"]["trajectory"])
    a, b = probe["dominance_witness"]["before"], probe["dominance_witness"]["after"]
    def counts(w):
        u = tuple(reversed(w))+(0, 0)
        return [sum(u[j:j+3] == f for j in range(len(u)-2)) for f in factor_list]
    assert a == counts(words[0]) and b == counts(words[1]) and all(y >= x for x, y in zip(a, b))
    check_trajectory(probe["longest_census_trajectory"])
    check_trajectory(data["first_growth_trajectory"])
    for case in data["length_growth_family_controls"]:
        words = check_trajectory(case["trajectory"])
        assert words[0] == (1,)+(0,)*(4*case["n"]+3)
        assert len(words[1]) == len(words[0])+2
    flat = data["flat_letter_count_probe"]
    assert flat["bounded_length"] == 10 and flat["used_as_universal_rank_proof"] is False
    assert flat["decrease_equal_increase"] == flat_counts
    for a, case in flat["increase_witnesses"].items():
        w, v, *_ = check_trajectory(case)
        assert rank(tuple(reversed(w)))[0] == 0 and v.count(int(a)) > w.count(int(a))
    flat_two = data["flat_two_macro_count_probe"]
    assert flat_two["bounded_length"] == 10 and flat_two["used_as_universal_rank_proof"] is False
    assert flat_two["decrease_equal_increase"] == flat_two_counts and flat_two["branch_pairs"] == flat_two_pairs
    for a, case in flat_two["increase_witnesses"].items():
        w, v, *_ = check_trajectory(case)
        assert case["successful_macros"] >= 2 and rank(tuple(reversed(w)))[0] == 0
        assert v.count(int(a)) > w.count(int(a))
    for a, case in flat_two["flat_changed_branch"].items():
        w, v, *_ = check_trajectory(case)
        assert case["successful_macros"] >= 2 and rank(tuple(reversed(w)))[0] == 0
        assert v.count(int(a)) == w.count(int(a)) and sig(w) & 1 != sig(v) & 1
    return {"normalized_words": sum(x["tested"] for x in totals), "accepted_macros": sum(x["accepted"] for x in totals),
            "rank_statistics": statistics, "flat_letter_counts": flat_counts}


def check_free_zero(cert):
    assert cert["free_Phi_zero_invariance_claimed"] is True
    initial = (0, 0, 0, 0, 0)
    assert cert["initial"] == list(initial)
    saved = {tuple(s) for s in cert["states"]}
    assert len(saved) == len(cert["states"]) == 14 and initial in saved
    queue, reached, edges = deque([initial]), {initial}, 0
    while queue:
        s = queue.popleft()
        carry = s[0]
        for a in range(3):
            if tuple(reversed(s[1:3]+(a,))) in BAD:
                continue
            b = ((0, 0, 1), (2, 2, 2))[carry][a]
            assert tuple(reversed(s[3:5]+(b,))) not in BAD
            target = (carry ^ int(a != 0), s[2], a, s[4], b)
            assert target in saved
            edges += 1
            if target not in reached:
                reached.add(target)
                queue.append(target)
        for c in (0, 1):
            b = 2 if carry else c
            assert tuple(reversed(s[3:5]+(b,))) not in BAD
    assert saved == reached
    return {"reachable_states": len(reached), "valid_input_edges": edges, "boundary_appends": 2*len(reached)}


def main():
    data = json.loads((HERE / "left_rank.json").read_text())
    guard = json.loads((HERE / "left_guard.json").read_text())
    for source in (data, guard):
        for name, expected in source["source_sha256"].items():
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    assert data["bad_factors"] == [list(f) for f in sorted(BAD)] and data["nonincrease_certificate_found"] is True
    for a, q in product(range(3), range(16)):
        out, section = INV[a, q]
        let, back = a, 0
        for j in range(4):
            bit = out >> j & 1
            back |= (bit ^ int(let != 0)) << j
            let = 2 if bit else int(let == 2)
        assert back == q and let == section
    for q in range(16):
        tail, accepted = (), True
        for i, c in enumerate(DRIVE):
            carry = q >> i & 1
            parity = carry ^ (sum(a != 0 for a in tail) & 1)
            if i and parity != (0, 0, 1)[i-1]:
                accepted = False
                break
            output = []
            for a in tail:
                output.append(2 if carry else int(a == 2))
                carry ^= int(a != 0)
            tail = tuple(output)+(2 if carry else c,)
        assert accepted == (q in (0, 15))
        if accepted:
            assert tail == (2*(q & 1), 0, 0, 2)
    models = {(c["first"], c["second"]): check_potential(c) for c in data["pair_certificates"]}
    assert set(models) == set(product(range(2), repeat=2))
    strict_states = [check_strict(c, models[c["first_branch"], 0]) for c in data["positive_flat_certificates"]]
    assert len(strict_states) == 2 and {c["first_branch"] for c in data["positive_flat_certificates"]} == {0, 1}
    census = check_guard(guard)
    free_zero = check_free_zero(guard["free_zero_invariant"])
    origins = [check_origin(c) for c in guard["origin_controls"]]
    assert all(rank(tuple(reversed(w)))[0] == 0 for c in guard["origin_controls"]
               for w in c["actual_origin_cores"]+c["driven_left_cores"])
    controls = [check_flat(c) for c in data["flat_change_cases"]]
    assert [c["paired_seed"] for c in controls] == [None, 14, 17, 9]
    check_claims(data)
    negatives = []
    def negative(name, checker, bad):
        reject(checker, bad)
        negatives.append(name)
    bad = copy.deepcopy(guard)
    bad["physical_pins"]["2"] = 1
    negative("discarded phase-two left pin", check_guard, bad)
    bad = copy.deepcopy(guard["length_growth_family_controls"][0]["trajectory"])
    bad["words"][1] = bad["words"][1][:-1]
    negative("finite boundary flush truncated", check_trajectory, bad)
    bad = copy.deepcopy(data["pair_certificates"][0])
    bad["potential"][1][1] = -20
    negative("altered all-edge potential", check_potential, bad)
    bad = copy.deepcopy(data["pair_certificates"][0])
    bad["potential"][1][1] = 1
    negative("prefix dominance replaced by positive potential", check_potential, bad)
    bad = copy.deepcopy(data["positive_flat_certificates"][0])
    bad["reachable_augmented_states"].pop()
    negative("missing reachable strictness state", lambda c: check_strict(c, models[0, 0]), bad)
    bad = copy.deepcopy(data["pair_certificates"][0])
    bad["max_rank_difference"] = -1
    negative("zero terminal padding relabeled strict", check_potential, bad)
    bad = copy.deepcopy(guard["origin_controls"][0])
    bad["complete_singleton_history_hex"][2] = "0x0"
    negative("changed full singleton history", check_origin, bad)
    bad = copy.deepcopy(guard["origin_controls"][0])
    bad["driven_right_rows_hex"][1] = hex(int(bad["driven_right_rows_hex"][1], 16) & 15)
    negative("complete legally evolving right tail truncated", check_origin, bad)
    bad = copy.deepcopy(guard["origin_controls"][0])
    bad["driven_left_rows_hex"][1] = "0x0"
    negative("complete left row truncated", check_origin, bad)
    bad = copy.deepcopy(guard["origin_controls"][0])
    bad["origin_defects"] = [0]*len(bad["origin_defects"])
    negative("origin-prefix defects suppressed", check_origin, bad)
    bad = copy.deepcopy(data["flat_change_cases"][1])
    bad["paired_control"]["singleton_origin"] = True
    negative("finite flat control promoted to singleton origin", check_flat, bad)
    bad = copy.deepcopy(data["flat_change_cases"][1])
    bad["paired_control"]["infinite_center_compatibility"] = True
    negative("finite flat control promoted to infinite compatibility", check_flat, bad)
    bad = copy.deepcopy(data)
    bad["all_finite_left_mortality_proved"] = True
    negative("Phi-zero entry promoted to mortality", check_claims, bad)
    bad = copy.deepcopy(data)
    bad["flat_composition_attempts"][-1]["cases"][-1]["empty"] = True
    negative("250000-state cap promoted to emptiness", check_claims, bad)
    bad = copy.deepcopy(guard["free_zero_invariant"])
    bad["states"].pop()
    negative("missing free-step invariant state", check_free_zero, bad)
    sources = [HERE / name for name in ("left_guard.py", "left_rank.py", "verify_left_rank.py", "verify_coverage.py",
               "verify_origin_defects.py", "origin_defects.py", "finite_bridge.py", "PREREGISTRATION.md", "RESULTS.md")]
    sources += [ROOT / "experiments/rule30" / name for name in ("period3_active_core.py", "period3_signature.py",
                "period3_011_zero_tail_dual.py", "tp3-image-rank/RESULTS-CORE-DUALITY.md")]
    receipt = {"verified": True, "carry_local_cases": 48, "left_guard_cones": 16,
               "potential_states": 4*2308, "potential_edges": 4*2308*3,
               "strictness_augmented_states": strict_states, "finite_census": census,
               "free_step_zero_invariant": free_zero,
               "canonical_singleton_free_Phi_zero_invariance_proved": True,
               "strict_Phi_rank_positive_on_canonical_singleton_orbits": False,
               "complete_origin_controls": origins, "flat_change_controls": controls,
               "Phi_positive_strict_descent_proved": True, "all_finite_core_Phi_zero_entry_proved": True,
               "all_onset_necessary_Phi_zero_entry_proved": True, "all_finite_left_mortality_proved": False,
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                                   for name in ("left_guard.json", "left_rank.json")}}
    (HERE / "left_rank_verification.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "potential_states", "potential_edges", "finite_census",
                      "strictness_augmented_states", "complete_origin_controls", "flat_change_controls",
                      "negative_controls_rejected", "all_onset_exclusion_proved")}))


if __name__ == "__main__":
    main()
