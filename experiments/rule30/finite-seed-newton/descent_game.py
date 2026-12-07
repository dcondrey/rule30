"""The descent game after the two unpaid falls: the gate transfer of section 98 iterated over several
gates with the prefix refined until every gate on the way is decided, so that each leaf records, for every
tail of its prefix, the whole gate path (responses, index changes, entry words) or its capture.

A residue-4 entry is captured when the ten cells beside the front form one of the eight X cap words with a
residue-4 front (all begin 000011); cap closure keeps the fourteen-cell window a cap word for every tail
(lattice_frame.x_classes), so the orbit is in the X cycle from there on and the index never moves again.
Leaves are not refined past a capture.

The field engine is an independent copy of gate_transfer's with a wider geometry (the front may retreat
seven cells per fall and the prefixes grow with the depth); it is checked against gate_transfer.step on the
narrow geometry before anything else runs."""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random
import time

import gate_transfer as gt
from lattice_frame import lattice
from survivors import CAP_PATH
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
CAPTURE_PREFIX = (0, 0, 0, 0, 1, 1)   # the six cells beside a residue-4 front of every X cap word of that residue
RESIDUE_6_CAPTURE_PREFIX = (0, 1, 1, 1)


def _cap_words() -> dict[int, frozenset[tuple[int, ...]]]:
    """The X cap words as difference cells beside their phase-zero front, by the front's residue: row site j of
    the normalized core is lattice site j + 1, so d_j = c_j XOR Lambda_{j+1}(0)."""
    beside: dict[int, set[tuple[int, ...]]] = {}
    for c in sorted(cap_states()):
        d = [((c >> j) & 1) ^ lattice(j + 1, 0) for j in range(14)]
        f = d.index(1)
        beside.setdefault((f + 1) % 7, set()).add(tuple(d[f + 1:]))
    return {residue: frozenset(words) for residue, words in beside.items()}


CAP_WORDS = _cap_words()
CAPTURE_WORDS = CAP_WORDS[4]            # eight words on ten cells
RESIDUE_6_CAPTURE_WORDS = CAP_WORDS[6]  # seven words on eight cells
NEGATIVE_CYCLE_STATES = ("4:0000", "4:0001", "4:0010", "4:0011")
FALL_STATES = ("4:0011", "4:0001")
BASE = 700          # multiple of seven: absolute site of the start front is BASE + residue
MAX_BLOCKS = 8      # at most eight blocks between consecutive gate entries (section 45, gate_transfer)


class Field:
    """Three-valued bit-parallel difference field: bit off + s is site s, the start front is site 0, the
    lattice lies on the sites down to -off and the cells beyond span - off are unknown."""

    def __init__(self, off: int, span: int) -> None:
        self.off, self.span = off, span
        self.full = (1 << span) - 1
        self.masks = {residue: self._masks(residue) for residue in range(7)}

    def _masks(self, residue: int) -> list[tuple[int, int, int, int]]:
        out = []
        for phase in range(4):
            m = {(0, 0): 0, (1, 0): 0, (0, 1): 0, (1, 1): 0}
            for bit in range(self.span):
                s = bit - self.off
                m[(lattice(residue + s, phase), lattice(residue + s + 1, phase))] |= 1 << bit
            out.append((m[(0, 0)], m[(1, 0)], m[(0, 1)], m[(1, 1)]))
        return out

    def step(self, zero: int, one: int, phase: int, residue: int) -> tuple[int, int]:
        m00, m10, m01, m11 = self.masks[residue][phase]
        a0, a1 = zero, one
        b0, b1 = zero >> 1, one >> 1
        h1 = (m00 & (a1 | b1)) | (m10 & (a1 & b0)) | (m01 & (a0 & b1)) | (m11 & (a1 & b1))
        h0 = (m00 & (a0 & b0)) | (m10 & (a0 | b1)) | (m01 & (a1 | b0)) | (m11 & (a0 | b0))
        p0, p1 = (zero << 1) | 1, one << 1
        return ((p0 & h0) | (p1 & h1)) & self.full, ((p0 & h1) | (p1 & h0)) & self.full

    def initial(self, bits: tuple[int | None, ...], tail_known: bool = False) -> tuple[int, int]:
        """Front at site 0 with the cells 1..n given by bits (None leaves a cell unknown); beyond them
        unknown, or known zero when tail_known."""
        zero = (1 << self.off) - 1
        one = 1 << self.off
        for i, bit in enumerate(bits):
            if bit is None:
                continue
            if bit:
                one |= 1 << (self.off + 1 + i)
            else:
                zero |= 1 << (self.off + 1 + i)
        if tail_known:
            zero |= self.full ^ ((1 << (self.off + 1 + len(bits))) - 1)
        return zero, one

    def front(self, zero: int, one: int) -> int | None:
        if not one:
            return None
        low = one & -one
        if (low - 1) & ~zero:
            return None
        return low.bit_length() - 1 - self.off

    def cell(self, zero: int, one: int, site: int) -> int | None:
        bit = 1 << (self.off + site)
        if zero & bit:
            return 0
        if one & bit:
            return 1
        return None

    def cells(self, zero: int, one: int, site: int, count: int) -> tuple[int | None, ...]:
        return tuple(self.cell(zero, one, site + i) for i in range(count))


