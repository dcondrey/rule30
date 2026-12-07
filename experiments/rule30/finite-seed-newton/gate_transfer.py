"""The transfer relation between gate entries of the lattice front: the wake of a gate-free walk, the
four-cell word beside the next entry from every entry word, the bound on the gate response, and the gate
automaton with its index changes and negative cycles.

The difference field d = x XOR Lambda(t) is run three-valued and bit-parallel: every cell is known zero,
known one or unknown, the cells beyond a prefix are unknown, and a block move, an entry decision or an entry
word is asserted only when the run determines it. Such a determination holds for every continuation of the
prefix, so a prefix whose run reaches the next gate entry decides the entry state for every tail; prefixes
are refined cell by cell until every one of them does."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random

from gate_block import X_LANDING, evolve, landing_rule, scan_front, walks
from lattice_frame import lattice
from survivors import CAP_PATH


HERE = Path(__file__).resolve().parent
OFF = 40           # bit of site 0, the front at the start; the lattice lies on the sites down to -OFF
MAX_BLOCKS = 8     # a residue-4 gate block is followed by at most six gate-free blocks (section 45)
MAX_CELLS = 32     # prefixes are refined to at most this many cells beside the front
SPAN = OFF + MAX_CELLS + 4 * MAX_BLOCKS + 24
FULL = (1 << SPAN) - 1
BASE = 70          # absolute site of the start front is BASE + residue; the lattice index is (site - 1) div 7
RESIDUE_4_WORDS = tuple((a, b, c, e) for a in (0, 1) for b in (0, 1) for c in (0, 1) for e in (0, 1))
RESIDUE_3_WORDS = tuple((0, 0, c, e) for c in (0, 1) for e in (0, 1))
WAKE_RESIDUES = (0, 1, 2, 3, 5, 6)
MAX_RESPONSE = {4: 13, 3: 14}
THREE_ONE_RETREAT = 9        # the (3,1) gate retreats at most nine cells, by the phase-3 lattice alone
TWO_ONE_LATTICE_RETREAT = 7  # the phase-2 lattice alone allows the (2,1) gate seven cells
TWO_ONE_RETREAT = 5          # over every tail it retreats two, three or five cells from residue 4, two from residue 3


def _masks(residue: int) -> list[tuple[int, int, int, int]]:
    """Per phase the masks M00, M10, M01, M11: bit OFF + s is set in M_xy when the lattice pair at sites
    s, s + 1 (sites counted from the start front, whose residue is given) is x, y at that phase."""
    out = []
    for phase in range(4):
        m = {(0, 0): 0, (1, 0): 0, (0, 1): 0, (1, 1): 0}
        for bit in range(SPAN):
            s = bit - OFF
            m[(lattice(residue + s, phase), lattice(residue + s + 1, phase))] |= 1 << bit
        out.append((m[(0, 0)], m[(1, 0)], m[(0, 1)], m[(1, 1)]))
    return out


MASKS = {residue: _masks(residue) for residue in range(7)}


def step(zero: int, one: int, phase: int, residue: int) -> tuple[int, int]:
    """One three-valued microstep of d_s' = d_{s-1} XOR h(d_s, d_{s+1}): known-zero and known-one masks in,
    known-zero and known-one masks out. h_00 = OR, h_10 = a AND NOT b, h_01 = NOT a AND b, h_11 = AND."""
    m00, m10, m01, m11 = MASKS[residue][phase]
    a0, a1 = zero, one
    b0, b1 = zero >> 1, one >> 1
    h1 = (m00 & (a1 | b1)) | (m10 & (a1 & b0)) | (m01 & (a0 & b1)) | (m11 & (a1 & b1))
    h0 = (m00 & (a0 & b0)) | (m10 & (a0 | b1)) | (m01 & (a1 | b0)) | (m11 & (a0 | b0))
    p0, p1 = (zero << 1) | 1, one << 1
    return ((p0 & h0) | (p1 & h1)) & FULL, ((p0 & h1) | (p1 & h0)) & FULL


def initial(bits: tuple[int, ...], tail_known: bool = False) -> tuple[int, int]:
    """Front at site 0 with the cells 1..n given by bits; beyond them unknown, or known zero when
    tail_known (the two-sided lattice with that core)."""
    zero = (1 << OFF) - 1
    one = 1 << OFF
    for i, bit in enumerate(bits):
        if bit:
            one |= 1 << (OFF + 1 + i)
        else:
            zero |= 1 << (OFF + 1 + i)
    if tail_known:
        zero |= FULL ^ ((1 << (OFF + 1 + len(bits))) - 1)
    return zero, one


def front(zero: int, one: int) -> int | None:
    """Site of the least known one when every cell left of it is known zero, else None."""
    if not one:
        return None
    low = one & -one
    if (low - 1) & ~zero:
        return None
    return low.bit_length() - 1 - OFF


def cell(zero: int, one: int, site: int) -> int | None:
    bit = 1 << (OFF + site)
    if zero & bit:
        return 0
    if one & bit:
        return 1
    return None


@dataclass(frozen=True)
class Outcome:
    exact: bool
    response: int | None             # the first block move, once determined
    walk: tuple[int, ...]            # the gate-free block moves after it
    residue: int | None              # entry residue, 3 or 4
    word: tuple[int, ...] | None     # the four cells beside the entry front
    blocks: int | None               # blocks from the start to the entry
    site: int | None                 # entry front relative to the start front
    shape: tuple[int, ...] = ()      # fronts at the first five phases, when determined

    def index_change(self, start_residue: int) -> int:
        start = BASE + start_residue
        return (start + self.site - 1) // 7 - (start - 1) // 7


def _open(moves: list[int], fronts: list[int]) -> Outcome:
    return Outcome(False, moves[0] if moves else None, tuple(moves[1:]), None, None, None, None, tuple(fronts[:5]))


def run(residue: int, bits: tuple[int, ...], max_blocks: int = MAX_BLOCKS, tail_known: bool = False) -> Outcome:
    """Follow the front from a phase-zero start at the given residue to the next gate entry: a phase-zero
    front at residue 4, or at residue 3 with the two cells beside it zero. The start itself is not
    examined, so a start at residue 4 or at a firing residue 3 is the entry whose transfer is computed and
    any other start is a landing whose wake is computed. Not exact when some front, entry decision or entry
    cell is undetermined by the prefix."""
    zero, one = initial(bits, tail_known)
    fronts = [0]
    moves: list[int] = []
    for t in range(1, 4 * max_blocks + 1):
        zero, one = step(zero, one, (t - 1) % 4, residue)
        f = front(zero, one)
        if f is None:
            return _open(moves, fronts)
        fronts.append(f)
        if t % 4:
            continue
        moves.append(f - fronts[t - 4])
        r = (residue + f) % 7
        if r == 3:
            c1, c2 = cell(zero, one, f + 1), cell(zero, one, f + 2)
            if c1 == 1 or c2 == 1:
                entry = False
            elif c1 is None or c2 is None:
                return _open(moves, fronts)
            else:
                entry = True
        else:
            entry = r == 4
        if entry:
            word = tuple(cell(zero, one, f + i) for i in range(1, 5))
            if any(c is None for c in word):
                return _open(moves, fronts)
            return Outcome(True, moves[0], tuple(moves[1:]), r, word, t // 4, f, tuple(fronts[:5]))
    raise AssertionError(f"no entry within {max_blocks} blocks from residue {residue}: {bits}")


def refine(residue: int, start: tuple[int, ...], max_cells: int = MAX_CELLS) -> tuple[list, list]:
    """Split the prefix cell by cell until the run is exact; prefixes still open at max_cells are returned
    apart. The exact leaves partition the tails of the start prefix."""
    exact, opens = [], []
    stack = [tuple(start)]
    while stack:
        bits = stack.pop()
        out = run(residue, bits)
        if out.exact:
            exact.append((bits, out))
        elif len(bits) >= max_cells:
            opens.append((bits, out))
        else:
            stack.append(bits + (1,))
            stack.append(bits + (0,))
    return exact, opens


def word_str(word) -> str:
    return "".join(map(str, word))


def engine_agrees_with_numbered_gates(cells: int = 10, microsteps: int = 8) -> dict:
    """With a known tail the three-valued run reproduces the fronts of the numbered-gate evolution of
    gate_block.evolve at every residue for every pattern on the cells beside the front."""
    checked = 0
    for residue in range(7):
        for pattern in range(1 << cells):
            bits = tuple((pattern >> k) & 1 for k in range(cells))
            fronts, _ = evolve(residue, pattern, cells, microsteps)
            zero, one = initial(bits, tail_known=True)
            for t in range(1, microsteps + 1):
                zero, one = step(zero, one, (t - 1) % 4, residue)
                f = front(zero, one)
                assert f is not None and f == fronts[t] - fronts[0], (residue, pattern, t)
            checked += 1
    return {"residues": 7, "pattern_cells": cells, "microsteps": microsteps, "runs": checked, "agrees": True}


def exactness_is_tail_independent(extensions: int = 20, tail_cells: int = 12, seed: int = 30) -> dict:
    """Every exact leaf of every entry state keeps its outcome under random extensions of its prefix."""
    rng = random.Random(seed)
    checked = 0
    for residue, words in ((4, RESIDUE_4_WORDS), (3, RESIDUE_3_WORDS)):
        for word in words:
            exact, _ = refine(residue, word)
            for bits, out in exact:
                for _ in range(extensions):
                    tail = tuple(rng.randrange(2) for _ in range(tail_cells))
                    again = run(residue, bits + tail, tail_known=True)
                    assert again.exact and (again.response, again.walk, again.residue, again.word) == \
                        (out.response, out.walk, out.residue, out.word), (residue, bits, tail)
                    checked += 1
    return {"extensions_per_leaf": extensions, "tail_cells": tail_cells, "extensions_checked": checked, "stable": True}


def retreat_bounds(cells: int = 14) -> dict:
    """At the pair (3,1) the lattice pairs right of the front read 11,11,11,11,11,10,01,11,11 and the scan
    d_{s-1} = h(d_s, d_{s+1}) cannot pass the ninth cell: passing the five AND pairs forces d = 1 through
    the sixth cell, the 10 pair then forces the seventh cell to 0, the 01 pair the eighth to 1, the next
    AND pair the ninth to 0, and the scan fails at the following AND pair. At (2,1) the pairs read
    00,01,10,00,01,11,10 and the scan cannot pass the seventh cell. Checked on every pattern."""
    out = {}
    for phase, bound in ((3, THREE_ONE_RETREAT), (2, TWO_ONE_LATTICE_RETREAT)):
        worst = max(scan_front(phase, 1, pattern, cells) for pattern in range(1 << cells))
        assert worst == bound, (phase, worst)
        pairs = ",".join(f"{lattice(1 + s, phase)}{lattice(2 + s, phase)}" for s in range(1, 10))
        out[f"({phase},1)"] = {"pattern_cells": cells, "lattice_pairs_right_of_front": pairs, "max_retreat_by_lattice": worst}
    return out


def block_shapes(transfer_leaves: dict) -> dict:
    """The fronts at the five phases of the gate block from each entry residue, over every tail, and the
    retreat of the (2,1) gate among them."""
    out = {}
    for residue, leaves in transfer_leaves.items():
        shapes = sorted({o.shape for _, o in leaves})
        two_one = sorted({sh[3] - sh[2] for sh in shapes if (residue + sh[2]) % 7 == 1 and sh[3] > sh[2]})
        out[residue] = {"shapes": shapes, "count": len(shapes), "two_one_retreats": two_one,
                        "max_two_one_retreat": max(two_one)}
    assert out[4]["two_one_retreats"] == [2, 3, 5] and out[3]["two_one_retreats"] == [2]
    assert out[4]["count"] == 20 and out[3]["count"] == 17
    return out


def residue_six_wake_proof() -> dict:
    """The gate-free block from a phase-zero front G at residue 6 reads no cell: the front advances three
    times, at (3,3) the cell d_{G-2}(3) = h_10(1, 1) = 0 denies the stay and h_11(0, .) = 0 denies a longer
    retreat, so the block ends at G-2 (residue 4). The two cells beside it are d_{G-1}(3) AND d_G(3) = 0,
    since d_{G-1}(3) = 1 XOR h_00(1, 0) = 0, and d_{G-1}(3) XOR (d_G(3) AND d_{G+1}(3)) with d_G(3) = NOT d_{G+1}(2)
    and d_{G+1}(3) = d_{G+1}(2) AND d_{G+2}(2), which vanishes. The three-valued run from the empty prefix
    determines the fronts and the first cell; the second needs the correlation through d_{G+1}(2), which
    three values do not carry, and is determined on every three-cell prefix."""
    zero, one = initial(())
    fronts = [0]
    for t in range(1, 5):
        zero, one = step(zero, one, (t - 1) % 4, 6)
        f = front(zero, one)
        assert f is not None
        fronts.append(f)
    assert fronts == [0, -1, -2, -3, -2], fronts
    assert cell(zero, one, -1) == 0 and cell(zero, one, 0) is None
    for pattern in range(8):
        zero, one = initial(tuple((pattern >> k) & 1 for k in range(3)))
        for t in range(1, 5):
            zero, one = step(zero, one, (t - 1) % 4, 6)
        assert front(zero, one) == -2 and cell(zero, one, -1) == 0 and cell(zero, one, 0) == 0, pattern
    return {"fronts": fronts, "first_cell_from_no_prefix": 0, "second_cell_on_every_three_cell_prefix": 0,
            "hand_proof": "d_{G-1}(4) = d_{G-1}(3) AND d_G(3) = 0; d_G(4) = d_{G-1}(3) XOR (d_G(3) AND d_{G+1}(3)) = "
                          "(NOT d_{G+1}(2)) AND d_{G+1}(2) AND d_{G+2}(2) = 0"}


def wake_relation(max_cells: int = MAX_CELLS) -> dict:
    """From a phase-zero landing at each residue other than 4 (at residue 3 with the gate not firing),
    the gate-free walk to the next entry and the words beside the entry front, over every tail."""
    table = {}
    for residue in WAKE_RESIDUES:
        starts = [(0, 1), (1, 0), (1, 1)] if residue == 3 else [()]
        by_walk: dict[tuple, dict] = {}
        for start in starts:
            exact, opens = refine(residue, start, max_cells=max_cells)
            assert not opens, (residue, start, len(opens))
            for bits, out in exact:
                key = (out.response, *out.walk)
                entry = by_walk.setdefault(key, {"entry_residue": out.residue, "site": out.site, "blocks": out.blocks,
                                                 "index_change": out.index_change(residue), "words": {},
                                                 "deciding_cells": [len(bits), len(bits)]})
                assert (entry["entry_residue"], entry["site"]) == (out.residue, out.site)
                entry["words"][word_str(out.word)] = entry["words"].get(word_str(out.word), 0) + 1
                entry["deciding_cells"] = [min(entry["deciding_cells"][0], len(bits)), max(entry["deciding_cells"][1], len(bits))]
        for entry in by_walk.values():
            words = sorted(entry["words"])
            forced = ""
            for i in range(4):
                if len({w[i] for w in words}) == 1:
                    forced += words[0][i]
                else:
                    break
            entry["forced_prefix"] = forced
            entry["words"] = {w: entry["words"][w] for w in words}
        realized = set(by_walk)
        table_walks = {tuple(w) for w in walks(residue) if w}
        assert realized <= table_walks, (residue, realized - table_walks)
        table[residue] = {"-".join(map(str, k)): v for k, v in sorted(by_walk.items())}
        missing = sorted(table_walks - realized)
        if missing:
            table[residue]["unrealized_walks"] = ["-".join(map(str, w)) for w in missing]
    return table


def transfer_relation(max_cells: int = MAX_CELLS) -> dict:
    """From every entry state (residue 4 with its sixteen words, residue 3 with its four firing words) the
    outcomes at the next entry: response, gate-free walk, entry residue and word, index change, with the
    number of deciding prefixes and their lengths. Every prefix resolves within max_cells."""
    table = {}
    leaves_by_residue: dict[int, list] = {4: [], 3: []}
    for residue, words in ((4, RESIDUE_4_WORDS), (3, RESIDUE_3_WORDS)):
        for word in words:
            exact, opens = refine(residue, word, max_cells=max_cells)
            assert not opens, (residue, word, len(opens))
            leaves_by_residue[residue] += exact
            outcomes: dict[tuple, dict] = {}
            for bits, out in exact:
                key = (out.response, out.walk, out.residue, out.word)
                rec = outcomes.setdefault(key, {"response": out.response, "walk": list(out.walk), "entry_residue": out.residue,
                                                "word": word_str(out.word), "site": out.site, "blocks": out.blocks,
                                                "index_change": out.index_change(residue), "prefixes": 0,
                                                "deciding_cells": [len(bits), len(bits)]})
                rec["prefixes"] += 1
                rec["deciding_cells"] = [min(rec["deciding_cells"][0], len(bits)), max(rec["deciding_cells"][1], len(bits))]
                if rec["index_change"] < 0:
                    rec.setdefault("deciding_prefixes", []).append(word_str(bits))
            rows = [outcomes[k] for k in sorted(outcomes, key=lambda k: (k[0], k[1], k[2], k[3]))]
            assert max(o["response"] for o in rows) <= MAX_RESPONSE[residue], (residue, word)
            table[f"{residue}:{word_str(word)}"] = {
                "entry_residue": residue, "word": word_str(word),
                "landing": landing_rule(*word) if residue == 4 else None,
                "leaves": len(exact), "max_deciding_cells": max(len(b) for b, _ in exact),
                "responses": sorted({o["response"] for o in rows}),
                "outcomes": rows,
            }
    return table, leaves_by_residue


def gate_automaton(transfer: dict) -> dict:
    """States are the twenty entry states; every outcome is an edge with its response and index change.
    Lists the edges, the falls, and every simple cycle whose index changes sum below zero."""
    states = sorted(transfer)
    edges = [{"from": state, "to": f"{o['entry_residue']}:{o['word']}", "response": o["response"],
              "index_change": o["index_change"], "blocks": o["blocks"]}
             for state, rec in transfer.items() for o in rec["outcomes"]]
    by_from: dict[str, list[dict]] = {}
    for e in edges:
        by_from.setdefault(e["from"], []).append(e)
    order = {s: i for i, s in enumerate(states)}
    negative: list[dict] = []

    def search(origin: str, node: str, path: list[dict], visited: set[str], total: int) -> None:
        for e in by_from.get(node, ()):
            nxt = e["to"]
            if nxt == origin:
                if total + e["index_change"] < 0:
                    negative.append({"states": [origin] + [p["to"] for p in path] + [origin],
                                     "responses": [p["response"] for p in path] + [e["response"]],
                                     "index_changes": [p["index_change"] for p in path] + [e["index_change"]],
                                     "total": total + e["index_change"]})
            elif nxt not in visited and order[nxt] > order[origin]:
                visited.add(nxt)
                path.append(e)
                search(origin, nxt, path, visited, total + e["index_change"])
                path.pop()
                visited.discard(nxt)

    for s in states:
        search(s, s, [], {s}, 0)
    falls = [e for e in edges if e["index_change"] < 0]
    rises = [e for e in edges if e["index_change"] > 0]
    reached = sorted({e["to"] for e in edges})
    return {"states": states, "edges": len(edges), "edge_list": edges,
            "falls": falls, "fall_targets": sorted({e["to"] for e in falls}),
            "rise_sources": sorted({e["from"] for e in rises}),
            "index_changes": sorted({e["index_change"] for e in edges}),
            "states_reached": reached, "states_unreached": sorted(set(states) - set(reached)),
            "negative_cycles": sorted(negative, key=lambda c: (len(c["states"]), c["states"]))}


def structural_lemmas(transfer: dict, wake: dict, automaton: dict) -> dict:
    """The statements read off the complete tables, each asserted here and stated in RESULTS.md."""
    edges = automaton["edge_list"]
    # 1. The gate response is at most 13 from residue 4 and at most 14 from residue 3, and both are attained.
    for residue, bound in MAX_RESPONSE.items():
        responses = {o["response"] for s, rec in transfer.items() if rec["entry_residue"] == residue for o in rec["outcomes"]}
        assert max(responses) == bound, (residue, responses)
    # 2. Wake: a residue-4 entry after a gate-free block from residue 6 has d1 = d2 = 0; after 1 -> 6 -> 4 the
    #    word is 0000 or 0010; after any walk through residue 3 it is 0010. A residue-3 gate fires after a
    #    gate-free walk only from a landing on residue 5, with the words 0000, 0001, 0011.
    assert wake[6]["-2"]["forced_prefix"] == "00" and set(wake[6]["-2"]["words"]) == {"0000", "0001", "0010", "0011"}
    assert set(wake[1]["-2--2"]["words"]) == {"0000", "0010"}
    through_three = [w for r in (0, 2, 3, 5) for k, w in wake[r].items() if k != "unrealized_walks" and w["blocks"] >= 3]
    assert through_three and all(set(w["words"]) == {"0010"} for w in through_three)
    assert set(wake[5]["-2"]["words"]) == {"0000", "0001", "0011"} and wake[5]["-2"]["entry_residue"] == 3
    assert wake[0]["unrealized_walks"] == ["-2--2"] and wake[2]["unrealized_walks"] == ["-2--2--2"]
    r3_entries = [e for e in edges if e["to"].startswith("3:")]
    assert all(e["blocks"] == 1 or (e["blocks"] == 2 and (e["from"].split(":")[0], e["response"]) in
                                    {("4", 1), ("4", 8), ("3", 2)}) for e in r3_entries), r3_entries
    # 3. Every fall ends at 4:0010, whose response is +2 for every tail and lands on a 00ab word in place.
    falls = automaton["falls"]
    assert falls and all(e["to"] == "4:0010" and e["index_change"] == -1 for e in falls)
    assert transfer["4:0010"]["responses"] == [2]
    assert all(o["site"] == 0 and o["word"][:2] == "00" for o in transfer["4:0010"]["outcomes"])
    # 4. The X-landing words and 0010 give +2 and a 00ab word at the same site, for every tail.
    for word in RESIDUE_4_WORDS:
        if word_str(word).startswith((*X_LANDING, "0010")):
            rec = transfer[f"4:{word_str(word)}"]
            assert rec["responses"] == [2] and all(o["site"] == 0 and o["word"][:2] == "00" for o in rec["outcomes"]), rec
    # 5. A residue-4 word with d1 or d2 set is reached only by a direct landing: response 7 from residue 4
    #    (every word but 0010) and response 8 from residue 3, each a rise of one.
    direct = [e for e in edges if e["to"].startswith("4:") and e["to"][2:4] != "00"]
    assert direct and all(e["blocks"] == 1 and e["index_change"] == 1 and (e["from"].split(":")[0], e["response"]) in
                          {("4", 7), ("3", 8)} for e in direct), direct
    seven = sorted(e["to"][2:] for e in edges if e["from"] == "4:0001" and e["response"] == 7)
    assert seven == sorted(word_str(w) for w in RESIDUE_4_WORDS if word_str(w) != "0010"), seven
    # 6. The response +1 comes from 1010, 1011, 1100, 1101, 1110 only, each reached only with a rise of one.
    plus_one = sorted(s for s, rec in transfer.items() if 1 in rec["responses"])
    assert plus_one == ["4:1010", "4:1011", "4:1100", "4:1101", "4:1110"], plus_one
    assert all(e["index_change"] == 1 for e in edges if e["to"] in plus_one)
    # 7. Every residue-3 entry is reached with a rise, or at index change zero from a +1 word or from 3:0000.
    for e in r3_entries:
        assert e["index_change"] >= 1 or (e["index_change"] == 0 and (e["from"] in plus_one or e["from"] == "3:0000")), e
    # 8. The negative cycles stay among the residue-4 words 00ab and use the falls (0011, 3) and (0001, 5) only.
    cycles = automaton["negative_cycles"]
    cycle_states = {s for c in cycles for s in c["states"]}
    assert cycle_states == {"4:0000", "4:0001", "4:0010", "4:0011"}, cycle_states
    cycle_falls = sorted({(c["states"][i], c["responses"][i]) for c in cycles for i in range(len(c["responses"]))
                          if c["index_changes"][i] < 0})
    assert cycle_falls == [("4:0001", 5), ("4:0011", 3)], cycle_falls
    assert all(c["total"] == -1 for c in cycles)
    return {
        "max_response": MAX_RESPONSE, "three_one_retreat": THREE_ONE_RETREAT, "two_one_retreat": TWO_ONE_RETREAT,
        "wake_from_residue_6": "00", "wake_from_residue_1": sorted(wake[1]["-2--2"]["words"]),
        "wake_through_residue_3": "0010", "residue_3_gate_fires_only_from_residue_5": sorted(wake[5]["-2"]["words"]),
        "falls_end_at": "4:0010", "fall_edges": sorted((e["from"], e["response"]) for e in falls),
        "direct_landings": sorted({(e["from"], e["response"]) for e in direct}),
        "plus_one_words": plus_one,
        "negative_cycles": len(cycles), "negative_cycle_states": sorted(cycle_states),
        "negative_cycle_falls": cycle_falls,
        "states_unreached": automaton["states_unreached"],
    }


def main() -> None:
    agrees = engine_agrees_with_numbered_gates()
    bound = retreat_bounds()
    six = residue_six_wake_proof()
    wake = wake_relation()
    transfer, leaves = transfer_relation()
    shapes = block_shapes(leaves)
    stable = exactness_is_tail_independent()
    automaton = gate_automaton(transfer)
    lemmas = structural_lemmas(transfer, wake, automaton)
    report = {
        "status": "passed",
        "scope": "Three-valued difference-field runs decide, for every tail, the gate-free walk and the entry word "
                 "after a landing (the wake) and the next entry state from every gate entry (the transfer); the gate "
                 "response is at most 13 from residue 4 and 14 from residue 3; the gate automaton on the twenty "
                 "entry states, its falls and its negative cycles. No settling theorem.",
        "parameters": {"max_cells": MAX_CELLS, "max_blocks": MAX_BLOCKS},
        "engine": agrees, "exactness": stable, "retreat_bounds": bound, "block_shapes": shapes, "residue_six_wake": six,
        "wake": wake, "transfer": transfer,
        "automaton": {k: v for k, v in automaton.items() if k != "edge_list"},
        "edges": automaton["edge_list"],
        "lemmas": lemmas,
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "gate_transfer.py", "test_gate_transfer.py", "gate_block.py",
                                "front_kinematics.py", "lattice_frame.py", "survivors.py", "verify.py")},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    (HERE / "gate-transfer-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    summary = {"status": "passed", "engine": agrees, "exactness": stable, "retreat_bounds": bound, "block_shapes": shapes,
               "residue_six_wake": six, "lemmas": lemmas, "automaton": {k: v for k, v in automaton.items() if k not in ("edge_list", "falls")}}
    summary["wake"] = {r: {k: v if k == "unrealized_walks" else
                           {"entry_residue": v["entry_residue"], "site": v["site"], "index_change": v["index_change"],
                            "forced_prefix": v["forced_prefix"], "words": sorted(v["words"]), "deciding_cells": v["deciding_cells"]}
                           for k, v in t.items()} for r, t in wake.items()}
    summary["transfer"] = {s: {"leaves": rec["leaves"], "max_deciding_cells": rec["max_deciding_cells"],
                               "outcomes": [(o["response"], o["walk"], f"{o['entry_residue']}:{o['word']}", o["index_change"],
                                             o["deciding_cells"]) for o in rec["outcomes"]]}
                           for s, rec in transfer.items()}
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
