#!/usr/bin/env python3
"""Zero-tail dual of the period-three carry signature, parametrised by rule.

The chain frontier -> core -> quotient -> signature -> macro -> dual is the
one of ``period3_fiber_probe.py``, ``period3_active_core.py``,
``period3_signature.py``, ``period3_011_zero_tail_dual.py`` and
``tp3-001-dual/tp3_001_dual.py``, rewritten with the left reconstruction
``l_t = c_(t+1) XOR g(c_t, r_t)`` as a parameter.  ``g = OR`` is Rule 30;
``g = NOT q AND r`` is Rule 210, the one sibling that shares the latch
``g(1, r) = const`` (absorbed value 1 for Rule 30, 0 for Rule 210).  For the
rules without a latch (90, 150) a centre-one phase pins nothing, and the
construction does not apply.

``selfcheck()`` asserts that the ``g = OR`` instance reproduces the existing
Rule 30 modules symbol for symbol, and that for both rules the multi-macro
dual digits agree with the forward integer dynamics, which are themselves
checked against literal left reconstruction of the cellular automaton.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

Word = tuple[int, ...]

PERIODS = ((0, 1, 1), (0, 0, 1))
FORBIDDEN = ((0, 1), (1, 1), (2, 2, 0))


@dataclass(frozen=True)
class Rule:
    name: str
    number: int

    def g(self, q: int, r: int) -> int:
        return _g_table(self.number)[q][r]

    @property
    def absorbed(self) -> int:
        """g(1, r), required constant (the latch)."""
        table = _g_table(self.number)
        if table[1][0] != table[1][1]:
            raise ValueError(f"rule {self.number} has no latch")
        return table[1][0]

    # quotient symbol s in {0,1,2}: (toggle(s), a(s)) = (g-value, centre-side bit)
    @property
    def toggle(self) -> tuple[int, int, int]:
        table = _g_table(self.number)
        if table[0][0] != 0:
            raise ValueError("rule does not preserve the zero background")
        return (0, table[0][1], self.absorbed)

    @property
    def root_xor(self) -> tuple[int, int, int]:
        return self.toggle

    @property
    def section(self) -> tuple[tuple[int, int], ...]:
        a = (0, 0, 1)
        t = self.toggle
        return tuple(
            tuple(2 if (xp ^ t[s]) else a[s] for xp in (0, 1)) for s in range(3)
        )

    def pin_parity(self, following: int) -> int:
        return following ^ self.absorbed


def _g_table(number: int) -> tuple[tuple[int, int], tuple[int, int]]:
    """g(q, r) from the Wolfram number, using x' = p XOR g(q, r) at p = 0."""
    out = []
    for q in (0, 1):
        row = []
        for r in (0, 1):
            idx = 4 * 0 + 2 * q + r
            row.append((number >> idx) & 1)
        out.append(tuple(row))
    # the rule must actually be of the form p XOR g(q, r)
    for p, q, r in product((0, 1), repeat=3):
        idx = 4 * p + 2 * q + r
        if ((number >> idx) & 1) != (p ^ out[q][r]):
            raise ValueError(f"rule {number} is not p XOR g(q, r)")
    return tuple(out)


RULE30 = Rule("Rule 30", 30)
RULE210 = Rule("Rule 210", 210)


# ------------------------------------------------------------ literal CA level

def ca_step(rule: Rule, row: dict[int, int]) -> dict[int, int]:
    table = _g_table(rule.number)
    return {
        i: row.get(i - 1, 0) ^ table[row.get(i, 0)][row.get(i + 1, 0)]
        for i in range(min(row) - 1, max(row) + 2)
    }


def direct_left(rule: Rule, word: Word, left_values: Word) -> Word:
    """Initial left cells x(0,-1), x(0,-2), ... from a finite l column."""
    table = _g_table(rule.number)
    centre = tuple(word[t % len(word)] for t in range(len(left_values) + 2))
    previous, current = centre, left_values
    answer = [current[0]]
    while len(current) >= 2:
        following = tuple(
            current[t + 1] ^ table[current[t]][previous[t]] for t in range(len(current) - 1)
        )
        previous, current = current, following
        answer.append(current[0])
    return tuple(answer)


