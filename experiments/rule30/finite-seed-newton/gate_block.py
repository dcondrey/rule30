"""The scan law of the lattice front, the residue-4 gate block decided by four cells, and the walk of the
lattice index between gates.

Difference field d = x XOR Lambda(t); the front F is the least site with d_F = 1 and Lambda lies left of
it. One microstep sends the front to the least s >= F-1 with d_{s-1} != h_{Lambda_s Lambda_{s+1}}(d_s, d_{s+1}),
the first failure of the scan. From a phase-zero front at residue 4 the (1,3) gate lands one to four cells
right of the phase-zero front, decided by the four cells beside it, and a landing on residue 6 ends the
block there with displacement +2 (the 522 block). Between gate entries the lattice index D of the front
changes by -1, 0 or +1."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from front_kinematics import displacement, h
from lattice_frame import lattice, rule30
from survivors import CAP_PATH


HERE = Path(__file__).resolve().parent
BASE = 28  # multiple of seven: site BASE + r has residue r
X_LANDING = ("01", "100", "0000")  # phase-zero cells beside a residue-4 front that land on residue 6


def scan_front(phase: int, residue: int, pattern: int, cells: int) -> int:
    """Displacement of the front by the scan law: least s >= -1 with d_{s-1} != h(d_s, d_{s+1}), where d_0 = 1,
    d_{1..cells} is the pattern (low bit first) and d vanishes elsewhere; the lattice pair is read at
    (residue + s, residue + s + 1) at the given phase."""
    def d(i: int) -> int:
        if i == 0:
            return 1
        return (pattern >> (i - 1)) & 1 if 1 <= i <= cells else 0
    for s in range(-1, cells + 3):
        if d(s - 1) != h(lattice(residue + s, phase), lattice(residue + s + 1, phase), d(s), d(s + 1)):
            return s
    raise AssertionError("the scan never fails")


def scan_law(cells: int = 12) -> dict:
    """The scan law reproduces the numbered-gate displacement at all 28 (phase, residue) pairs for every
    difference pattern on the cells right of the front."""
    checked = 0
    for phase in range(4):
        for residue in range(7):
            for pattern in range(1 << cells):
                assert scan_front(phase, residue, pattern, cells) == displacement(phase, residue, pattern, cells), \
                    (phase, residue, pattern)
                checked += 1
    return {"pairs": 28, "pattern_cells": cells, "displacements_checked": checked, "agrees": True}


def evolve(residue: int, pattern: int, cells: int, microsteps: int) -> tuple[list[int], list[list[int]]]:
    """Full-line Rule 30 from phase zero with Lambda everywhere except a difference at site BASE+residue and
    the pattern on the cells right of it (the two-sided lattice with that core); the boundary cells are
    reset to Lambda after every microstep and lie beyond the light cone. Returns the front at every time
    from zero and the rows."""
    site = BASE + residue
    span = site + cells + microsteps + 6
    row = [lattice(i, 0) for i in range(span)]
    row[site] ^= 1
    for k in range(cells):
        row[site + 1 + k] ^= (pattern >> k) & 1
    fronts, rows = [site], [row]
    for time in range(1, microsteps + 1):
        nxt = [rule30(row[i - 1], row[i], row[i + 1]) for i in range(1, span - 1)]
        row = [lattice(0, time), *nxt, lattice(span - 1, time)]
        rows.append(row)
        fronts.append(next(i for i in range(span) if row[i] != lattice(i, time)))
    return fronts, rows


def phase_one_cells(d1: int, d2: int, d3: int, d4: int) -> tuple[int, int, int]:
    """The difference cells F+2, F+3, F+4 at phase one beside the residue-3 front F reached by the advance
    from a residue-4 phase-zero front with cells d1..d4 beside it (F+1 at phase one carries 1)."""
    return (1 - (d1 | d2), d1 ^ (d2 | d3), d2 ^ (d3 | d4))


def landing_rule(d1: int, d2: int, d3: int, d4: int) -> int:
    """Landing of the (1,3) gate relative to the residue-4 phase-zero front, from its four cells."""
    if d1 and (d2 or d3):
        return 1
    if (not d1 and d2) or (d1 and not d2 and not d3) or not (d1 or d2 or d3 or d4):
        return 2
    if not d1 and not d2 and d3:
        return 3
    return 4


def deciding_cylinders(values: list[int], exact: list[bool], cells: int) -> tuple[dict[int, list[str]], int]:
    """Minimal prefixes (low bits first, as strings) on which the value is constant and every member's
    block reads only cells inside the window; prefixes constant only by truncation are counted apart."""
    levels = {cells: (list(values), list(exact))}
    for p in range(cells - 1, -1, -1):
        up_u, up_e = levels[p + 1]
        half = 1 << p
        levels[p] = ([up_u[i] if up_u[i] is not None and up_u[i] == up_u[i | half] else None for i in range(half)],
                     [up_e[i] and up_e[i | half] for i in range(half)])
    cylinders: dict[int, list[str]] = {}
    truncated = 0
    for p in range(cells + 1):
        u, e = levels[p]
        for base in range(1 << p):
            if u[base] is None:
                continue
            if p and levels[p - 1][0][base & ((1 << (p - 1)) - 1)] is not None:
                continue  # a shorter prefix already decides
            if not e[base]:
                truncated += 1
                continue
            cylinders.setdefault(u[base], []).append(format(base, f"0{p}b")[::-1] if p else "")
    for cs in cylinders.values():
        cs.sort(key=lambda s: (len(s), s))
    return cylinders, truncated


def residue_4_block(cells: int = 16) -> dict:
    """Every phase-zero pattern beside a residue-4 front: the phase-one cells obey phase_one_cells (so the
    triple 110 never occurs), the gate lands one to four cells right of the phase-zero front by
    landing_rule, a landing at +2 (residue 6) is followed by the advance and the forced bounce (block +2),
    a landing at +1 stays at phase 2 and the (3,5) decision gives +1 or +2, a landing at +3 advances and the
    (3,6) decision gives +2 or +3, and every larger displacement comes from a landing at +4 (residue 1)
    through the (2,1) and (3,1) gates; +4 never occurs. The response is exact for every pattern whose block
    reads only cells inside the window (cone <= cells)."""
    responses, cones = [], []
    shapes: dict[int, set] = {}
    triples = set()
    for pattern in range(1 << cells):
        d = [(pattern >> k) & 1 for k in range(4)]
        fronts, rows = evolve(4, pattern, cells, 4)
        site = fronts[0]
        moves = tuple(f - site for f in fronts)
        assert moves[1] == -1, moves
        assert rows[1][site] ^ lattice(site, 1) == 1, pattern  # F+1 at phase one differs
        triple = tuple(rows[1][site + i] ^ lattice(site + i, 1) for i in range(1, 4))  # F+2, F+3, F+4
        assert triple == phase_one_cells(*d), (pattern, triple)
        triples.add(triple)
        landing, b = moves[2], moves[4]
        assert landing == landing_rule(*d), (pattern, moves)
        if landing == 2:
            assert moves == (0, -1, 2, 1, 2), moves
        elif landing == 1:
            assert moves[3] == 1 and b in (1, 2), moves
        elif landing == 3:
            assert moves[3] == 2 and b in (2, 3), moves
        else:
            assert b >= 5, moves
        responses.append(b)
        cones.append(max(fronts[t] + t for t in range(1, 5)) - site)
        shapes.setdefault(b, set()).add(moves)
    assert (1, 1, 0) not in triples and len(triples) == 7
    assert 4 not in shapes
    cylinders, truncated = deciding_cylinders(responses, [c <= cells for c in cones], cells)
    assert all(c in cylinders[2] for c in X_LANDING)
    assert cylinders[1] == ["101", "110", "11101"] and cylinders[3] == ["00110", "001111"]
    assert all(c.startswith("0001") for b, cs in cylinders.items() if b >= 5 for c in cs)
    return {"pattern_cells": cells, "patterns": 1 << cells,
            "phase_one_triples": sorted("".join(map(str, t)) for t in triples),
            "landing_rule": {"+1": "d1 and (d2 or d3)", "+2": "01, 100 or 0000", "+3": "001", "+4": "0001"},
            "responses": sorted(shapes),
            "block_shapes": {str(b): sorted(shapes[b]) for b in sorted(shapes)},
            "max_cone_by_response": {str(b): max(c for c, r in zip(cones, responses) if r == b) for b in sorted(shapes)},
            "deciding_cylinders": {str(b): cylinders[b] for b in sorted(cylinders)},
            "truncated_cylinders": truncated,
            "response_four": False, "landing_on_residue_6_ends_the_block_at_plus_2": True}


def residue_3_gate_block(cells: int = 16) -> dict:
    """The optional gate from residue 3: the front stays at phase zero and the (1,3) gate fires iff the two
    cells beside the front agree with the lattice; the landings and block displacements it produces, and
    the phase-one triples beside the front, which include 110."""
    landings: dict[int, set] = {}
    triples = set()
    for pattern in range(0, 1 << cells, 4):  # d1 = d2 = 0
        fronts, rows = evolve(3, pattern, cells, 4)
        site = fronts[0]
        moves = tuple(f - site for f in fronts)
        assert moves[1] == 0 and moves[2] >= 2, moves
        triples.add(tuple(rows[1][site + i] ^ lattice(site + i, 1) for i in range(2, 5)))
        landings.setdefault(moves[2], set()).add(moves[4])
    assert (1, 1, 0) in triples
    return {"pattern_cells": cells, "phase_one_triples": sorted("".join(map(str, t)) for t in triples),
            "block_by_landing": {str(k): sorted(v) for k, v in sorted(landings.items())}}


def walks(residue: int) -> list[tuple[int, ...]]:
    """Gate-free block moves from a phase-zero residue until the next gate entry (residue 4, or residue 3
    when its gate fires), by the block table (113): -2 at residues 0, 1, 5, 6, -3 or -2 at residue 2,
    and at residue 3 either the gate or -2."""
    if residue == 4:
        return [()]
    out: list[tuple[int, ...]] = [()] if residue == 3 else []
    steps = {0: (-2,), 1: (-2,), 2: (-3, -2), 3: (-2,), 5: (-2,), 6: (-2,)}
    for step in steps[residue]:
        for rest in walks((residue + step) % 7):
            out.append((step, *rest))
    return out


def index_walk(cells: int = 14, max_blocks: int = 9) -> dict:
    """The two-sided lattice with a core of at most `cells` cells beside a residue-4 phase-zero front: from
    the gate block to the next gate entry, the gate-free moves follow walks() and the lattice index
    D = (F-1) div 7 of the phase-zero front changes by (b + w + 4 - r)/7 for the gate response b, the
    gate-free sum w >= -12 and the entry residue r in {3, 4}; so it never falls by two and rises by at
    most (b+1) div 7, which is one for b <= 12."""
    table: dict[int, set] = {}
    for pattern in range(1 << cells):
        fronts, rows = evolve(4, pattern, cells, 4 * max_blocks)
        start = fronts[0]
        moves, end = [], None
        for k in range(1, max_blocks + 1):
            front = fronts[4 * k]
            moves.append(front - fronts[4 * (k - 1)])
            r = front % 7
            if r == 4 or (r == 3 and all(rows[4 * k][front + i] == lattice(front + i, 4 * k) for i in (1, 2))):
                end = front
                break
        assert end is not None, pattern
        b, rest = moves[0], tuple(moves[1:])
        assert rest in walks((4 + b) % 7), (pattern, moves)
        r = end % 7
        delta = (end - 1) // 7 - (start - 1) // 7
        assert delta * 7 == b + sum(rest) + 4 - r, (pattern, moves)
        assert sum(rest) >= -12 and -1 <= delta <= (b + 1) // 7, (pattern, moves)
        table.setdefault(b, set()).add((len(moves), delta, r, rest))
    return {"core_cells": cells, "cores": 1 << cells,
            "index_change_in": sorted({d for cycles in table.values() for _, d, _, _ in cycles}),
            "index_change_bounds": "-1 <= change <= (b+1) div 7",
            "cycles_by_response": {str(b): [{"blocks": n, "index_change": d, "entry_residue": r, "gate_free_moves": list(w)}
                                            for n, d, r, w in sorted(table[b])] for b in sorted(table)}}


def main() -> None:
    report = {
        "status": "passed",
        "scope": "Scan law of the lattice front at every phase and residue; the residue-4 gate block is decided by the four cells beside the front, lands one to four cells right of it, never gives +4, and ends at +2 whenever it lands on residue 6; the lattice index of the front changes by -1, 0 or +1 between gate entries. No settling theorem.",
        "scan_law": scan_law(),
        "residue_4_block": residue_4_block(),
        "residue_3_gate_block": residue_3_gate_block(),
        "index_walk": index_walk(),
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "gate_block.py", "test_gate_block.py", "front_kinematics.py",
                                "exact_tails.py", "lattice_frame.py", "zero_suffix.py", "survivors.py", "verify.py")},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    (HERE / "gate-block-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    summary = {key: report[key] for key in ("status", "scan_law", "residue_3_gate_block", "index_walk")}
    block = report["residue_4_block"]
    summary["residue_4_block"] = {k: v for k, v in block.items() if k != "deciding_cylinders"}
    summary["residue_4_block"]["deciding_cylinders"] = {b: cs for b, cs in block["deciding_cylinders"].items() if int(b) <= 6}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
