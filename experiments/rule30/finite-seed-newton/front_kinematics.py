"""Retreat kinematics of the lattice front: which (phase, residue) pairs move the front right by more
than one cell, what the cells beside the front must be, where a retreat lands, and how fast the front
advances when no such event occurs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from exact_tails import FRONT_TABLE
from lattice_frame import lattice, rule30
from survivors import CAP_PATH
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
PATTERN_CELLS = 10
NET_RETREAT_GATES = {(1, 3): (1,), (2, 1): (1,), (3, 1): (1, 1)}  # required d_{F+1}, d_{F+2}
BOUNCE_PAIRS = ((1, 2), (3, 0), (3, 3), (3, 4), (3, 5), (3, 6))


def h(lam_here: int, lam_next: int, a: int, b: int) -> int:
    """Difference-field update term of the front lemma: d_i' = d_{i-1} XOR h_{Lambda_i Lambda_{i+1}}(d_i, d_{i+1})."""
    if (lam_here, lam_next) == (0, 0):
        return a | b
    if (lam_here, lam_next) == (1, 0):
        return a & (1 - b)
    if (lam_here, lam_next) == (0, 1):
        return (1 - a) & b
    return a & b


def displacement(phase: int, residue: int, pattern: int, cells: int = PATTERN_CELLS) -> int:
    """New front minus F after one microstep, by numbered gates, for a lattice difference at F and the
    difference bits d_{F+1..F+cells} given by pattern (low bit first); lattice beyond."""
    site = 21 + residue
    span = site + cells + 20
    row = [lattice(i, phase) for i in range(span)]
    row[site] ^= 1
    for k in range(cells):
        row[site + 1 + k] ^= (pattern >> k) & 1
    nxt = [rule30(row[i - 1], row[i], row[i + 1]) for i in range(1, span - 1)]
    return next(i for i in range(1, span - 1) if nxt[i - 1] != lattice(i, phase + 1)) - site


def scan_displacement(phase: int, residue: int, pattern: int, cells: int = PATTERN_CELLS) -> int:
    """The same displacement from the difference-field scan d_i' = d_{i-1} XOR h(d_i, d_{i+1})."""
    d = [0, 0, 1] + [(pattern >> k) & 1 for k in range(cells)] + [0, 0]  # d[i] is site F + i - 2
    for i in range(1, len(d) - 1):
        lam_here, lam_next = lattice(residue + i - 2, phase), lattice(residue + i - 1, phase)
        if d[i - 1] ^ h(lam_here, lam_next, d[i], d[i + 1]):
            return i - 2
    raise AssertionError("no difference after the step")


def first_gap(pattern: int, cells: int = PATTERN_CELLS) -> int | None:
    """Displacement of the first site s > F with d_s = d_{s+1} = 0 inside the pattern."""
    d = [(pattern >> k) & 1 for k in range(cells)]
    return next((s for s in range(1, cells) if d[s - 1] == 0 and d[s] == 0), None)


def retreat_classes(cells: int = PATTERN_CELLS) -> dict:
    """Exhaust the difference bits beside the front at every (phase, residue).

    Checks: the scan formula reproduces every numbered-gate displacement; a retreat never lands beyond
    the first two consecutive agreeing cells; the six bounce decisions and (3,1) with x_{F+1}=1 retreat by
    exactly one cell; a net retreat (two or more cells) happens only at the three gates with the listed
    difference bits beside the front, and at those gates with those bits it always happens."""
    classes = {}
    for phase in range(4):
        for residue in range(7):
            move = FRONT_TABLE[phase][residue]
            outcomes = {}
            for pattern in range(1 << cells):
                disp = displacement(phase, residue, pattern, cells)
                assert disp == scan_displacement(phase, residue, pattern, cells)
                gap = first_gap(pattern, cells)
                assert gap is None or disp <= gap, (phase, residue, pattern, disp, gap)
                bits = (pattern & 1, (pattern >> 1) & 1)
                outcomes.setdefault(bits, set()).add(disp)
            key = (phase, residue)
            if move == "advance":
                assert all(value == {-1} for value in outcomes.values())
            elif move == "stay":
                assert all(value == {0} for value in outcomes.values())
            elif key in BOUNCE_PAIRS:
                for bits, value in outcomes.items():
                    right = lattice(residue + 1, phase) ^ bits[0]  # x_{F+1} resolves the decision
                    assert value == ({1} if right else {0}), (key, bits, value)
                assert lattice(residue - 1, phase) == lattice(residue, phase) == 1
            elif key in NET_RETREAT_GATES:
                required = NET_RETREAT_GATES[key]
                for bits, value in outcomes.items():
                    if bits[:len(required)] == required:
                        assert min(value) >= 2, (key, bits, value)
                    else:
                        assert value <= {0, 1}, (key, bits, value)
            else:
                raise AssertionError(key)
            classes[f"{phase},{residue}"] = {
                "move": move,
                "by_difference_bits": {f"{a}{b}": sorted(value) for (a, b), value in sorted(outcomes.items())}}
    for phase, residue in BOUNCE_PAIRS + ((3, 1),):
        assert FRONT_TABLE[(phase + 1) % 4][(residue + 1) % 7] == "advance", (phase, residue)
    gates = {f"{p},{r}": {"required_difference_bits": list(bits),
                          "x_cells": [lattice(r + 1 + i, p) ^ bit for i, bit in enumerate(bits)]}
             for (p, r), bits in NET_RETREAT_GATES.items()}
    return {"pattern_cells": cells, "pairs": 28, "patterns_per_pair": 1 << cells, "classes": classes,
            "net_retreat_gates": gates, "bounce_pairs": [list(pair) for pair in BOUNCE_PAIRS],
            "retreat_lands_at_or_before_first_double_agreement": True}


