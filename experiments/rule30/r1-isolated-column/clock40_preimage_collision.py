"""Exact full-line preimage gate for the proposed 8-ring/40-clock factor.

The proof that this finite calculation covers all spatial periods is in
docs/rule30/RESULTS-r1-clock40-preimage-obstruction.md.  This is an
obstruction to one fixed-background factor construction, not to R1.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LADDER = HERE.parent / "ladder" / "ladder.py"
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == (
    "589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e"
)
sys.path.insert(0, str(LADDER.parent))
from ladder import FWD

CELL_CHECKS = 0
INVERSE_MAPS = 0


def decode(value, width=8):
    return [(value >> i) & 1 for i in range(width)]


def encode(row):
    return sum(bit << i for i, bit in enumerate(row))


def step(row):
    global CELL_CHECKS
    CELL_CHECKS += len(row)
    return [FWD[30](row[(i-1) % len(row)], row[i], row[(i+1) % len(row)])
            for i in range(len(row))]


def all_full_line_preimages(output):
    """Every preimage of a q-periodic row, via the four-state backward map.

    State s has a_0=s&1, a_1=(s>>1)&1.  The inverse pin gives
    a_(i-1)=output_i XOR(a_i OR a_(i+1)), with no choice.  A full-line
    preimage therefore determines a bi-infinite orbit of the backward
    q-step map.  Such an orbit lies on a cycle of this four-state map.
    """
    global INVERSE_MAPS
    INVERSE_MAPS += 1
    width = len(output)

    def back(state):
        centre, right = state & 1, (state >> 1) & 1
        for i in range(0, -width, -1):
            centre, right = output[i % width] ^ (centre | right), centre
        return centre | (right << 1)

    mapping = [back(state) for state in range(4)]
    result = []
    for state in range(4):
        successor, length = back(state), 1
        while successor != state and length < 5:
            successor, length = back(successor), length + 1
        if successor != state:
            continue
        assert length <= 4
        period = width * length
        values = {0: state & 1, 1: (state >> 1) & 1}
        for i in range(0, -period, -1):
            values[i-1] = output[i % width] ^ (values[i] | values[i+1])
        row = [values[i-period] for i in range(period)]
        assert [row[0], row[1 % period]] == [state & 1, (state >> 1) & 1]
        assert step(row) == output * length
        result.append(dict(state=state, period=period, row=row,
                           word="".join(map(str, row)), c=row[0], r=row[1 % period]))
    return mapping, result


def main():
    rows = [decode(7)]
    for _ in range(40):
        rows.append(step(rows[-1]))
    assert rows[40] == rows[0] and rows[0] not in rows[1:40]
    assert all(rows[t][(-1-t) % 8] == 0 for t in range(40))
    pulse_phases = [7, 15, 31, 23]
    assert [(2**n - 1) % 40 for n in range(3, 7)] == pulse_phases
    # Multiplication by 2 is periodic of order four on the stabilized
    # residues 8,16,32,24, so these phases recur for every n >= 3.
    assert [((p+1)*2-1) % 40 for p in pulse_phases] == pulse_phases[1:] + pulse_phases[:1]
    cases = []
    for phase in pulse_phases:
        background, output = rows[phase], rows[phase+1]
        mapping, preimages = all_full_line_preimages(output)
        candidates = [p for p in preimages if p["c"] == background[0]
                      and p["r"] != background[1]]
        assert not candidates
        # Independent direct scan of all ring-8 rows agrees with the
        # full-line classification in these four cases.
        direct = [value for value in range(256) if step(decode(value)) == output]
        assert all(p["period"] == 8 for p in preimages)
        assert sorted(encode(p["row"]) for p in preimages) == direct
        cases.append(dict(phase=phase, background=encode(background),
                          background_word="".join(map(str, background)),
                          c=background[0], r=background[1], output=encode(output),
                          backward8_state_map=mapping, preimages=preimages,
                          same_c_toggled_r_candidates=candidates))
    all_phase_gates = []
    collisions = []
    for phase in range(40):
        background = rows[phase]
        mapping, preimages = all_full_line_preimages(rows[phase+1])
        alternatives = [p for p in preimages if background[0] == p["c"] == 0
                        and p["r"] != background[1]]
        all_phase_gates.append(dict(phase=phase, background=encode(background),
                                   backward8_state_map=mapping,
                                   preimages=preimages, alternatives=alternatives))
        for alternative in alternatives:
            frontier = [alternative["row"]]
            levels = []
            for distance in range(1, 4):
                required_phase = (phase-distance) % 40
                required_centre = rows[required_phase][0]
                next_frontier = []
                checks = []
                for output in frontier:
                    inverse_map, predecessors = all_full_line_preimages(output)
                    checks.append(dict(output=encode(output), output_word="".join(map(str, output)),
                                       inverse_map=inverse_map, predecessors=predecessors))
                    next_frontier.extend(p["row"] for p in predecessors if p["c"] == required_centre)
                levels.append(dict(distance=distance, old_clock_phase=required_phase,
                                   required_centre=required_centre,
                                   checks=checks, surviving_rows=next_frontier))
                frontier = next_frontier
                if not frontier:
                    break
            assert not frontier
            collisions.append(dict(phase=phase, alternative=alternative, levels=levels,
                                   extinction_distance=levels[-1]["distance"]))
    assert [c["phase"] for c in collisions] == [3, 8, 39]
    assert [c["extinction_distance"] for c in collisions] == [1, 1, 2]
    assert all(rows[0][shift:] + rows[0][:shift] in rows[:-1] for shift in range(8))
    report = dict(
        evidence="U+C", name="Clock-40 preimage-collision obstruction",
        scope="All finite factor radii and spatial lookup periods with any temporal/spatial shift of this all-zero-source torus background; not a kill of R1",
        ring_width=8, temporal_period=40,
        rows=[encode(row) for row in rows[:-1]],
        centre="".join(str(row[0]) for row in rows[:-1]),
        neighbour="".join(str(row[1]) for row in rows[:-1]),
        persistent_critical_zero_diagonal_checked=40,
        cases=cases,
        all_phase_gates=all_phase_gates, shifted_collision_towers=collisions,
        backward_maps_checked=INVERSE_MAPS, backward_map_states=4*INVERSE_MAPS,
        direct_ring_rows_checked=1024,
        frozen_FWD_cells_checked=CELL_CHECKS,
        ladder_sha256=hashlib.sha256(LADDER.read_bytes()).hexdigest(),
        rule90_filter="The inverse-periodicity lemma is generic; the explicit preimage maps use Rule30 OR. Rule90 has two periodic preimages of zero with equal centre0 and opposite neighbour, so its pulse collision is possible.",
    )
    # Rule90 checkerboard and zero backgrounds give the needed contrast.
    controls = [[0]*8, [i % 2 for i in range(8)]]
    assert controls[0][0] == controls[1][0] == 0
    assert controls[0][1] != controls[1][1]
    assert all([FWD[90](row[(i-1)%8], row[i], row[(i+1)%8]) for i in range(8)] == [0]*8 for row in controls)
    report["rule90_control_cells_checked"] = 16
    output_path = HERE / "clock40_preimage_collision.json"
    output_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
