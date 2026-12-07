#!/usr/bin/env python3
"""Immortal controls of the TP3 dual shape, on which every sound rank must fail.

Usage: uv run --offline --no-project -p 3.13 python -B controls.py [max_len] [max_steps]

1. Pin-dropped macros.  The 011 macro of tp3-termination/tp3_dual.derive_macro is rebuilt with chosen
   phases made free (both parities allowed, generator 2 for parity one, the centre value otherwise).
   Dropping both pins gives eight branches whose blocks are all of 0..7; since h_u permutes the
   three-bit blocks, exactly one branch accepts every word, so every finite word is immortal.  The
   one-pin-dropped variants (four branches) are censused for immortal words.
2. Two-branch variants with the Rule 30 generators, any ordered pair of distinct start blocks, and
   prefixes from the phase-zero macros of all period-three centre words of Rules 30 and 210.  A word is
   certified immortal by an exact normalised cycle N(D^t u) = N(D^s u), s < t, where N deletes trailing
   zeros; trailing-zero deletion is an exact semiconjugacy because generator 0 fixes state 0 with
   section 0 (checked).

Writes controls.json and exposes CONTROLS (named DualSpec objects).
"""
from __future__ import annotations

import json
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tp3-termination"))

import duals  # noqa: E402

CONTROL_FILE = HERE / "controls.json"


def normalise(word):
    w = list(word)
    while w and w[-1] == 0:
        w.pop()
    return tuple(w)


def find_cycle(spec, word, max_steps):
    seen = {}
    w = normalise(word)
    for t in range(max_steps):
        if w in seen:
            return seen[w], t, w
        seen[w] = t
        nxt = spec.step(w)
        if nxt is None:
            return None
        w = normalise(nxt[1])
    return None


def dropped_macro(period, free):
    """derive_macro of tp3_dual with the phases in `free` treated as free (Rule 30 generators)."""
    import tp3_dual
    rule = tp3_dual.RULE30
    rx, sec = rule.root_xor, rule.section
    blocks, prefixes = [], []
    for choice in product((0, 1), repeat=len(free)):
        picks = iter(choice)
        par, gen = {}, {}
        for p in range(3):
            centre, following = period[p], period[(p + 1) % 3]
            par[p] = next(picks) if p in free else rule.pin_parity(following)
            gen[p] = 2 if par[p] else centre
        known, word = [], []
        for p in (2, 1, 0):
            s = gen[p]
            shifted = []
            for bit in known:
                shifted.append(bit ^ rx[s])
                s = sec[s][bit]
            known = [par[p]] + shifted
            word.append(s)
        blocks.append(sum(b << i for i, b in enumerate(known)))
        prefixes.append(tuple(word))
    return duals.DualSpec(f"control-011-free{''.join(map(str, free))}", duals.R30, tuple(blocks), tuple(prefixes))


def all_prefixes():
    import tp3_dual
    out = set()
    for rule in (tp3_dual.RULE30, tp3_dual.RULE210):
        for period in product((0, 1), repeat=3):
            for _, _, word in tp3_dual.derive_macro(rule, period):
                if any(word):
                    out.add(tuple(word))
    return sorted(out)


def census(spec, max_len, cap):
    best, capped = 0, []
    for n in range(max_len + 1):
        for u in product(range(3), repeat=n):
            life = spec.lifetime(u, cap)
            if life is None:
                capped.append("".join(map(str, u)))
            else:
                best = max(best, life)
    return best, capped[:5], len(capped)


def two_branch_search(max_len, max_steps):
    found = []
    for b0, b1 in product(range(8), repeat=2):
        if b0 == b1:
            continue
        for P0, P1 in product(all_prefixes(), repeat=2):
            spec = duals.DualSpec(f"control-R30-{b0}{b1}-{''.join(map(str, P0))}-{''.join(map(str, P1))}",
                                  duals.R30, (b0, b1), (P0, P1))
            for n in range(1, max_len + 1):
                hit = None
                for u in product(range(3), repeat=n):
                    if u[-1] == 0:
                        continue
                    c = find_cycle(spec, u, max_steps)
                    if c is not None:
                        hit = (u, c)
                        break
                if hit:
                    u, (s, t, w) = hit
                    found.append({"name": spec.name, "blocks": [b0, b1], "prefixes": [P0, P1], "word": u,
                                  "cycle_start": s, "cycle_period": t - s, "cycle_word": w})
                    break
    return found


def load_controls():
    out = {}
    for free in ((0, 1), (0, 2), (0, 1, 2)):
        spec = dropped_macro((0, 1, 1), free)
        out[spec.name] = spec
    if CONTROL_FILE.exists():
        data = json.loads(CONTROL_FILE.read_text())
        for name, c in data.get("two_branch_selected", {}).items():
            out[name] = duals.DualSpec(name, duals.R30, tuple(c["blocks"]), tuple(tuple(p) for p in c["prefixes"]))
    return out


CONTROLS = load_controls()


def main() -> None:
    max_len = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    max_steps = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    assert duals.R30[0][0] == (0, 0)
    report = {"pin_dropped": {}}
    for free in ((0, 1), (0, 2), (0, 1, 2)):
        spec = dropped_macro((0, 1, 1), free)
        best, capped, ncap = census(spec, 9, 60)
        report["pin_dropped"][spec.name] = {"blocks": spec.blocks, "prefixes": spec.prefixes,
                                            "max_finite_lifetime_len9_cap60": best,
                                            "words_reaching_cap": ncap, "examples": capped}
        print(spec.name, spec.blocks, best, ncap)
    found = two_branch_search(max_len, max_steps)
    found.sort(key=lambda f: (-f["cycle_period"], -len(f["cycle_word"]), f["name"]))
    report["two_branch_variants_with_cycle"] = len(found)
    report["two_branch_period_histogram"] = {}
    for f in found:
        key = str(f["cycle_period"])
        report["two_branch_period_histogram"][key] = report["two_branch_period_histogram"].get(key, 0) + 1
    # select: longest cycle period with the 011 prefix pair if available, else overall
    sel = [f for f in found if tuple(map(tuple, f["prefixes"])) == ((2, 0, 0), (2, 0, 2))][:1] + found[:1]
    report["two_branch_selected"] = {f["name"]: f for f in sel}
    report["two_branch_examples"] = found[:20]
    CONTROL_FILE.write_text(json.dumps(report, indent=1) + "\n")
    for f in sel:
        print(f["name"], f["word"], f["cycle_period"], f["cycle_word"])


if __name__ == "__main__":
    main()