def frontier_step(rule: Rule, word: Word, frontier, value: int):
    table = _g_table(rule.number)
    time, newest, older = frontier
    current = value & 1
    previous = current
    for depth in range(1, time + 1):
        right = word[(time - 1) % len(word)] if depth == 1 else (older >> (depth - 2)) & 1
        centre = (newest >> (depth - 1)) & 1
        previous ^= table[centre][right]
        current |= previous << depth
    return time + 1, current, newest


def frontier_left(rule: Rule, word: Word, left_values: Word) -> Word:
    frontier = (0, 0, 0)
    answer = []
    for value in left_values:
        frontier = frontier_step(rule, word, frontier, value)
        answer.append(frontier[1] >> (frontier[0] - 1) & 1)
    return tuple(answer)


# ------------------------------------------------------------ quotient level

def quotient_step(rule: Rule, core: Word, centre: int) -> Word:
    """Deep-to-shallow scan; append the boundary; strip inert leading zeros."""
    tog = rule.toggle
    core = _strip(core)
    carry = 0
    out = []
    for s in core:
        out.append(2 if carry else int(s == 2))
        carry ^= tog[s]
    out.append(2 if carry else (centre & 1))
    return _strip(tuple(out))


def parity(rule: Rule, core: Word) -> int:
    tog = rule.toggle
    return sum(tog[s] for s in core) & 1


def _strip(core: Word) -> Word:
    i = 0
    while i < len(core) and core[i] == 0:
        i += 1
    return tuple(core[i:])


def interior_step(rule: Rule, core: Word) -> Word:
    tog = rule.toggle
    carry = 0
    out = []
    for s in core:
        out.append(2 if carry else int(s == 2))
        carry ^= tog[s]
    return tuple(out)


def signature(rule: Rule, core: Word) -> int:
    current = _strip(core)
    result = 0
    for layer in range(2 * len(current)):
        result |= parity(rule, current) << layer
        current = interior_step(rule, current)
    if any(current):
        raise AssertionError("interior scan not nilpotent within 2L")
    return result


def propagate(rule: Rule, state: int, symbol: int, horizon: int) -> int:
    tog = rule.toggle
    for layer in range(horizon):
        carry = (state >> layer) & 1
        emitted = 2 if carry else int(symbol == 2)
        if tog[symbol]:
            state ^= 1 << layer
        symbol = emitted
    return state


def signature_step(rule: Rule, value: int, centre: int) -> int:
    par = value & 1
    boundary = 2 if par else (centre & 1)
    tail = value >> 1
    return propagate(rule, tail, boundary, tail.bit_length() + 3)


def signature_driven_step(rule: Rule, value: int, period: Word, phase: int) -> int | None:
    centre = period[phase % 3]
    following = period[(phase + 1) % 3]
    if centre == 1 and (value & 1) != rule.pin_parity(following):
        return None
    return signature_step(rule, value, centre)


def quotient_driven_step(rule: Rule, core: Word, period: Word, phase: int) -> Word | None:
    centre = period[phase % 3]
    following = period[(phase + 1) % 3]
    if centre == 1 and parity(rule, core) != rule.pin_parity(following):
        return None
    return quotient_step(rule, core, centre)


# ------------------------------------------------------------ dual level

def generator_action(rule: Rule, symbol: int, value: int, bits: int = 3) -> tuple[int, int]:
    rx, sec = rule.root_xor, rule.section
    output = 0
    for bit in range(bits):
        old = (value >> bit) & 1
        output |= (old ^ rx[symbol]) << bit
        symbol = sec[symbol][old]
    return output, symbol


def word_action(rule: Rule, word: Word, value: int, bits: int = 3) -> tuple[int, Word]:
    section = []
    for symbol in word:
        value, following = generator_action(rule, symbol, value, bits)
        section.append(following)
    return value, tuple(section)


