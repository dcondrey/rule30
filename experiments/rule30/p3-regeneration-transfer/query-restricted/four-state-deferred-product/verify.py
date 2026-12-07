"""Test the four-state deferred-product transport on singleton contexts only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path("/Volumes/A/researchpapers/13-rule30")
HERE = ROOT / "experiments/rule30/p3-regeneration-transfer/query-restricted/four-state-deferred-product"


def truth(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def step(row: set[int], rule: int) -> set[int]:
    if not row:
        return set()
    return {j for j in range(min(row) - 1, max(row) + 2)
            if truth(rule, int(j - 1 in row), int(j in row), int(j + 1 in row))}


def main() -> None:
    HERE.mkdir(exist_ok=True)
    spec_path = HERE / "first_transport_spec.md"
    preregistration = (spec_path if spec_path.exists() else Path("/tmp/p3_attempt.md")).read_text()
    assert "FIRST UNCERTAIN CHILD-TRANSPORT INFERENCE" in preregistration
    HERE.joinpath("first_transport_spec.md").write_text(preregistration)
    rows = [{0}]
    for _ in range(1024):
        rows.append(step(rows[-1], 30))

    def defect(a: int, m: int, j: int) -> int:
        assert m > 0 and m & (m - 1) == 0
        return int(j in rows[a + m]) ^ int(j - m in rows[a]) ^ int(j in rows[a]) ^ int(j + m in rows[a])

    contexts = None
    for n in (64, 128, 256, 512, 1024):
        for m in (16, 32, 64):
            if m >= n // 2:
                continue
            by_phase = {}
            for a in range(n // 2, n - m + 1, m):
                e, u, v = (defect(a, m, j) for j in (0, -m, m))
                q, r = u * v, u ^ v
                phase = a % (2 * m)
                profile = e, q, r
                bucket = by_phase.setdefault(phase, {})
                bucket.setdefault(profile, {"root_clock": n, "start": a, "width": m, "site": 0,
                                            "phase_modulus": 2 * m, "phase": phase,
                                            "E": e, "U": u, "V": v, "Q": q, "outer_xor": r,
                                            "state": e + 2 * q})
                if len(bucket) >= 5:
                    contexts = list(bucket.values())[:5]
                    break
            if contexts is not None:
                break
        if contexts is not None:
            break
    assert contexts is not None, "No five-profile kill was established in the tested source range"
    collision = None
    for left in contexts:
        for right in contexts:
            if left["state"] == right["state"] and left["outer_xor"] != right["outer_xor"]:
                collision = left, right
                break
        if collision:
            break
    assert collision is not None
    for alleged_output in (0, 1):
        assert any(alleged_output != c["outer_xor"] for c in collision)
    verified_rows = {}
    for context in contexts:
        a, m = context["start"], context["width"]
        linear = rows[a]
        for _ in range(m):
            linear = step(linear, 150)
        for j, label in ((0, "E"), (-m, "U"), (m, "V")):
            assert context[label] == int(j in rows[a + m]) ^ int(j in linear)
        assert (0, context["width"]) == (context["site"], m)
        late = defect(a + m, m, 0)
        parent = defect(a, 2 * m, 0)
        linear_bit = int(-2 * m in rows[a]) ^ int(0 in rows[a]) ^ int(2 * m in rows[a])
        assert parent == context["outer_xor"] ^ context["E"] ^ late
        assert int(0 in rows[a + 2 * m]) == linear_bit ^ parent
        context["late_correction"] = late
        context["parent_defect"] = parent
        context["selected_parent_clock"] = a + 2 * m
        context["physical_parent_center"] = int(0 in rows[a + 2 * m])
        context["predicted_center_if_G_zero"] = linear_bit ^ context["E"] ^ late
        context["predicted_center_if_G_one"] = linear_bit ^ context["E"] ^ late ^ 1
        start = duration = context["root_clock"] // 2
        path = []
        while duration > 2 * m:
            half = duration // 2
            if a < start + half:
                path.append("unshifted early")
            else:
                start += half
                path.append("late")
            duration = half
        assert start == a and duration == 2 * m
        context["bottleneck_parent_path"] = path
        for t in (a, a + m, a + 2 * m):
            verified_rows[str(t)] = sorted(rows[t])
    n, m, phase = contexts[0]["root_clock"], contexts[0]["width"], contexts[0]["phase"]
    assert all((c["root_clock"], c["width"], c["phase"], c["site"]) == (n, m, phase, 0)
               for c in contexts)
    assert len({(c["E"], c["Q"], c["outer_xor"]) for c in contexts}) == 5
    for context in contexts:
        a = context["start"]
        assert n // 2 <= a <= n - m and a % m == 0
        assert (n // 2) & (n // 2 - 1) == 0
    result = {"status": "KILL", "perspective": "1. FOUR-STATE",
              "class": "Four-state encodings retaining E and Q and answering outer XOR from n,m,j,phase and state, without additional records or an absolute-clock oracle",
              "root_clock": n, "width": m, "phase": phase, "actual_context_profiles": contexts,
              "same_state_transport_collision": collision, "complete_witness_rows": verified_rows,
              "proof": "Five distinct required (E,Q,U XOR V) profiles at one root/level/site/phase require at least five states. Any four-state recoding merges incompatible actual contexts.",
              "source_method": "Singleton Rule 30 truth-table evolution; defect values independently cross-checked with Rule 150 truth-table evolution",
              "scope_limit": "Does not exclude absolute-clock-dependent transport, richer/nonlocal consumers, or all sublinear singleton algorithms",
              "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    HERE.joinpath("blocking_witnesses.json").write_text(json.dumps(result, indent=2) + "\n")
    left, right = collision
    kill = f"""KILL — perspective 1: four-state deferred outer-product class