def x_cycle_fronts() -> dict:
    """Front trajectories through the five phases of a block from every X state and every exterior."""
    trajectories = {}
    for word in sorted(cap_states()):
        seen = set()
        for exterior in range(16):
            row = [(word >> i) & 1 for i in range(14)] + [(exterior >> i) & 1 for i in range(4)]
            fronts = []
            for time in range(5):
                fronts.append(next(i + 1 for i in range(len(row)) if row[i] != lattice(i + 1, time)))
                if time < 4:
                    padded = [DRIVE[time], *row]
                    row = [rule30(padded[i - 1], padded[i], padded[i + 1]) for i in range(1, len(row))]
            seen.add(tuple(fronts))
        assert len(seen) == 1
        trajectories[str(word)] = list(seen.pop())
    by_class = {str(cls): sorted({tuple(t) for w, t in trajectories.items() if int(w) & 1023 == cls}) for cls in (522, 674)}
    assert by_class == {"522": [(4, 3, 6, 5, 6)], "674": [(6, 5, 4, 3, 4)]}
    # moves met: 522 block (0,4) a, (1,3) net retreat +3, (2,6) a, (3,5) one-cell retreat;
    # 674 block (0,6) a, (1,5) a, (2,4) a, (3,3) one-cell retreat. The two one-cell retreats bounce back
    # at the first microstep of the following block.
    decisions = {"522": {"(1,3)": "+3", "(3,5)": "+1"}, "674": {"(3,3)": "+1"}}
    return {"trajectories_by_class": {k: [list(t) for t in v] for k, v in by_class.items()},
            "decisions_resolved": decisions, "x_states": len(trajectories)}


def advance_free_runs() -> dict:
    """Longest microstep run without an advance when no net retreat occurs.

    States are (phase, residue). Advances and stays follow the table; a bounce decision may stay or
    bounce (one cell out, back at the next microstep: two microsteps, net zero); the gates (1,3) and
    (2,1) may only stay, and (3,1) may only bounce. The graph of non-advancing moves is acyclic, so an
    advance is forced within a bounded number of microsteps."""
    def options(phase: int, residue: int):
        move = FRONT_TABLE[phase][residue]
        key = (phase, residue)
        if move == "advance":
            return [((phase + 1) % 4, (residue - 1) % 7, 1, True)]
        if move == "stay":
            return [((phase + 1) % 4, residue, 1, False)]
        if key in BOUNCE_PAIRS:
            return [((phase + 1) % 4, residue, 1, False), ((phase + 2) % 4, residue, 2, False)]
        if key == (3, 1):
            return [((phase + 2) % 4, residue, 2, False)]
        return [((phase + 1) % 4, residue, 1, False)]  # (1,3), (2,1): stay only

    longest = {}
    for start in [(p, r) for p in range(4) for r in range(7)]:
        best = 0
        stack = [(start, 0, (start,))]
        while stack:
            state, steps, path = stack.pop()
            for nxt_phase, nxt_residue, cost, advances in options(*state):
                if advances:
                    best = max(best, steps + cost)
                    continue
                nxt = (nxt_phase, nxt_residue)
                assert nxt not in path, f"advance-free cycle through {path + (nxt,)}"
                stack.append((nxt, steps + cost, path + (nxt,)))
        longest[f"{start[0]},{start[1]}"] = best
    return {"microsteps_to_forced_advance_by_state": longest, "maximum": max(longest.values()),
            "advance_free_cycles": 0}