def geometry(depth: int, max_cells: int) -> Field:
    off = 48 + 7 * depth
    return Field(off, off + max_cells + 14 * depth + 4 * MAX_BLOCKS + 24)


@dataclass(frozen=True)
class Gate:
    response: int
    walk: tuple[int, ...]
    residue: int
    word: tuple[int, ...]
    site: int                  # entry front relative to the start front
    blocks: int                # blocks from the previous entry
    index_change: int
    window: tuple[int | None, ...]   # the cells beside the entry front, known or unknown, trailing unknowns dropped

    @property
    def state(self) -> str:
        return f"{self.residue}:{gt.word_str(self.word)}"


@dataclass(frozen=True)
class GatePath:
    exact: bool
    gates: tuple[Gate, ...]
    captured: bool             # the last gate is a captured residue-4 entry

    @property
    def index_changes(self) -> tuple[int, ...]:
        return tuple(g.index_change for g in self.gates)

    @property
    def final_index(self) -> int:
        return sum(self.index_changes)

    @property
    def lowest_index(self) -> int:
        low = total = 0
        for change in self.index_changes:
            total += change
            low = min(low, total)
        return low

    @property
    def falls(self) -> int:
        return sum(1 for change in self.index_changes if change < 0)


def index_of(residue: int, site: int) -> int:
    return (BASE + residue + site - 1) // 7


def window(field: Field, zero: int, one: int, site: int, limit: int) -> tuple[int | None, ...]:
    out = list(field.cells(zero, one, site + 1, limit))
    while out and out[-1] is None:
        out.pop()
    return tuple(out)


def pattern_str(cells: tuple[int | None, ...]) -> str:
    return "".join("?" if c is None else str(c) for c in cells)


