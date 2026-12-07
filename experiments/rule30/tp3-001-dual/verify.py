#!/usr/bin/env python3
"""Independent verifier for the 001 zero-tail dual results.

Uses only a from-scratch forward carry generator (the quotient-transducer
rule) and saved artifacts; it imports nothing from the computation scripts.
Checks:
  1. macro blocks/prefixes by exhaustive inversion of the forward macro
     modulo 2^(m+3), for 011 (published constants) and 001;
  2. distinct blocks (single zero branch);
  3. the sigma edge invariant on all 24 generator edges and the four prefix
     states (all-length absorption into L);
  4. every rejected-factor witness in dual-certificate.json;
  5. the lifetime census through length 10 against residual-certificate.json;
  6. corrupted-input controls, each of which must fail.
Writes verification.json.
"""

from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTIFACTS = ("RESULTS.md", "dual-certificate.json", "residual-certificate.json",
             "tp3_001_dual.py", "residual_001.py", "SCOPE.md")


# ---- forward generator: carry x at a layer, symbol s:
#      output bit x ^ [s != 0], next-layer symbol 2 if x else [s == 2]
def forward(symbol: int, value: int, bits: int) -> int:
    out = 0
    for i in range(bits):
        x = (value >> i) & 1
        out |= (x ^ int(symbol != 0)) << i
        symbol = 2 if x else int(symbol == 2)
    return out


def inverse_letter(letter: int, value: int, bits: int) -> tuple[int, list[int]]:
    """Inverse generator ``letter`` derived by inverting ``forward`` bitwise."""
    out, sections, s = 0, [], letter
    for i in range(bits):
        y = (value >> i) & 1
        x = y ^ int(s != 0)          # forward output = x ^ [s != 0]
        out |= x << i
        nxt = 2 if x else int(s == 2)  # forward section, as an inverse label
        sections.append(nxt)
        s = nxt
    return out, sections


def word_apply(word, value: int, bits: int) -> tuple[int, tuple[int, ...]]:
    secs = []
    for letter in word:
        value, s = inverse_letter(letter, value, bits)
        secs.append(s[-1] if bits else letter)
    return value, tuple(secs)


def macro_by_inversion(period, m: int = 7):
    """Enumerate S0 mod 2^(m+3); run three pinned forward steps; group by branch."""
    total = m + 3
    table = {}
    for s0 in range(1 << total):
        value, bits, parities, ok = s0, total, [], True
        for p in range(3):
            centre, following = period[p], period[(p + 1) % 3]
            par = value & 1
            if centre == 1 and par != 1 ^ following:
                ok = False
                break
            if centre == 0:
                parities.append(par)
            b = 2 if par else centre
            value = forward(b, value >> 1, bits - 1)
            bits -= 1
        if ok:
            table.setdefault(tuple(parities), []).append((s0, value))
    result = {}
    for branch, pairs in table.items():
        blocks = {s0 & 7 for s0, _ in pairs}
        assert len(blocks) == 1, (period, branch, blocks)
        found = None
        for word in product(range(3), repeat=3):
            if all(word_apply(word, s3, m)[0] == s0 >> 3 for s0, s3 in pairs):
                assert found is None, "section word not unique"
                found = word
        assert found is not None, (period, branch)
        assert len(pairs) == 1 << m, "macro is not a bijection onto S3"
        result[branch] = (blocks.pop(), found)
    return result


FORBIDDEN2 = {(0, 1), (1, 1)}


def lang_state(word):
    st = None
    table = {1: (1, None, 2), 2: (1, 1, 3), 3: (None, 1, 3)}
    for c in word:
        st = (1 if c < 2 else 2) if st is None else table[st][c]
        if st is None:
            return None
    return st


def sigma_check(blocks, prefixes, sigma=(1, 1, 1, 1, 3, 2, 2, 2)):
    table = {1: (1, None, 2), 2: (1, 1, 3), 3: (None, 1, 3)}
    for q in range(8):
        for letter in range(3):
            q2, secs = inverse_letter(letter, q, 3)
            e = secs[-1]
            if table[sigma[q]][e] != sigma[q2]:
                return False
    return all(lang_state(p) == sigma[b] for b, p in zip(blocks, prefixes))


def bad(w):
    return any(tuple(w[i:i + 2]) in FORBIDDEN2 for i in range(len(w) - 1)) or \
        any(tuple(w[i:i + 3]) == (2, 2, 0) for i in range(len(w) - 2))


def dual(word, blocks, prefixes):
    hits = [(d, prefixes[d] + word_apply(word, b, 3)[1]) for d, b in enumerate(blocks)
            if word_apply(word, b, 3)[0] == 0]
    assert len(hits) <= 1
    return hits[0] if hits else None


