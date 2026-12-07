"""One fixed actual N8 whole-block-pruning counterexample and exact cycle."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_norm_collection import H, local_H, raw_a


def verify() -> dict:
    root = Path(__file__).resolve().parents[2]
    saved_path = Path(__file__).with_name("p3-dyadic-norm-collection.json")
    saved = json.loads(saved_path.read_text())
    actual = saved["actual"]["input"]
    assert saved["status"] == "PASS" and actual == 25712
    # Established B4(0), supplied as the input to this new deletion test.
    b4 = 100
    candidate = b4
    candidate_steps = [candidate]
    for _ in range(4):
        boolean = candidate ^ ((candidate << 1) | (candidate << 2))
        candidate = raw_a(candidate, 18)
        assert candidate == boolean
        candidate_steps.append(candidate)
    assert candidate == 25636

    left, right = actual, candidate
    history = []
    for time in range(7):
        history.append({"H_steps": time, "actual": left, "replacement": right,
                        "xor_difference": left ^ right})
        assert H(left) == local_H(left) and H(right) == local_H(right)
        left, right = H(left), H(right)
    assert history[2]["replacement"] == actual
    readouts = {
        "n13": {"H_steps": 5, "bit": 1,
                 "actual": (history[5]["actual"] >> 1) & 1,
                 "replacement": (history[5]["replacement"] >> 1) & 1},
        "n14": {"H_steps": 6, "bit": 0,
                 "actual": history[6]["actual"] & 1,
                 "replacement": history[6]["replacement"] & 1},
    }
    assert readouts["n13"]["actual"] == 1 and readouts["n13"]["replacement"] == 0
    assert readouts["n14"]["actual"] == 0 and readouts["n14"]["replacement"] == 1

    cycle = [28468, 25715, 28519, 25646]
    assert history[3]["actual"] == cycle[0] and len(set(cycle)) == 4
    for i, state in enumerate(cycle):
        assert H(state) == local_H(state) == cycle[(i + 1) % 4]
        assert state ^ cycle[(i + 2) % 4] == (83 if i % 2 == 0 else 93)
    # A concrete permanently absent reset: all higher bits are common,
    # common bit7 stays0, so the highest initial difference at bit6 persists.
    assert (actual ^ candidate).bit_length() - 1 == 6
    assert all(((row["actual"] >> 7) & 1) == 0 for row in history)
    assert all(((state >> 7) & 1) == 0 for state in cycle)
    # Exact two-bit joint reset.  Bits2,3,4 are fixed010; bit5 is the
    # only further input that can affect the low2 outputs after2 steps.
    joint_reset_controls = 0
    for high_bit in (0, 1):
        outputs = []
        for lower in range(4):
            source = 8 + lower + (high_bit << 5)
            result = local_H(local_H(source))
            assert result == H(H(source))
            assert result & 3 == high_bit << 1
            outputs.append(result)
            joint_reset_controls += 1
        assert len(set(outputs)) == 1
    sources = [Path(__file__).resolve(), saved_path,
               Path(__file__).with_name("p3_dyadic_norm_collection.py"),
               root / "docs/rule30/RESULTS-p3-actual-norm-block-pruning.md",
               root / "docs/rule30/RESULTS-p3-actual-b-query.md"]
    return {"status": "PASS", "fixed_case": {"N": 8, "m": 4},
            "scope": "Both actual marked observations fail after whole-left-block deletion; no general algorithm lower bound",
            "candidate_A_steps": candidate_steps, "H_history": history,
            "actual_marked_readouts": readouts,
            "complete_cycle": cycle, "cycle_entry_time_actual": 3,
            "all_time_phase_identity": "H^t(replacement)=H^(t-2)(actual), every t>=2",
            "permanent_error": "For t>=5 the XOR difference alternates83,93; the four exact cycle edges prove this",
            "permanent_absent_reset": {"highest_initial_difference": 6,
                                       "common_driver_bit": 7,
                                       "common_driver_value_for_all_time": 0,
                                       "consequence": "delta6(t+1)=(1+x7(t))*delta6(t)=delta6(t)=1"},
            "two_bit_joint_reset": {
                "all_tail_identity": "H^2(8+a+32z) is independent of a in{0,1,2,3}, for every z in Z_2",
                "shifted_guard": "Agreement above j+1 and common bits(j+2,j+3,j+4)=010 imply agreement at all indices>=j after2 H steps",
                "complete_local_controls": joint_reset_controls,
                "scope": "Sufficient simultaneous reset, not a necessary sequential reset condition"},
            "modified_evaluation_is_another_singleton_trajectory": False,
            "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in sources}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-actual-norm-block-pruning.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "both_marked_readouts_reject_deletion": True,
                      "exact_cycle_edges": len(result["complete_cycle"])}))