First rule tested: G_m((E,Q),a mod 2m)=U XOR V, with E=D(a,m,0), U=D(a,m,-m), V=D(a,m,m), Q=U*V. This is the early-outer child contribution in D(a,2m,0)=U+E+V+D(a+m,m,0). State 3 stores the compressed product and cancels both outer corrections when Q=1; it does not initialize their leaves.

Actual singleton witness, same DYADIC ROOT n={n}, same width m={m}, same site j=0, same phase a mod {2*m}={phase}:
  a={left['start']}: (E,U,V)=({left['E']},{left['U']},{left['V']}), state={left['state']}, Q={left['Q']}, required outer XOR={left['outer_xor']}.
  a={right['start']}: (E,U,V)=({right['E']},{right['U']},{right['V']}), state={right['state']}, Q={right['Q']}, required outer XOR={right['outer_xor']}.
The proposed first transport is not a function of its stated inputs. Backtrack immediately; no remaining consumer is implemented.

Selected physical parent centers are independently checked at clocks {left['selected_parent_clock']} and {right['selected_parent_clock']}: {left['physical_parent_center']} and {right['physical_parent_center']}. Choosing G=0 predicts {left['predicted_center_if_G_zero']}/{right['predicted_center_if_G_zero']}; choosing G=1 predicts {left['predicted_center_if_G_one']}/{right['predicted_center_if_G_one']}. Either choice makes a selected singleton center wrong when the other terms are exact.

ANY four-state recoding in this precisely stated class also fails: the receipt retains five actual contexts with distinct (E,Q,U XOR V) at this identical root, level, site and phase. Preserving E/Q and answering outer XOR requires five distinguishable states. Arbitrary nonlinear recoding cannot evade this pigeonhole witness.

All contexts lie in the central temporal subdivisions of the actual bottleneck D(n/2,n/2,0); their starts are aligned multiples of m within [n/2,n-m]. Complete source rows and independent original-truth-table Rule 150 checks certify their defects. Reference rows are verifier data, never inputs to a purported fast constructor.

State size was two payload bits plus O(log n) metadata. Parent-side Q=1 cancellation occurs before outer leaf initialization, but the first child rule fails. Thus no all-n correctness, fewer-than-n/2 descriptor bound or total o(n) result is claimed.

Scope: this kills the defined compressed-product four-state architecture, not every four-state algorithm. Exact absolute-clock transport, other summaries, and richer/nonlocal consumers are outside this witness.

Durable witness: {HERE / 'blocking_witnesses.json'}
"""
    Path("/tmp/p3_attempt.md").write_text(kill)
    HERE.joinpath("attempt.md").write_text(kill)
    HERE.joinpath("verify.py").write_bytes(Path(__file__).read_bytes())
    print(json.dumps({"status": "KILL", "root_clock": n, "width": m, "phase": phase,
                      "collision": collision, "distinct_required_profiles": len(contexts)}, indent=2))


if __name__ == "__main__":
    main()