def derive_macro(rule: Rule, period: Word):
    """[(branch parities, block, prefix)] for one phase-zero macro."""
    free = [p for p in range(3) if period[p] == 0]
    result = []
    rx, sec = rule.root_xor, rule.section
    for choice in product((0, 1), repeat=len(free)):
        picks = iter(choice)
        par, gen = {}, {}
        for p in range(3):
            centre, following = period[p], period[(p + 1) % 3]
            par[p] = next(picks) if centre == 0 else rule.pin_parity(following)
            gen[p] = 2 if par[p] else centre
        known: list[int] = []
        word: list[int] = []
        for p in (2, 1, 0):
            s = gen[p]
            shifted = []
            for bit in known:
                shifted.append(bit ^ rx[s])
                s = sec[s][bit]
            known = [par[p]] + shifted
            word.append(s)
        block = sum(b << i for i, b in enumerate(known))
        result.append((choice, block, tuple(word)))
    return result


@dataclass(frozen=True)
class Dual:
    rule: Rule
    period: Word
    blocks: tuple[int, ...]
    prefixes: tuple[Word, ...]
    branches: tuple[tuple[int, ...], ...]
    # transition tables: trans[s][q] = (q', emitted)
    trans: tuple[tuple[tuple[int, int], ...], ...]

    @classmethod
    def build(cls, rule: Rule, period: Word) -> "Dual":
        macro = derive_macro(rule, period)
        trans = tuple(
            tuple(generator_action(rule, s, q) for q in range(8)) for s in range(3)
        )
        return cls(rule, period, tuple(b for _, b, _ in macro), tuple(p for _, _, p in macro),
                   tuple(c for c, _, _ in macro), trans)

    def step(self, word: Word) -> tuple[int, Word] | None:
        """(branch, successor) of the unique zero-emitting branch, or None."""
        trans = self.trans
        found = None
        for d, q in enumerate(self.blocks):
            sec = []
            for s in word:
                q, e = trans[s][q]
                sec.append(e)
            if q == 0:
                if found is not None:
                    raise AssertionError("two branches emit zero")
                found = (d, self.prefixes[d] + tuple(sec))
        return found

    def lifetime(self, word: Word, cap: int = 10_000) -> int | None:
        steps = 0
        while steps < cap:
            nxt = self.step(word)
            if nxt is None:
                return steps
            word = nxt[1]
            steps += 1
        return None

    def orbit(self, word: Word, cap: int):
        out = [word]
        for _ in range(cap):
            nxt = self.step(word)
            if nxt is None:
                break
            word = nxt[1]
            out.append(word)
        return out


def in_L(word: Word) -> bool:
    for f in FORBIDDEN:
        n = len(f)
        for i in range(len(word) - n + 1):
            if tuple(word[i:i + n]) == f:
                return False
    return True


# ------------------------------------------------------------ self checks