def lifetime(word, blocks, prefixes, cap=200):
    for n in range(cap):
        nxt = dual(word, blocks, prefixes)
        if nxt is None:
            return n
        word = nxt[1]
    return None


def count(word, f):
    return sum(tuple(word[i:i + 3]) == f for i in range(len(word) - 2))


def check_witnesses(cert, blocks, prefixes):
    for fstr, w in cert["unchosen_factor_witnesses_on_equality"].items():
        f = tuple(map(int, fstr))
        u = tuple(map(int, w["word"]))
        assert not bad(u), fstr
        first = dual(u, blocks, prefixes)
        assert first is not None and first[0] == w["pair"][0], fstr
        second = dual(first[1], blocks, prefixes)
        assert second is not None and second[0] == w["pair"][1], fstr
        gain = count(first[1], f) - count(u, f)
        assert gain == w["gain"] and gain > 0, (fstr, gain)
    return len(cert["unchosen_factor_witnesses_on_equality"])


def check_census(cert, blocks, prefixes, upto=10):
    for row in cert["census_001"][: upto + 1]:
        hist = {}
        for w in product(range(3), repeat=row["length"]):
            if bad(w):
                continue
            life = lifetime(w, blocks, prefixes)
            hist[str(life)] = hist.get(str(life), 0) + 1
        assert hist == row["histogram"], row["length"]
    return upto


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    dual_cert = json.loads((HERE / "dual-certificate.json").read_text())
    res_cert = json.loads((HERE / "residual-certificate.json").read_text())
    checks = {}

    m011 = macro_by_inversion((0, 1, 1))
    assert m011 == {(0,): (0, (2, 0, 0)), (1,): (7, (2, 0, 2))}, m011
    m001 = macro_by_inversion((0, 0, 1))
    order = [(0, 0), (0, 1), (1, 0), (1, 1)]
    blocks = tuple(m001[b][0] for b in order)
    prefixes = tuple(m001[b][1] for b in order)
    saved = [(r["block_lowfirst_value"], tuple(map(int, r["prefix"]))) for r in dual_cert["branches"]]
    assert saved == list(zip(blocks, prefixes)), (saved, blocks, prefixes)
    checks["macro_inversion"] = {"011": "reproduced", "001_blocks": list(blocks),
                                 "001_prefixes": ["".join(map(str, p)) for p in prefixes]}
    assert len(set(blocks)) == 4
    checks["blocks_distinct"] = True
    assert sigma_check(blocks, prefixes) and sigma_check((0, 7), ((2, 0, 0), (2, 0, 2)))
    checks["sigma_absorption"] = True
    assert dual_cert["final_equality_states"] == [452] * 16
    assert sorted(r["factor"] for r in dual_cert["lex_order"]) == sorted(
        ["010", "011", "012", "001", "201", "101", "111", "211", "110", "112", "220"])
    assert all(r["max"] == 0 for r in dual_cert["lex_order"])
    assert set(dual_cert["final_consumed_trigrams"]) == {
        "".join(map(str, t)) for t in product(range(3), repeat=3) if not bad(t)}
    checks["witnesses_rechecked"] = check_witnesses(dual_cert, blocks, prefixes)
    checks["census_rechecked_through_length"] = check_census(res_cert, blocks, prefixes, upto=12)

    # corrupted-input controls: each must fail
    controls = {}
    def must_fail(name, fn):
        try:
            ok = fn()
        except AssertionError:
            ok = False
        assert ok is False, f"control {name} did not fail"
        controls[name] = "failed as required"
    must_fail("prefix_222_replaced_by_220",
              lambda: sigma_check(blocks, ((2, 2, 0),) + prefixes[1:]))
    must_fail("011_prefix_on_001_block_4",
              lambda: sigma_check(blocks, ((2, 0, 0),) + prefixes[1:]))
    bad_dual = dict(dual_cert)
    bad_dual["unchosen_factor_witnesses_on_equality"] = dict(
        dual_cert["unchosen_factor_witnesses_on_equality"])
    bad_dual["unchosen_factor_witnesses_on_equality"]["222"] = dict(
        bad_dual["unchosen_factor_witnesses_on_equality"]["222"], gain=3)
    must_fail("witness_gain_tampered", lambda: check_witnesses(bad_dual, blocks, prefixes) and True)
    swapped = (blocks[1], blocks[0]) + blocks[2:]
    must_fail("blocks_swapped_census",
              lambda: check_census(res_cert, swapped, prefixes, upto=6) and True)
    checks["controls"] = controls

    out = {"status": "PASS", "checks": checks,
           "sha256": {name: sha(HERE / name) for name in ARTIFACTS}}
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