def run_path(field: Field, residue: int, bits: tuple[int, ...], depth: int, max_blocks: int = MAX_BLOCKS,
             tail_known: bool = False, window_limit: int = 10) -> GatePath:
    """Follow the front from a gate entry at the given residue through the next depth gate entries, or to a
    capture. Not exact when some front, entry decision or entry word on the way is undetermined."""
    zero, one = field.initial(bits, tail_known)
    gates: list[Gate] = []
    previous_index, previous_t = index_of(residue, 0), 0
    moves: list[int] = []
    fronts = [0]
    for t in range(1, 4 * (max_blocks * depth + 1) + 1):
        zero, one = field.step(zero, one, (t - 1) % 4, residue)
        f = field.front(zero, one)
        if f is None:
            return GatePath(False, tuple(gates), False)
        fronts.append(f)
        if t % 4:
            continue
        moves.append(f - fronts[t - 4])
        r = (residue + f) % 7
        if r == 3:
            c1, c2 = field.cell(zero, one, f + 1), field.cell(zero, one, f + 2)
            if c1 == 1 or c2 == 1:
                entry = False
            elif c1 is None or c2 is None:
                return GatePath(False, tuple(gates), False)
            else:
                entry = True
        else:
            entry = r == 4
        if not entry:
            if len(moves) > max_blocks:
                raise AssertionError(f"no entry within {max_blocks} blocks from residue {residue}: {bits} after {gates}")
            continue
        word = field.cells(zero, one, f + 1, 4)
        if any(c is None for c in word):
            return GatePath(False, tuple(gates), False)
        index = index_of(residue, f)
        seen = window(field, zero, one, f, max(window_limit, 10))
        gates.append(Gate(moves[0], tuple(moves[1:]), r, word, f, (t - previous_t) // 4, index - previous_index, seen[:window_limit]))
        moves, previous_index, previous_t = [], index, t
        if r == 4 and seen[:10] in CAPTURE_WORDS:
            return GatePath(True, tuple(gates), True)
        if len(gates) == depth:
            return GatePath(True, tuple(gates), False)
    raise AssertionError(f"no {depth} entries within {max_blocks} blocks each from residue {residue}: {bits}")


def split(bits: tuple[int | None, ...]) -> tuple[tuple[int | None, ...], tuple[int | None, ...]]:
    """The two refinements of a pattern: its leftmost unknown cell set, or a cell appended when it has none."""
    if None in bits:
        i = bits.index(None)
        return bits[:i] + (0,) + bits[i + 1:], bits[:i] + (1,) + bits[i + 1:]
    return bits + (0,), bits + (1,)


def refine(field: Field, residue: int, start: tuple[int | None, ...], depth: int, max_cells: int,
           first_fall: bool = False, window_limit: int = 10) -> tuple[list, list]:
    """Split the pattern cell by cell, the leftmost unknown cell first and then the cell after the last one,
    until the run is exact through depth gates or captured; patterns still open at max_cells are returned
    apart. The exact leaves partition the tails of the start pattern. With first_fall, a pattern whose first
    gate is decided and is not a fall is dropped with its whole subtree (every tail of it has that first
    gate), so the leaves partition the tails that fall first."""
    exact, opens = [], []
    stack = [tuple(start)]
    while stack:
        bits = stack.pop()
        out = run_path(field, residue, bits, depth, window_limit=window_limit)
        if first_fall and out.gates and out.gates[0].index_change >= 0:
            continue
        if out.exact:
            exact.append((bits, out))
        elif len(bits) >= max_cells and None not in bits:
            opens.append((bits, out))
        else:
            stack.extend(split(bits))
    return exact, opens


def parse_state(state: str) -> tuple[int, tuple[int, ...]]:
    residue, word = state.split(":")
    return int(residue), tuple(int(c) for c in word)


def engine_agrees_with_gate_transfer(samples: int = 2000, seed: int = 98) -> dict:
    """On gate_transfer's own geometry the copied engine returns the same masks from random three-valued
    states at every phase and residue, and the same gate path through one gate as gate_transfer.run on
    every entry word's exact leaves."""
    field = Field(gt.OFF, gt.SPAN)
    assert field.masks == gt.MASKS
    rng = random.Random(seed)
    checked = 0
    for _ in range(samples):
        zero = rng.getrandbits(gt.SPAN)
        one = rng.getrandbits(gt.SPAN) & ~zero
        phase, residue = rng.randrange(4), rng.randrange(7)
        assert field.step(zero, one, phase, residue) == gt.step(zero, one, phase, residue)
        checked += 1
    leaves = 0
    for residue, words in ((4, gt.RESIDUE_4_WORDS), (3, gt.RESIDUE_3_WORDS)):
        for word in words:
            for bits, out in gt.refine(residue, word)[0]:
                path = run_path(field, residue, bits, 1)
                g = path.gates[0]
                assert path.exact and (g.response, g.walk, g.residue, g.word, g.site, g.blocks) == \
                    (out.response, out.walk, out.residue, out.word, out.site, out.blocks), (residue, bits)
                assert g.index_change == out.index_change(residue)
                leaves += 1
    return {"random_steps": checked, "one_gate_leaves": leaves, "agrees": True}


def capture_word_lemma() -> dict:
    """The X cap words have a phase-zero front at residue 4 (eight words, the ten cells beside the front all
    beginning 000011) or at residue 6 (seven words, eight cells beginning 0111) and at no other residue. Cap
    closure (lattice_frame.x_classes: every exterior maps the window into the cap words) makes each a
    capture for every tail. The three-valued run from each residue-4 cap word, refined until decided, moves
    +2 to residue 6 with a residue-6 cap word beside the front and -2 back in place onto a residue-4 cap
    word: the X cycle, index change zero, on every leaf."""
    assert set(CAP_WORDS) == {4, 6}
    assert len(CAPTURE_WORDS) == 8 and all(len(w) == 10 and w[:6] == CAPTURE_PREFIX for w in CAPTURE_WORDS)
    assert len(RESIDUE_6_CAPTURE_WORDS) == 7 and all(len(w) == 8 and w[:4] == RESIDUE_6_CAPTURE_PREFIX
                                                     for w in RESIDUE_6_CAPTURE_WORDS)
    field = geometry(2, 32)

    def status(bits: tuple[int, ...]) -> bool | None:
        zero, one = field.initial(bits)
        fronts = []
        words = []
        for t in range(1, 9):
            zero, one = field.step(zero, one, (t - 1) % 4, 4)
            f = field.front(zero, one)
            if f is None:
                return None
            fronts.append(f)
            if t == 4:
                words.append(field.cells(zero, one, f + 1, 8))
            if t == 8:
                words.append(field.cells(zero, one, f + 1, 10))
        if any(c is None for w in words for c in w):
            return None
        return fronts[3] == 2 and fronts[7] == 0 and words[0] in RESIDUE_6_CAPTURE_WORDS and words[1] in CAPTURE_WORDS

    leaves, longest = 0, 0
    for word in sorted(CAPTURE_WORDS):
        stack = [word]
        while stack:
            bits = stack.pop()
            s = status(bits)
            assert s is not False, bits
            if s:
                leaves += 1
                longest = max(longest, len(bits))
            else:
                assert len(bits) < 32, bits
                stack.append(bits + (1,))
                stack.append(bits + (0,))
    return {"residue_4_cap_words": sorted(gt.word_str(w) for w in CAPTURE_WORDS),
            "residue_4_common_prefix": gt.word_str(CAPTURE_PREFIX),
            "residue_6_cap_words": sorted(gt.word_str(w) for w in RESIDUE_6_CAPTURE_WORDS),
            "residue_6_common_prefix": gt.word_str(RESIDUE_6_CAPTURE_PREFIX),
            "x_cycle_leaves": leaves, "x_cycle_longest_deciding_prefix": longest}


def automaton_paths(edges: list[dict], state: str, depth: int) -> set[tuple]:
    by_from: dict[str, list[dict]] = {}
    for e in edges:
        by_from.setdefault(e["from"], []).append(e)
    paths = {()}
    frontier = [((), state)]
    out = set()
    for _ in range(depth):
        nxt = []
        for path, node in frontier:
            for e in by_from.get(node, ()):
                nxt.append((path + ((e["response"], e["index_change"], e["to"]),), e["to"]))
        frontier = nxt
    for path, _ in frontier:
        out.add(path)
    return out


def descent(states: tuple[str, ...], depths: tuple[int, ...], max_cells: int, edges: list[dict],
            first_fall: bool = False) -> dict:
    """For each start state and depth, the refined gate paths through that many gates over every tail, or
    over every tail whose first gate is a fall."""
    report = {}
    for state in states:
        residue, word = parse_state(state)
        report[state] = {}
        for depth in depths:
            field = geometry(depth, max_cells)
            started = time.monotonic()
            exact, opens = refine(field, residue, word, depth, max_cells, first_fall)
            elapsed = time.monotonic() - started
            captured = [(b, p) for b, p in exact if p.captured]
            full = [(b, p) for b, p in exact if not p.captured]
            realized = {}
            for bits, path in exact:
                key = tuple((g.response, g.index_change, g.state) for g in path.gates)
                rec = realized.setdefault(key, {"prefixes": 0, "deciding_cells": [len(bits), len(bits)], "captured": path.captured,
                                                "final_index": path.final_index, "lowest_index": path.lowest_index, "falls": path.falls,
                                                "shortest_prefix": gt.word_str(bits)})
                rec["prefixes"] += 1
                rec["deciding_cells"] = [min(rec["deciding_cells"][0], len(bits)), max(rec["deciding_cells"][1], len(bits))]
                if len(bits) < len(rec["shortest_prefix"]):
                    rec["shortest_prefix"] = gt.word_str(bits)
            lowest = min((p.lowest_index for _, p in exact), default=0)
            final_low = min((p.final_index for _, p in exact), default=0)
            two_falls = [(b, p) for b, p in exact if p.falls >= 2]
            depth_two = [(b, p) for b, p in exact if p.lowest_index <= -2]
            abstract = automaton_paths(edges, state, depth)
            if first_fall:
                abstract = {p for p in abstract if p[0][1] < 0}
            realized_full = {k for k, v in realized.items() if not v["captured"]}
            assert realized_full <= abstract, sorted(realized_full - abstract)[:3]
            unrealized = sorted(abstract - realized_full)
            unrealized_low = [p for p in unrealized if sum(c for _, c, _ in p) < 0]
            report[state][depth] = {
                "max_cells": max_cells, "first_fall": first_fall, "seconds": round(elapsed, 2),
                "leaves": len(exact), "captured_leaves": len(captured), "open_prefixes": len(opens),
                "max_deciding_cells": max((len(b) for b, _ in exact), default=0),
                "paths_realized": len(realized), "paths_realized_uncaptured": len(realized_full),
                "automaton_paths": len(abstract), "automaton_paths_unrealized": len(unrealized),
                "automaton_negative_paths_unrealized": len(unrealized_low),
                "lowest_index_over_leaves": lowest, "lowest_final_index": final_low,
                "leaves_with_two_falls": len(two_falls), "leaves_reaching_index_minus_two": len(depth_two),
                "final_index_histogram": {str(k): sum(1 for _, p in exact if p.final_index == k)
                                          for k in sorted({p.final_index for _, p in exact})},
                "paths": {" ".join(f"{b}{c:+d}>{s}" for b, c, s in k): v for k, v in
                          sorted(realized.items(), key=lambda kv: (kv[1]["lowest_index"], kv[1]["final_index"], kv[0]))},
                "unrealized_negative_paths": [" ".join(f"{b}{c:+d}>{s}" for b, c, s in p) for p in unrealized_low],
                "open_examples": [gt.word_str(b) for b, _ in opens[:5]],
            }
            print(json.dumps({"state": state, "depth": depth, **{k: v for k, v in report[state][depth].items()
                                                                   if k not in ("paths", "unrealized_negative_paths", "final_index_histogram")}}), flush=True)
    return report


def refined_automaton(limit: int, max_cells: int, starts: tuple[str, ...] = ()) -> dict:
    """The gate automaton on refined states (residue, the limit cells beside the entry front, each known or
    unknown), reached from the twenty entry states by one-gate refinement: every leaf of a state's refinement
    is an edge to the state of the window beside the next entry front. Knowledge beyond limit is discarded
    and an unknown cell is split whichever way the tail has it, so the automaton is a sound abstraction, the
    gate sequence of every orbit being one of its paths, while an edge may be realized by no tail when a split
    cell was correlated with others. A residue-4 state whose window begins with an X cap word is captured and
    absorbing. Reports the states, the edges, the negative cycles (Bellman-Ford, one cycle exhibited) and,
    when there is none, the lowest index reachable from any entry word."""
    field = geometry(1, max_cells)
    starts = starts or tuple(f"{r}:{gt.word_str(w)}" for r, words in ((4, gt.RESIDUE_4_WORDS), (3, gt.RESIDUE_3_WORDS)) for w in words)
    queue = deque(parse_state(s) for s in starts)
    edges: dict[tuple[int, tuple[int | None, ...]], dict] = {}
    captured: set = set()
    leaves = 0
    while queue:
        state = queue.popleft()
        if state in edges or state in captured:
            continue
        residue, pattern = state
        if residue == 4 and pattern[:10] in CAPTURE_WORDS:
            captured.add(state)
            continue
        exact, opens = refine(field, residue, pattern, 1, max_cells, window_limit=limit)
        assert not opens, (state, len(opens), [pattern_str(b) for b, _ in opens[:3]])
        out: dict = {}
        for bits, path in exact:
            g = path.gates[0]
            nxt = (g.residue, g.window)
            key = (g.response, g.index_change, nxt)
            out[key] = out.get(key, 0) + 1
            leaves += 1
        edges[state] = out
        for _, _, nxt in out:
            if nxt not in edges and nxt not in captured:
                queue.append(nxt)
    states = sorted(edges) + sorted(captured)
    order = {st: i for i, st in enumerate(states)}
    n = len(states)
    # Bellman-Ford from a virtual source at distance zero to every state: a negative cycle exists iff the
    # distances still relax on the n-th pass; the lowest index reachable is otherwise the least distance.
    dist = [0] * n
    parent = [-1] * n
    relaxed_last = -1
    for _ in range(n):
        changed = False
        for st, out in edges.items():
            u = order[st]
            for (_, change, nxt), _ in out.items():
                v = order[nxt]
                if dist[u] + change < dist[v]:
                    dist[v] = dist[u] + change
                    parent[v] = u
                    changed = True
                    relaxed_last = v
        if not changed:
            break
    negative = changed
    cycle = None
    if negative:
        v = relaxed_last
        for _ in range(n):
            v = parent[v]
        seen, path = [], v
        while path not in seen:
            seen.append(path)
            path = parent[path]
        start = seen.index(path)
        cyc = seen[start:][::-1]
        cycle = [f"{states[i][0]}:{pattern_str(states[i][1])}" for i in cyc] + [f"{states[cyc[0]][0]}:{pattern_str(states[cyc[0]][1])}"]
    fall_edges = sum(1 for out in edges.values() for (_, change, _) in out if change < 0)
    rise_edges = sum(1 for out in edges.values() for (_, change, _) in out if change > 0)
    return {"limit": limit, "max_cells": max_cells, "states": n, "captured_states": len(captured),
            "edges": sum(len(out) for out in edges.values()), "leaves": leaves,
            "fall_edges": fall_edges, "rise_edges": rise_edges,
            "longest_state_window": max(len(st[1]) for st in states),
            "states_with_unknown_cells": sum(1 for st in states if None in st[1]),
            "negative_cycle": negative, "negative_cycle_example": cycle,
            "lowest_index_from_any_entry": None if negative else min(dist),
            "edge_list": [{"from": f"{st[0]}:{pattern_str(st[1])}", "response": b, "index_change": c,
                           "to": f"{nxt[0]}:{pattern_str(nxt[1])}", "prefixes": k}
                          for st, out in edges.items() for (b, c, nxt), k in out.items()]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--states", default=",".join(FALL_STATES))
    ap.add_argument("--depths", default="1,2")
    ap.add_argument("--max-cells", type=int, default=48)
    ap.add_argument("--output", default="descent-game-verification.json")
    ap.add_argument("--all-tails", action="store_true", help="keep every tail, not only those whose first gate is a fall")
    ap.add_argument("--refined", default="6,10,14,16", help="window limits of the refined automata to build, comma-separated")
    ap.add_argument("--no-tree", action="store_true", help="skip the depth trees")
    args = ap.parse_args()
    states = tuple(args.states.split(","))
    depths = tuple(int(d) for d in args.depths.split(","))
    engine = engine_agrees_with_gate_transfer()
    capture = capture_word_lemma()
    transfer, _ = gt.transfer_relation()
    automaton = gt.gate_automaton(transfer)
    game = {} if args.no_tree else descent(states, depths, args.max_cells, automaton["edge_list"], not args.all_tails)
    refined = {}
    for limit in (int(x) for x in args.refined.split(",") if x):
        started = time.monotonic()
        refined[limit] = refined_automaton(limit, max(args.max_cells, limit + 16))
        refined[limit]["seconds"] = round(time.monotonic() - started, 1)
        print(json.dumps({k: v for k, v in refined[limit].items() if k != "edge_list"}), flush=True)
    report = {
        "status": "passed",
        "scope": "The gate transfer of section 98 iterated through several gates from the fall states with the prefix refined "
                 "until every gate is decided or the orbit is captured; realized gate paths against the automaton's paths, "
                 "the lowest index reached, and the leaves forcing two falls.",
        "parameters": {"states": states, "depths": depths, "max_cells": args.max_cells, "max_blocks": MAX_BLOCKS,
                       "first_fall": not args.all_tails},
        "engine": engine, "capture": capture, "game": game, "refined": refined,
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "descent_game.py", "test_descent_game.py", "gate_transfer.py", "gate_block.py",
                                "lattice_frame.py", "zero_suffix.py", "survivors.py")
                   if (HERE / name).exists()},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    (HERE / args.output).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