def selfcheck(max_core: int = 7, seed: int = 1) -> dict:
    report = {}
    # 1. g = OR reproduces the repository's Rule 30 modules.
    import period3_active_core as pac
    import period3_fiber_probe as pfp
    import period3_signature as psig
    import period3_011_zero_tail_dual as p011
    sys.path.insert(0, str(HERE.parent / "tp3-001-dual"))
    import tp3_001_dual as t001

    assert RULE30.root_xor == p011.ROOT_XOR and RULE30.section == p011.SECTION
    for period in PERIODS:
        for n in range(1, 9):
            for vals in product((0, 1), repeat=n):
                fr = (0, 0, 0)
                fr30 = (0, 0, 0)
                for v in vals:
                    fr = frontier_step(RULE30, period, fr, v)
                    fr30 = pfp.frontier_step(period, fr30, v)
                    assert fr == fr30
                assert frontier_left(RULE30, period, vals) == pfp.frontier_left(period, vals)
        for n in range(max_core + 1):
            for core in product(range(3), repeat=n):
                for c in (0, 1):
                    assert quotient_step(RULE30, core, c) == pac.quotient_step(core, c)
                assert signature(RULE30, core) == psig.signature(core)
                v = signature(RULE30, core)
                for ph in range(3):
                    assert signature_driven_step(RULE30, v, period, ph) == psig.signature_driven_step(v, period, ph)
    for w in product(range(3), repeat=4):
        for q in range(8):
            assert word_action(RULE30, w, q) == p011.word_action(w, q)
    d011 = Dual.build(RULE30, (0, 1, 1))
    d001 = Dual.build(RULE30, (0, 0, 1))
    assert d011.blocks == p011.BRANCH_BLOCK and d011.prefixes == p011.BRANCH_SECTION
    assert d001.blocks == t001.BLOCK and d001.prefixes == t001.PREFIX
    for n in range(9):
        for w in product(range(3), repeat=n):
            a = d011.step(w)
            b = p011.zero_transition(w)
            assert a == b, (w, a, b)
            a = d001.step(w)
            b = t001.zero_transition(w)
            assert a == b, (w, a, b)
    report["rule30_modules_reproduced"] = True

    # 2. Both rules: literal CA left reconstruction equals the frontier, and
    #    the quotient/signature chain is conjugate to the frontier.
    for rule in (RULE30, RULE210):
        for period in PERIODS:
            for n in range(1, 10):
                for vals in product((0, 1), repeat=n):
                    assert frontier_left(rule, period, vals) == direct_left(rule, period, vals)
            for n in range(max_core + 1):
                for core in product(range(3), repeat=n):
                    v = signature(rule, core)
                    for c in (0, 1):
                        assert signature(rule, quotient_step(rule, core, c)) == signature_step(rule, v, c)
                    for ph in range(3):
                        wr = quotient_driven_step(rule, core, period, ph)
                        ir = signature_driven_step(rule, v, period, ph)
                        assert (wr is None) == (ir is None)
                        if wr is not None:
                            assert signature(rule, wr) == ir
    report["frontier_quotient_signature_chain_both_rules"] = True

    # 3. Multi-macro dual digits against the forward integer dynamics.
    rng = Random(seed)
    stats = {}
    for rule in (RULE30, RULE210):
        for period in PERIODS:
            dual = Dual.build(rule, period)
            checked = 0
            deepest = 0
            seeds = set()
            for n in range(max_core + 1):
                for core in product(range(3), repeat=n):
                    seeds.add(signature(rule, core))
            for _ in range(3000):
                seeds.add(rng.getrandbits(rng.randint(1, 60)))
            for s0 in seeds:
                s = s0
                orbit = [s0]
                ok = True
                for t in range(3 * 12):
                    s = signature_driven_step(rule, s, period, t)
                    if s is None:
                        ok = False
                        break
                    orbit.append(s)
                macros = (len(orbit) - 1) // 3
                if macros == 0:
                    continue
                u: Word = ()
                for k in range(macros):
                    s3k = orbit[3 * k]
                    parities = tuple((orbit[3 * k + p] & 1) for p in range(3) if period[p] == 0)
                    d = dual.branches.index(parities)
                    assert s3k & 7 == dual.blocks[d], (rule.name, period, s0, k)
                    digit, sec = word_action(rule, u, dual.blocks[d])
                    assert digit == (s0 >> (3 * k)) & 7, (rule.name, period, s0, k)
                    bits = s0.bit_length() + s3k.bit_length() + 8
                    full, _ = word_action(rule, u, s3k, bits)
                    assert full == (s0 >> (3 * k)) % (1 << bits)
                    if digit == 0:
                        assert dual.step(u) == (d, dual.prefixes[d] + sec)
                    else:
                        assert dual.step(u) is None or dual.step(u)[0] != d
                    u = dual.prefixes[d] + sec
                checked += 1
                deepest = max(deepest, macros)
            stats[f"{rule.name} {''.join(map(str, period))}"] = {"signatures": checked, "max_macros": deepest}
    report["multi_macro_digit_crosscheck"] = stats
    return report


if __name__ == "__main__":
    import json
    print(json.dumps(selfcheck(), indent=1))
