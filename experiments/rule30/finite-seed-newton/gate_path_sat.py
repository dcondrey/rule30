"""Exact enumeration of the gate paths some tail realizes, by SAT.

The difference field d = x XOR Lambda(t) beside a gate entry is encoded on the light cone of the cells read:
the cells of the entry word are fixed, every cell beyond them at time zero is a free variable, and each
later cell is d_s' = d_{s-1} XOR h(d_s, d_{s+1}) with h set by the lattice pair at that site and phase. A gate
path is a sequence of assumptions: the front at every phase-zero time (the cells left of it zero, the cell
itself one), the firing or not of residue-3 fronts, the four cells beside each entry and, at a residue-4
entry 0000, whether the ten cells form an X cap word (a capture). A depth-first search over the block moves
keeps a branch exactly when the solver finds a tail for it, so the paths it returns are those realized by
some tail and no other: the prefix refinement of descent_game.py partitions the tails and must return the
same set, which is checked at the depths it reaches."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time

from pysat.solvers import Cadical153

import descent_game as dg
import gate_transfer as gt
from lattice_frame import lattice
from survivors import CAP_PATH


HERE = Path(__file__).resolve().parent
MIN_MOVE, MAX_MOVE = -3, 14     # a block moves the front by -3 or -2 gate-free and by at most +14 through a gate


class Encoding:
    """Lazily built CNF of the difference field from a gate entry with a free tail, on an incremental solver."""

    def __init__(self, residue: int, word: tuple[int, ...], left: int) -> None:
        self.residue, self.word, self.left = residue, word, left
        self.solver = Cadical153()
        self.count = 0
        self.cells: dict[tuple[int, int], int] = {}
        self.zeros: dict[tuple[int, int], int] = {}
        self.fronts: dict[tuple[int, int], int] = {}
        self.entries: dict[tuple[int, int], int] = {}
        self.captures: dict[tuple[int, int], int] = {}
        self.false = self.new()
        self.solver.add_clause([-self.false])
        self.true = -self.false
        self.calls = 0

    def new(self) -> int:
        self.count += 1
        return self.count

    def clause(self, *lits: int) -> None:
        self.solver.add_clause(list(lits))

    def cell(self, t: int, s: int) -> int:
        """Literal of d_s(t); the lattice left of the region is zero at every time."""
        if s < self.left:
            return self.false
        key = (t, s)
        if key in self.cells:
            return self.cells[key]
        v = self.new()
        self.cells[key] = v
        if t == 0:
            if s < 0:
                self.clause(-v)
            elif s == 0:
                self.clause(v)
            elif s <= len(self.word):
                self.clause(v if self.word[s - 1] else -v)
            return v
        a, b, c = self.cell(t - 1, s - 1), self.cell(t - 1, s), self.cell(t - 1, s + 1)
        pair = (lattice(self.residue + s, t - 1), lattice(self.residue + s + 1, t - 1))
        y = self.new()
        if pair == (0, 0):      # y = b or c
            self.clause(-b, y), self.clause(-c, y), self.clause(b, c, -y)
        elif pair == (1, 0):    # y = b and not c
            self.clause(-y, b), self.clause(-y, -c), self.clause(-b, c, y)
        elif pair == (0, 1):    # y = not b and c
            self.clause(-y, -b), self.clause(-y, c), self.clause(b, -c, y)
        else:                   # y = b and c
            self.clause(-y, b), self.clause(-y, c), self.clause(-b, -c, y)
        self.clause(-a, -y, -v), self.clause(a, y, -v), self.clause(a, -y, v), self.clause(-a, y, v)
        return v

    def zero_left_of(self, t: int, s: int) -> int:
        """Literal: every cell of the region left of site s is zero at time t."""
        if s <= self.left:
            return self.true
        key = (t, s)
        if key in self.zeros:
            return self.zeros[key]
        prev, d = self.zero_left_of(t, s - 1), self.cell(t, s - 1)
        v = self.new()
        self.clause(-v, prev), self.clause(-v, -d), self.clause(-prev, d, v)
        self.zeros[key] = v
        return v

    def front(self, t: int, s: int) -> int:
        """Literal: the front is at site s at time t."""
        key = (t, s)
        if key in self.fronts:
            return self.fronts[key]
        z, d = self.zero_left_of(t, s), self.cell(t, s)
        v = self.new()
        self.clause(-v, z), self.clause(-v, d), self.clause(-z, -d, v)
        self.fronts[key] = v
        return v

    def entry(self, t: int, s: int) -> int:
        """Literal: the two cells beside site s are zero at time t (a residue-3 front there fires)."""
        key = (t, s)
        if key in self.entries:
            return self.entries[key]
        c1, c2 = self.cell(t, s + 1), self.cell(t, s + 2)
        v = self.new()
        self.clause(-v, -c1), self.clause(-v, -c2), self.clause(c1, c2, v)
        self.entries[key] = v
        return v

    def capture(self, t: int, s: int) -> int:
        """Literal: the ten cells beside site s at time t form an X cap word of a residue-4 front."""
        key = (t, s)
        if key in self.captures:
            return self.captures[key]
        words = []
        for w in sorted(dg.CAPTURE_WORDS):
            a = self.new()
            lits = [self.cell(t, s + i) if w[i - 1] else -self.cell(t, s + i) for i in range(1, 11)]
            for lit in lits:
                self.clause(-a, lit)
            self.clause(a, *[-lit for lit in lits])
            words.append(a)
        v = self.new()
        for a in words:
            self.clause(-a, v)
        self.clause(-v, *words)
        self.captures[key] = v
        return v

    def sat(self, assumptions: list[int]) -> bool:
        self.calls += 1
        return self.solver.solve(assumptions=assumptions)


@dataclass(frozen=True)
class Leaf:
    gates: tuple[dg.Gate, ...]
    captured: bool
    fronts: tuple[int, ...]       # phase-zero fronts from the start

    @property
    def path(self) -> tuple:
        return tuple((g.response, g.index_change, g.state) for g in self.gates)

    @property
    def final_index(self) -> int:
        return sum(g.index_change for g in self.gates)

    @property
    def lowest_index(self) -> int:
        low = total = 0
        for g in self.gates:
            total += g.index_change
            low = min(low, total)
        return low


def enumerate_paths(residue: int, word: tuple[int, ...], depth: int, first_fall: bool = False,
                    max_blocks: int = dg.MAX_BLOCKS) -> tuple[list[Leaf], Encoding]:
    """Every gate path through depth gates (or to a capture) that some tail realizes from the entry state."""
    enc = Encoding(residue, word, left=-(7 * depth + 16))
    leaves: list[Leaf] = []

    def decide(assumptions: list[int], lit: int) -> list[bool]:
        """Which values of the literal are consistent with the assumptions."""
        return [enc.sat(assumptions + [-lit]), enc.sat(assumptions + [lit])]

    def search(assumptions: list[int], t: int, f: int, fronts: list[int], gates: list[dg.Gate],
               previous_t: int, previous_index: int) -> None:
        blocks_since = (t - previous_t) // 4
        if t:
            r = (residue + f) % 7
            if r == 3:
                lit = enc.entry(t, f)
                options = decide(assumptions, lit)
                if options[0]:
                    walk(assumptions + [-lit], t, f, fronts, gates, previous_t, previous_index)
                if options[1]:
                    land(assumptions + [lit], t, f, fronts, gates, previous_t, previous_index, r)
                return
            if r == 4:
                land(assumptions, t, f, fronts, gates, previous_t, previous_index, r)
                return
        if blocks_since >= max_blocks:
            raise AssertionError(f"no entry within {max_blocks} blocks: {fronts}")
        walk(assumptions, t, f, fronts, gates, previous_t, previous_index)

    def walk(assumptions: list[int], t: int, f: int, fronts: list[int], gates: list[dg.Gate],
             previous_t: int, previous_index: int) -> None:
        for move in range(MIN_MOVE, MAX_MOVE + 1):
            lit = enc.front(t + 4, f + move)
            if enc.sat(assumptions + [lit]):
                search(assumptions + [lit], t + 4, f + move, fronts + [f + move], gates, previous_t, previous_index)

    def land(assumptions: list[int], t: int, f: int, fronts: list[int], gates: list[dg.Gate],
             previous_t: int, previous_index: int, r: int) -> None:
        moves = [fronts[i] - fronts[i - 1] for i in range(previous_t // 4 + 1, t // 4 + 1)]
        index = dg.index_of(residue, f)
        change = index - previous_index
        if first_fall and not gates and change >= 0:
            return
        for cells in words(assumptions, t, f):
            gate = dg.Gate(moves[0], tuple(moves[1:]), r, cells, f, (t - previous_t) // 4, change, cells)
            here = assumptions + [enc.cell(t, f + i) if cells[i - 1] else -enc.cell(t, f + i) for i in range(1, 5)]
            if r == 4 and cells == (0, 0, 0, 0):
                lit = enc.capture(t, f)
                options = decide(here, lit)
                if options[1]:
                    leaves.append(Leaf(tuple(gates + [gate]), True, tuple(fronts)))
                if not options[0]:
                    continue
                here = here + [-lit]
            if len(gates) + 1 == depth:
                leaves.append(Leaf(tuple(gates + [gate]), False, tuple(fronts)))
            else:
                walk(here, t, f, fronts, gates + [gate], t, index)

    def words(assumptions: list[int], t: int, f: int) -> list[tuple[int, ...]]:
        out: list[tuple[int, ...]] = []
        stack: list[tuple[int, ...]] = [()]
        while stack:
            cells = stack.pop()
            if len(cells) == 4:
                out.append(cells)
                continue
            lit = enc.cell(t, f + len(cells) + 1)
            fixed = [enc.cell(t, f + i + 1) if cells[i] else -enc.cell(t, f + i + 1) for i in range(len(cells))]
            for value in (1, 0):
                if enc.sat(assumptions + fixed + [lit if value else -lit]):
                    stack.append(cells + (value,))
        return out

    search([], 0, 0, [0], [], 0, dg.index_of(residue, 0))
    return leaves, enc


def lowest_index_within(residue: int, word: tuple[int, ...], blocks: int, deepest: int = 3) -> dict:
    """The least index below the entry's that some tail reaches at a phase-zero time within the given
    number of blocks, by one satisfiability query per depth: the disjunction of the front indicators at
    every phase-zero time and every site of that index or lower, each query under its own activation
    literal. Unsatisfiable means no tail reaches that depth within the horizon."""
    enc = Encoding(residue, word, left=-(7 * deepest + 16))
    base = dg.index_of(residue, 0)
    out = {}
    for drop in range(1, deepest + 1):
        act = enc.new()
        lits = [enc.front(t, s) for t in range(4, 4 * blocks + 1, 4) for s in range(enc.left + 1, 1)
                if dg.index_of(residue, s) <= base - drop]
        enc.clause(-act, *lits)
        started = time.monotonic()
        reached = enc.sat([act])
        out[drop] = {"reached": reached, "seconds": round(time.monotonic() - started, 1), "fronts_tested": len(lits)}
        enc.clause(-act)
        if not reached:
            break
    enc.solver.delete()
    return {"blocks": blocks, "drops": out, "variables": enc.count}


def cycle_repeats(residue: int, word: tuple[int, ...], leaf: Leaf, repeats: int, shift: int = -7,
                  core_width: int | None = None) -> dict:
    """Whether some tail realizes the gate path of the leaf, repeated the given number of times with the
    front shifted by shift each period (a cycle of the exact gate automaton run that many times), with the
    tail free or zero beyond core_width cells. One satisfiability query."""
    blocks = len(leaf.fronts) - 1
    period = 4 * blocks
    enc = Encoding(residue, word, left=shift * (repeats + 1) - 16)
    if core_width is not None:
        for s in range(core_width + 1, core_width + 2 + period * repeats + 8):
            enc.clause(-enc.cell(0, s))
    assumptions = []
    gate_at = {}
    done = 0
    for g in leaf.gates:
        done += g.blocks
        gate_at[done] = g
    for i in range(repeats):
        for j in range(1, blocks + 1):
            t = period * i + 4 * j
            f = leaf.fronts[j] + shift * i
            assumptions.append(enc.front(t, f))
            r = (residue + f) % 7
            g = gate_at.get(j)
            if g is not None:
                assumptions += [enc.cell(t, f + k) if g.word[k - 1] else -enc.cell(t, f + k) for k in range(1, 5)]
                if r == 3:
                    assumptions.append(enc.entry(t, f))
            elif r == 3:
                assumptions.append(-enc.entry(t, f))
    started = time.monotonic()
    ok = enc.sat(assumptions)
    tail = None
    if ok:
        model = set(enc.solver.get_model())
        width = max(s for (t, s) in enc.cells if t == 0)
        tail = "".join("." if (0, s) not in enc.cells else "1" if enc.cells[(0, s)] in model else "0"
                       for s in range(1, width + 1))
    enc.solver.delete()
    return {"repeats": repeats, "blocks": blocks * repeats, "core_width": core_width, "realized": ok,
            "seconds": round(time.monotonic() - started, 1), "variables": enc.count, "tail": tail}


def glider(period_blocks: int, shift: int, spatial_period: int, aperiodic_width: int, residue: int = 4) -> dict:
    """Whether some tail, periodic in space with the given period beyond aperiodic_width cells, has its
    whole difference field periodic in the frame that moves by shift every period_blocks blocks:
    d(P, s) = d(0, s + |shift|) for every site s. Such a tail descends forever. The spatial period is a
    multiple of seven and the time period a multiple of four, so the lattice pairs repeat with them, and
    the periodic region at time P depends only on the periodic region at time zero, so the identity is
    imposed on one spatial period beyond the aperiodic cells and holds everywhere to the right by
    periodicity. One satisfiability query, with the front at site 0 and a free word."""
    assert spatial_period % 7 == 0 and shift < 0 and shift % 7 == 0
    P = 4 * period_blocks
    enc = Encoding(residue, (), left=shift - 16)
    start = aperiodic_width + 1
    for s in range(start + spatial_period, start + spatial_period + P + spatial_period + 8):
        a, b = enc.cell(0, s), enc.cell(0, s - spatial_period)
        enc.clause(-a, b), enc.clause(a, -b)
    for s in range(enc.left, start + P + spatial_period + 1):
        a, b = enc.cell(P, s), enc.cell(0, s - shift)
        enc.clause(-a, b), enc.clause(a, -b)
    started = time.monotonic()
    ok = enc.sat([])
    tail = None
    if ok:
        model = set(enc.solver.get_model())
        tail = "".join("1" if enc.cells[(0, s)] in model else "0" for s in range(1, start + spatial_period))
    enc.solver.delete()
    return {"period_blocks": period_blocks, "shift": shift, "spatial_period": spatial_period,
            "aperiodic_width": aperiodic_width, "realized": ok, "seconds": round(time.monotonic() - started, 1),
            "variables": enc.count, "tail": tail}


def leaf_key(gates) -> tuple:
    return tuple((g.response, g.walk, g.residue, g.word, g.site, g.blocks) for g in gates)


def agrees_with_refinement(depth: int, max_cells: int, states: tuple[str, ...], first_fall: bool) -> dict:
    """The SAT enumeration and the prefix refinement return the same gate paths, with the same capture
    flags, from the given states through the given depth."""
    out = {}
    for state in states:
        residue, word = dg.parse_state(state)
        exact, opens = dg.refine(dg.geometry(depth, max_cells), residue, word, depth, max_cells, first_fall)
        assert not opens, (state, depth, len(opens))
        tree = {(leaf_key(p.gates), p.captured) for _, p in exact}
        leaves, enc = enumerate_paths(residue, word, depth, first_fall)
        sat = {(leaf_key(l.gates), l.captured) for l in leaves}
        assert tree == sat, (state, depth, sorted(tree - sat)[:2], sorted(sat - tree)[:2])
        out[state] = {"depth": depth, "paths": len(sat), "refinement_leaves": len(exact), "sat_calls": enc.calls}
    return out


def agrees_with_transfer() -> dict:
    """At depth one from every entry state the SAT enumeration returns exactly the outcome rows of the
    transfer relation of section 98."""
    transfer, _ = gt.transfer_relation()
    rows = 0
    for state, rec in transfer.items():
        residue, word = dg.parse_state(state)
        leaves, _ = enumerate_paths(residue, word, 1)
        sat = {(l.gates[0].response, l.gates[0].walk, l.gates[0].residue, l.gates[0].word, l.gates[0].site, l.gates[0].blocks)
               for l in leaves}
        table = {(o["response"], tuple(o["walk"]), o["entry_residue"], tuple(int(c) for c in o["word"]), o["site"], o["blocks"])
                 for o in rec["outcomes"]}
        assert sat == table, (state, sorted(sat - table)[:2], sorted(table - sat)[:2])
        rows += len(table)
    return {"states": len(transfer), "outcome_rows": rows, "agrees": True}


def summarize(leaves: list[Leaf], enc: Encoding, seconds: float) -> dict:
    paths: dict[str, dict] = {}
    for leaf in leaves:
        name = " ".join(f"{b}{c:+d}>{s}" for b, c, s in leaf.path) + (" captured" if leaf.captured else "")
        rec = paths.setdefault(name, {"captured": leaf.captured, "final_index": leaf.final_index,
                                      "lowest_index": leaf.lowest_index, "variants": 0})
        rec["variants"] += 1
    later_falls: dict[str, int] = {}
    for leaf in leaves:
        for i, g in enumerate(leaf.gates):
            if i and g.index_change < 0:
                key = f"{leaf.gates[i - 1].state} {g.response}{g.index_change:+d}"
                later_falls[key] = later_falls.get(key, 0) + 1
    return {"seconds": round(seconds, 1), "sat_calls": enc.calls, "variables": enc.count,
            "leaves": len(leaves), "captured_leaves": sum(1 for l in leaves if l.captured),
            "later_falls": dict(sorted(later_falls.items())),
            "paths": len(paths),
            "lowest_index": min((l.lowest_index for l in leaves), default=0),
            "lowest_final_index": min((l.final_index for l in leaves), default=0),
            "leaves_reaching_index_minus_two": sum(1 for l in leaves if l.lowest_index <= -2),
            "final_index_histogram": {str(k): sum(1 for l in leaves if l.final_index == k)
                                      for k in sorted({l.final_index for l in leaves})},
            "path_list": dict(sorted(paths.items(), key=lambda kv: (kv[1]["lowest_index"], kv[1]["final_index"], kv[0])))}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--states", default=",".join(dg.FALL_STATES))
    ap.add_argument("--depths", default="2,3,4")
    ap.add_argument("--first-fall", action="store_true")
    ap.add_argument("--check-depth", type=int, default=3, help="depth through which the refinement cross-check runs")
    ap.add_argument("--horizons", default="12,20,28,40,52,64", help="block horizons of the lowest-index queries")
    ap.add_argument("--deepest", type=int, default=7)
    ap.add_argument("--repeats", type=int, default=5, help="repetitions of the three-gate cycle to test")
    ap.add_argument("--output", default="gate-path-sat-verification.json")
    args = ap.parse_args()
    states = tuple(args.states.split(","))
    depths = tuple(int(d) for d in args.depths.split(","))
    started = time.monotonic()
    transfer_check = agrees_with_transfer()
    print(json.dumps({"transfer_check": transfer_check, "seconds": round(time.monotonic() - started, 1)}), flush=True)
    checks = {}
    for depth in range(1, args.check_depth + 1):
        started = time.monotonic()
        checks[depth] = agrees_with_refinement(depth, 48, states, args.first_fall)
        print(json.dumps({"refinement_check": checks[depth], "seconds": round(time.monotonic() - started, 1)}), flush=True)
    game = {}
    for state in states:
        residue, word = dg.parse_state(state)
        game[state] = {}
        for depth in depths:
            started = time.monotonic()
            leaves, enc = enumerate_paths(residue, word, depth, args.first_fall)
            game[state][depth] = summarize(leaves, enc, time.monotonic() - started)
            print(json.dumps({"state": state, "depth": depth, **{k: v for k, v in game[state][depth].items()
                                                                   if k not in ("path_list", "final_index_histogram")}}), flush=True)
            enc.solver.delete()
    leaves, enc = enumerate_paths(4, (0, 0, 1, 1), 3, first_fall=True)
    enc.solver.delete()
    cycle_leaf = [l for l in leaves if not l.captured and l.gates[-1].site == -7 and
                  [g.state for g in l.gates] == ["4:0010", "4:0001", "4:0011"]]
    assert len(cycle_leaf) == 1, len(cycle_leaf)
    cycle = {"gates": [(g.response, list(g.walk), g.state, g.site) for g in cycle_leaf[0].gates],
             "fronts": list(cycle_leaf[0].fronts), "repeats": {}, "minimal_core_width": {}}
    for m in range(1, args.repeats + 1):
        r = cycle_repeats(4, (0, 0, 1, 1), cycle_leaf[0], m)
        cycle["repeats"][m] = {k: v for k, v in r.items() if k != "tail"} | {"tail": (r["tail"] or "")[:8 * m + 8]}
        print(json.dumps({"cycle_repeats": cycle["repeats"][m]}), flush=True)
        if not r["realized"]:
            break
        low, high = 0, 120
        assert cycle_repeats(4, (0, 0, 1, 1), cycle_leaf[0], m, core_width=high)["realized"]
        while low < high:
            middle = (low + high) // 2
            if cycle_repeats(4, (0, 0, 1, 1), cycle_leaf[0], m, core_width=middle)["realized"]:
                high = middle
            else:
                low = middle + 1
        cycle["minimal_core_width"][m] = {"width": low, "core": cycle_repeats(4, (0, 0, 1, 1), cycle_leaf[0], m, core_width=low)["tail"][:low]}
        print(json.dumps({"cycle_minimal_core_width": {m: cycle["minimal_core_width"][m]}}), flush=True)
    horizons = {}
    for state in states:
        residue, word = dg.parse_state(state)
        horizons[state] = {}
        for blocks in (int(x) for x in args.horizons.split(",") if x):
            horizons[state][blocks] = lowest_index_within(residue, word, blocks, args.deepest)
            print(json.dumps({"state": state, "lowest_index_within": horizons[state][blocks]}), flush=True)
    report = {
        "status": "passed",
        "scope": "Gate paths realized by some tail, enumerated exactly by SAT from the fall states through several "
                 "gates after the fall, cross-checked against the transfer relation at depth one and the prefix "
                 "refinement through the checked depth; the repetitions of the three-gate descent cycle and the core "
                 "width each needs; the lowest index some tail reaches within a block horizon.",
        "parameters": {"states": states, "depths": depths, "first_fall": args.first_fall, "check_depth": args.check_depth,
                       "horizons": args.horizons, "deepest": args.deepest, "repeats": args.repeats},
        "transfer_check": transfer_check, "refinement_checks": checks, "game": game, "cycle": cycle, "horizons": horizons,
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "gate_path_sat.py", "test_gate_path_sat.py", "descent_game.py", "test_descent_game.py",
                                "gate_transfer.py", "gate_block.py", "lattice_frame.py", "zero_suffix.py", "survivors.py")
                   if (HERE / name).exists()},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    (HERE / args.output).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