def block_moves(cells: int = 12) -> dict:
    """One block of front motion from every phase-zero residue, by numbered gates, for every
    difference pattern on the cells right of the front (lattice beyond).

    Checks: the (1,3) gate is reached from residue 4 by an advance and then always fires, or from
    residue 3 by a stay and then fires exactly when d_{F+1}(0) = d_{F+2}(0) = 0; a net retreat at
    phase 2 or 3 is preceded by a (1,3) net retreat in the same block; from residues 0, 1, 2, 5, 6,
    and from residue 3 without the gate, the phase-zero front advances by at least one cell."""
    summary = {}
    for residue in range(7):
        site = 21 + residue
        span = site + cells + 40
        outcomes = {}
        for pattern in range(1 << cells):
            row = [lattice(i, 0) for i in range(span)]
            row[site] ^= 1
            for k in range(cells):
                row[site + 1 + k] ^= (pattern >> k) & 1
            fronts = [site]
            for time in range(4):
                nxt = [rule30(row[i - 1], row[i], row[i + 1]) for i in range(1, span - 1)]
                row = [lattice(0, time + 1), *nxt, lattice(span - 1, time + 1)]
                fronts.append(next(i for i in range(1, span - 1) if row[i] != lattice(i, time + 1)))
            moves = [fronts[t + 1] - fronts[t] for t in range(4)]
            gate_phases = [t for t in range(4) if moves[t] >= 2]
            agree = (pattern & 3) == 0
            fired = 1 in gate_phases
            if residue == 4:
                assert fronts[1] == site - 1 and fired, (residue, pattern, fronts)
            elif residue == 3:
                assert fronts[1] == site and fired == agree, (residue, pattern, fronts)
            else:
                assert not fired
            for phase in gate_phases:
                assert phase == 1 or 1 in gate_phases, (residue, pattern, fronts)
                assert (phase, fronts[phase] % 7) in NET_RETREAT_GATES, (residue, pattern, fronts)
            displacement_block = fronts[4] - site
            key = ("gate" if fired else "no gate") + (f" d{pattern & 1}{(pattern >> 1) & 1}" if fired else "")
            outcomes.setdefault(key, set()).add(displacement_block)
            if not fired:
                assert displacement_block <= -1, (residue, pattern, fronts)
            elif residue == 4:
                assert displacement_block >= 1, (residue, pattern, fronts)
            else:
                assert displacement_block >= 2, (residue, pattern, fronts)
        summary[str(residue)] = {key: sorted(value) for key, value in sorted(outcomes.items())}
    walk = {residue: sorted({(residue + d) % 7 for d in summary[str(residue)].get("no gate", [])})
            for residue in range(7)}
    assert walk == {0: [5], 1: [6], 2: [0, 6], 3: [1], 4: [], 5: [3], 6: [4]}
    # longest run of gate-free blocks before the forced gate at residue 4, allowing residue 3 not to fire
    longest = {}
    for start in range(7):
        best, stack = 0, [(start, 0, (start,))]
        while stack:
            residue, blocks, path = stack.pop()
            if residue == 4:
                best = max(best, blocks)
                continue
            for nxt in walk[residue]:
                assert nxt not in path, path + (nxt,)
                stack.append((nxt, blocks + 1, path + (nxt,)))
        longest[str(start)] = best
    assert max(longest.values()) == 6
    return {"pattern_cells": cells, "block_displacement_by_phase_zero_residue": summary,
            "gate_from_residue_4": "always", "gate_from_residue_3": "iff d_{F+1}(0) = d_{F+2}(0) = 0",
            "later_gates_need_a_phase_one_gate": True,
            "gate_free_residue_walk": {str(k): v for k, v in walk.items()},
            "gate_free_blocks_before_forced_gate": longest}


def main() -> None:
    report = {
        "status": "passed",
        "scope": "Exact one-microstep retreat kinematics of the lattice front: net retreats occur only at three (phase, residue) gates with difference cells beside the front, six decisions and the unconditional retreat with x_{F+1}=1 bounce by one cell, a retreat lands at or before the first two consecutive agreeing cells, and without a net retreat an advance is forced within a bounded run. No settling theorem.",
        "retreats": retreat_classes(),
        "x_cycle": x_cycle_fronts(),
        "advance_free_runs": advance_free_runs(),
        "block_moves": block_moves(),
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "front_kinematics.py", "test_front_kinematics.py", "exact_tails.py",
                                "lattice_frame.py", "zero_suffix.py", "survivors.py", "verify.py")},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    (HERE / "front-kinematics-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    summary = {key: report[key] for key in ("status", "x_cycle", "advance_free_runs", "block_moves")}
    summary["net_retreat_gates"] = report["retreats"]["net_retreat_gates"]
    summary["classes"] = {k: v["by_difference_bits"] for k, v in report["retreats"]["classes"].items()
                          if v["move"] in ("decision", "retreat")}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
