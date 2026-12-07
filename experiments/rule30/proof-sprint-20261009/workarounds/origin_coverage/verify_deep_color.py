from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from verify_coverage import TABLE, reject
from verify_free_origin_image import check_controls, machine
from verify_left_rank import forward, sig, left_step, dual

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def theorem(data):
    assert data["zero_images"] == [forward(a, 0) for a in range(3)] == [0, 1, 3]
    high = [[a, 1 ^ int(a != 0), 2] for a in range(3)]
    flush = []
    for state in (2, 1, 0):
        flush.append([state, 0, int(state != 0), int(state == 2)])
    assert data["highest_bit_transitions"] == high and data["zero_flush"] == flush
    assert flush == [[2, 0, 1, 1], [1, 0, 1, 0], [0, 0, 0, 0]]
    assert data["signature_width_formula"] == [[1, 2, -1], [2, 2, 0]]
    assert TABLE[0] == 0 and TABLE[1] == 1
    assert data["positive_physical_width_increment"] == 1
    assert data["guarded_macro_width_increment"] == 4
    assert data["singleton_absolute_width"] == "t for every t>=1"
    assert data["onset_color_by_parity"] == [[1, 1], [0, 2]]
    assert data["width_identity_all_lengths_proved_by_carry_flush"] is True
    assert data["macro_deep_color_invariance_proved_by_width"] is True


def controls(data):
    original = {"origin_controls": data["canonical_origin_controls"], "prior_word_classifications": []}
    count = check_controls(original, machine())
    for c in data["canonical_origin_controls"]:
        words = c["canonical_cores"]
        assert c["center_history"][0] == 1
        for t, w in enumerate(words[1:], 1):
            assert sig(w).bit_length() == t
            assert w[0] == (1 if t & 1 else 2) and len(w) == (t + 1) // 2
    for c in data["dual_color_controls"]:
        u, v = tuple(c["dual"]), tuple(c["following"])
        assert dual(u)[1] == v and u[-1] == v[-1] == c["color"]
        h = sig(tuple(reversed(u))).bit_length()
        assert h == 2 * len(u) - int(c["color"] == 1)
        assert sig(tuple(reversed(v))).bit_length() == h + 4
    return count


def scope(data):
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert data["free_histories_are_actual_singleton_histories"] is False


def main():
    data = json.loads((HERE / "deep_color.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    theorem(data)
    count = controls(data)
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    bad = copy.deepcopy(data)
    bad["highest_bit_transitions"][0][2] = 1
    bad_case("highest-bit generator reset altered", bad, theorem)
    bad = copy.deepcopy(data)
    bad["zero_flush"][0][2] = 0
    bad_case("outer carry flush loses first new bit", bad, theorem)
    bad = copy.deepcopy(data)
    bad["signature_width_formula"][0][2] = 0
    bad_case("odd deep-color width changed", bad, theorem)
    bad = copy.deepcopy(data)
    bad["onset_color_by_parity"].reverse()
    bad_case("onset parity reversed", bad, theorem)
    bad = copy.deepcopy(data)
    bad["dual_color_controls"][0]["color"] = 3
    bad_case("accepted macro color changed", bad, controls)
    bad = copy.deepcopy(data)
    bad["canonical_origin_controls"][0]["complete_H_T_hex"][1] = "0x0"
    bad_case("width proof drops full singleton origin", bad, controls)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("invariant parity promoted to singleton exclusion", bad, scope)
    sources = (Path(__file__), HERE / "verify_free_origin_image.py", HERE / "verify_left_rank.py",
               HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "signature_width_all_lengths_proved": True,
               "macro_deep_color_invariance_proved": True, "all_onset_color_by_parity_proved": True,
               "canonical_origin_core_controls": count, "finite_dual_color_controls": len(data["dual_color_controls"]),
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"deep_color.json": hashlib.sha256((HERE / "deep_color.json").read_bytes()).hexdigest()}}
    (HERE / "deep_color_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "signature_width_all_lengths_proved",
                                            "macro_deep_color_invariance_proved", "canonical_origin_core_controls",
                                            "finite_dual_color_controls", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
