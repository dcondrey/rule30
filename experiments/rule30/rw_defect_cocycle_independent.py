"""Independent local audit of the sharp RW source-padding certificate.

Uses the earlier raw sixteen-state endpoint machine, including its exact alias
identities, and the older direct endpoint morphism. These are finite proof
components and directed controls. The all-k theorem uses the explicitly stated
induction; it is not extrapolated from the selected endpoint examples.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MACHINE = HERE/"p1-period2-invariant"
sys.path.insert(0, str(MACHINE))
from endpoint_section_machine import RAW_IDS, raw_step
from core_craig_morph import endpoint_morph


def canonical(state):
    return {3: 8, 11: 0}.get(state, state)


def raw_action(state, word):
    output = []
    for symbol in word:
        emitted, state = raw_step(state, symbol)
        output.append(emitted)
    return tuple(output), canonical(state)


def ordered_raw_action(states, word):
    states = tuple(states)
    output = []
    for symbol in word:
        following = []
        for state in reversed(states):
            symbol, next_state = raw_step(state, symbol)
            following.append(canonical(next_state))
        states = tuple(reversed(following))
        output.append(symbol)
    return tuple(output), states


def iterate(word, count):
    for _ in range(count):
        word = tuple(endpoint_morph(word))
    return word


def audit():
    started = time.monotonic()
    # The aliases used in normalization are exact one-step identities.
    for x in range(4):
        assert raw_step(3, x) == raw_step(8, x)
        assert raw_step(11, x) == raw_step(0, x)
    c = RAW_IDS["C"]
    marker = (1, 3, 0)
    good = {RAW_IDS[s] for s in "ABDG"}
    expansions = []
    for name, prefix in (("A", (3, 1, 0)), ("B", (1, 2, 0)),
                         ("D", (1, 2, 0)), ("G", (1, 2, 0))):
        output, following = raw_action(RAW_IDS[name], marker+(2, 2, 2))
        assert output == prefix+marker and following == c
        expansions.append({"state": name, "H": prefix, "output": output, "section": following})
    closure = []
    for name, state in RAW_IDS.items():
        for prefix in ((3, 1, 0), (1, 2, 0)):
            _, following = raw_action(state, prefix)
            assert following in good
            closure.append({"state": name, "H": prefix, "section": following})
        assert raw_action(state, (2, 2, 2))[1] == c
    assert raw_action(c, (2,)) == ((2,), c)
    base, remainder = ordered_raw_action((c,)*4, marker+(2,)*4)
    assert base == (1, 3, 2, 0, 1, 3, 0) and remainder == (c,)*4
    assert raw_action(c, base[:-3])[1] in good
    point, residual = marker, ()
    for _ in range(4):
        point, following = raw_action(c, point)
        residual = (following,)+residual
    assert residual == tuple(RAW_IDS[s] for s in "DABC")
    assert ordered_raw_action(residual, (2,)*4)[1] == (c,)*4
    # A second engine checks finite witnesses of the universal last-marker law.
    lower_controls = []
    for k in (4, 5, 7, 9):
        cutoff = 4*k-6
        left = iterate((2,)*k+(1,)+(2,)*(3*k-6), cutoff)
        right = iterate((2,)*(4*k-5), cutoff)
        assert left == (0,) and right == (2,)
        lower_controls.append({"k": k, "cutoff": cutoff, "left": left, "right": right})
    upper_controls = []
    for k, suffix in ((3, (0, 3, 1)), (4, (3, 0, 2)), (9, (1, 2, 1))):
        padding = 2 if k == 3 else 3*k-8
        cutoff = k+3+padding
        left = iterate((2,)*k+(1,)+(2,)*(padding+2)+suffix, cutoff)
        right = iterate((2,)*cutoff+suffix, cutoff)
        assert left == right
        upper_controls.append({"k": k, "padding": padding, "cutoff": cutoff,
                               "suffix": suffix, "common_output": left})
    primary = json.loads((HERE/"rw-defect-cocycle.json").read_text())
    for name, expected in primary["source_sha256"].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest() == expected
    assert len(primary["sharp_padding"]["closure_after_H"]) == len(closure) == 14
    sources = [Path(__file__), HERE/"rw_defect_cocycle.py", HERE/"rw-defect-cocycle.json",
               MACHINE/"endpoint_section_machine.py", MACHINE/"core_craig_morph.py",
               MACHINE/"dyadic_periodicity_analyzer.py"]
    return {"raw_machine_certificate_components_verified": True,
            "exact_alias_checks": 8, "marker_expansions": expansions,
            "all_state_H_closure_checks": closure, "single_state_222_flush_checks": 7,
            "C4_infinite_tail_base": {"finite_part": base, "remaining_raw_states": remainder},
            "T4_four_symbol_flush_verified": True,
            "older_endpoint_engine_lower_controls": lower_controls,
            "older_endpoint_engine_upper_controls": upper_controls,
            "proof_mechanism": "Upper: T4 flushes after4 twos; each additional outer state costs at most3. Lower: C^k(1302∞)=P_k1302∞; C|P_k remains in{A,B,D,G} by the14 universal H-closure checks, and the final non2 moves3 places at every step from k4.",
            "sharpness_scope": "Minimum extra padding j for equality on every finite four-state suffix at cutoff k+3+j. This does not rule out later erasure under restricted guards.",
            "guard_scope": "The replacement is anchored at the beginning of W and wholly inside W. It preserves the stated RW guards, but may create22222 and does not establish actual-orbit ancestry.",
            "source_sha256": {str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources},
            "seconds": time.monotonic()-started,
            "scope": "Independent exact local proof components plus finite directed controls; no broad frontier census, RW separator, mortality, or period-two theorem."}


if __name__ == "__main__":
    result = audit()
    (HERE/"rw-defect-cocycle-independent.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"raw_machine_certificate_components_verified": True,
                      "H_closure_checks": len(result["all_state_H_closure_checks"]),
                      "old_engine_controls": len(result["older_endpoint_engine_lower_controls"])+len(result["older_endpoint_engine_upper_controls"]),
                      "seconds": result["seconds"]}), flush=True)
