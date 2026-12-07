"""Exact Gamma powers and one rejected sparse return family.

Complete finite transducer certificates establish Gamma A=A Gamma and
Gamma^2=4 A^-1.  A separate literal Rule30 row computation checks the
candidate's wrong singleton bit at n=6.  No old return census is rerun.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


PERMS = ((0, 3, 2, 1), (1, 2, 3, 0), (3, 2, 1, 0))


def following(d):
    return 0 if d == 0 else 1 if d == 1 else 2


def gamma_step(previous, current):
    return (previous >> 1) + 2 * ((current & 1) ^ int(previous != 0))


def inverse_digit(previous, current):
    return ((-current) if previous == 0 else current - 1 if previous == 1
            else 3 - current) % 4


def gamma(row):
    previous, out = 0, []
    for d in row:
        out.append(gamma_step(previous, d))
        previous = d
    return out


def forward(row, initial):
    state, out = initial, []
    for d in row:
        e = PERMS[state][d]
        out.append(e)
        state = following(e)
    return out


def inverse_a(row):
    previous, out = 0, []
    for d in row:
        out.append(inverse_digit(previous, d))
        previous = d
    return out


def word(row, text):
    out = list(row)
    for letter in text:
        out = inverse_a(out) if letter == "a" else forward(out, "ABC".index(letter))
    return out


def paired_certificate(kind):
    initial = (0, 0, 0, 0)
    states, seen, rows = [initial], {initial: 0}, []
    for state in states:
        edges = []
        for d in range(4):
            if kind == "Gamma^2=4a":
                previous, gamma_previous, a_previous, delayed = state
                middle = gamma_step(previous, d)
                left = gamma_step(gamma_previous, middle)
                right = delayed
                nxt = d, middle, d, inverse_digit(a_previous, d)
            elif kind == "Gamma A=A Gamma":
                a_left, gamma_previous, raw_previous, a_right = state
                middle = PERMS[a_left][d]
                left = gamma_step(gamma_previous, middle)
                encoded = gamma_step(raw_previous, d)
                right = PERMS[a_right][encoded]
                nxt = following(middle), middle, d, following(right)
            else:
                raise ValueError(kind)
            assert left == right
            if nxt not in seen:
                assert len(states) < 256, "Finite certificate state cap reached"
                seen[nxt] = len(states)
                states.append(nxt)
            edges.append({"input": d, "output": left, "next": seen[nxt]})
        rows.append({"state": list(state), "edges": edges})
    return {"identity": kind, "initial": 0, "states": rows,
            "complete_states": len(rows), "complete_edges": 4 * len(rows)}


def original_a(x):
    return x ^ ((x << 1) | (x << 2))


def original_b(x):
    return original_a(x) ^ 1


def original_c(x):
    return original_a(x) ^ (3 - 2 * (x & 1))


def h(x):
    return (x >> 2) ^ ((x >> 1) | x)


def literal_rule30_center(n):
    # An independent row representation and the literal rule-number table.
    row, centers = {0: 1}, [1]
    for t in range(1, n + 1):
        nxt = {}
        for j in range(-t, t + 1):
            neighborhood = (4 * row.get(j - 1, 0) + 2 * row.get(j, 0)
                            + row.get(j + 1, 0))
            nxt[j] = (30 >> neighborhood) & 1
        row = nxt
        centers.append(row[0])
    return centers, [row[j] for j in range(-n, n + 1)]


def verify():
    certificates = [paired_certificate(kind) for kind in ("Gamma^2=4a", "Gamma A=A Gamma")]
    assert PERMS[0][0] == 0 and following(0) == 0  # A commutes with prefixing digit0.
    for previous in range(4):
        for d in range(4):
            assert PERMS[following(previous)][inverse_digit(previous, d)] == d

    # Positive all-r theorem follows by commuting 4-prefixing with a;
    # these are small directed implementation controls only.
    power_controls = []
    for value in (0, 1, 3, 4, 19, 97):
        row = [(value >> (2 * j)) & 3 for j in range(6)]
        for r in range(4):
            left, right = list(row), list(row)
            for _ in range(2 * r):
                left = gamma(left)
            for _ in range(r):
                right = inverse_a(right)
            right = ([0] * r + right)[:len(row)]
            assert left == right
            power_controls.append({"input": row, "r": r, "output": left})

    root, return_letters = 0, []
    for _ in range(4):
        root = PERMS[1][root]
        return_letters.append("ABC"[following(root)])
    assert root == 0 and "".join(return_letters) == "BCCA"
    return_controls = []
    for value in (0, 1, 3, 4, 19, 97):
        row = [(value >> (2 * j)) & 3 for j in range(6)]
        # D2=a W A, so Gamma^2 D2=B^4 Gamma^2 exactly.
        left = gamma(gamma(word(row, "aBCCAA")))
        right = word(gamma(gamma(row)), "BBBB")
        assert left == right
        assert word(row, "AaBCCAAa") == word(row, "BCCA")
        return_controls.append({"input": row, "embedding_output": left})

    original_orbit, x = [0], 0
    for _ in range(4):
        x = original_b(x)
        original_orbit.append(x)
    assert original_orbit == [0, 1, 6, 27, 100]
    # Sparse candidate E2=C A^3. Gamma0^2=4 A0^-2; cancel the final two As.
    c_zero = original_c(0)
    preimage = original_a(c_zero)
    sparse_zero = original_a(original_a(preimage))
    assert (c_zero, preimage, sparse_zero) == (3, 13, 221)
    wrong_original = 4 * preimage
    assert wrong_original == 52 and wrong_original != x
    actual_h, proposed_h = [x], [wrong_original]
    for _ in range(2):
        actual_h.append(h(actual_h[-1]))
        proposed_h.append(h(proposed_h[-1]))
    centers, final_row = literal_rule30_center(6)
    assert centers[-1] == (actual_h[-1] & 1) == 0
    assert proposed_h[-1] & 1 == 1
    # Coordinate warning: itinerary aB maps zero to the whole ray1^infinity.
    assert PERMS[1][0] == 1 and following(1) == 1

    here = Path(__file__).resolve()
    root_path = here.parents[2]
    dependencies = (here, root_path / "docs/rule30/RESULTS-p3-gamma-power-returns.md",
                    here.with_name("p3_itinerary_return_classes.py"),
                    here.with_name("p3_actual_b_query.py"),
                    here.with_name("p3_local_branch_transport.py"))
    return {"status": "PASS", "complete_transducer_certificates": certificates,
            "directed_gamma_power_controls": power_controls,
            "B_fourth_return": {"root_return": root, "word": "".join(return_letters),
                                "correct_D2": "aBCCAA", "controls": return_controls},
            "sparse_return_counterexample": {
                "candidate": "Gamma^k composed with E_k = B^(2^k) composed with Gamma^k; E_k is chronological C A^(2^k-1)",
                "embedding_depth": 2, "input": 0, "original_B_orbit": original_orbit,
                "sparse_E2_original_value": sparse_zero,
                "actual_original_value": x, "proposed_original_value": wrong_original,
                "actual_H_prefix": actual_h, "proposed_H_prefix": proposed_h,
                "singleton_query": {"n": 6, "B_exponent": 4, "digit_position": 2,
                                    "bit": 0, "actual": 0, "candidate": 1},
                "independent_rule30_centers": centers, "independent_final_row": final_row},
            "coordinate_warning": "aB is a low-bit flip before Phi, but sends itinerary0 to1^infinity",
            "scope": "Exact all-r Gamma powers; sparse return ansatz refuted on actual singleton query. No fast powering or P3 lower bound proved.",
            "source_sha256": {str(path.relative_to(root_path)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in dependencies}}


if __name__ == "__main__":
    result = verify()
    target = Path(__file__).with_name("p3-gamma-power-returns.json")
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "complete_states": [c["complete_states"]
                     for c in result["complete_transducer_certificates"]],
                     "marked_counterexample_n": 6, "artifact": str(target)}))
