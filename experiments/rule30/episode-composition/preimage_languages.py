"""Exact prescribed-tape survivor languages across every starting length."""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from collections import deque
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "image-dfa"))
from image_dfa import DFA, legal_states, macro, minimize, trans_step, trim


class StateCap(RuntimeError):
    pass


def preimage(target, scalar, cap=100_000):
    """All legal w such that Z(w) emits scalar and belongs to target."""
    states = [(target.start, 0, False)]
    ids = {states[0]: 0}
    delta, accepting = [], []
    for q, memory, started in states:
        row = []
        for symbol in range(4):
            if q < 0 or (not started and symbol < 2):
                following = (-1, 0, True)
            else:
                emitted, next_memory = trans_step(memory, symbol)
                following = (target.delta[q][emitted], next_memory, True)
            if following not in ids:
                if len(states) >= cap:
                    raise StateCap(f"Raw product reached {cap} states; inconclusive")
                ids[following] = len(states)
                states.append(following)
            row.append(ids[following])
        delta.append(row)
        accepting.append(
            q >= 0
            and started
            and memory >> 1 == 3 * scalar
            and target.acc[target.delta[q][3 - scalar]]
        )
    reduced = trim(DFA(delta, accepting))
    return minimize(reduced), len(states), len(reduced)


def shortest(dfa):
    queue = deque([dfa.start])
    parent = {dfa.start: None}
    while queue:
        state = queue.popleft()
        if dfa.acc[state]:
            word = []
            while parent[state] is not None:
                state, symbol = parent[state]
                word.append(symbol)
            return tuple(reversed(word))
        for symbol, following in enumerate(dfa.delta[state]):
            if following not in parent:
                parent[following] = (state, symbol)
                queue.append(following)
    return None


def direct_accepts(word, tape):
    for scalar in tape:
        word = macro(word)
        if word is None or 3 - word[-1] != int(scalar):
            return False
    return True


def main():
    cache, records, capped = {"": legal_states()}, [], {}
    checks = 0

    def build(tape):
        nonlocal checks
        if tape in cache:
            return cache[tape]
        target = build(tape[1:])
        try:
            dfa, raw, trimmed = preimage(target, int(tape[0]))
        except StateCap as exc:
            capped[tape] = str(exc)
            raise
        witness = shortest(dfa)
        assert witness is not None and direct_accepts(witness, tape)
        checks += 1
        for n in range(1, 5):
            for first in (2, 3):
                for tail in itertools.product(range(4), repeat=n - 1):
                    word = (first,) + tail
                    assert dfa.accepts(word) == direct_accepts(word, tape)
                    checks += 1
        records.append(
            {
                "tape": tape,
                "raw_states": raw,
                "trimmed_states": trimmed,
                "minimal_states": len(dfa),
                "minimum_start_length": len(witness),
                "shortest_witness": "".join(map(str, witness)),
            }
        )
        cache[tape] = dfa
        return dfa

    requested = [s * n for n in range(1, 9) for s in "01"]
    requested += [
        s * a + str(1 - int(s)) * b
        for total in range(2, 9)
        for a in range(1, 5)
        for b in [total - a]
        if 1 <= b <= 4
        for s in "01"
    ]
    for tape in requested:
        try:
            build(tape)
        except StateCap:
            pass
    files = [Path(__file__).resolve(), HERE.parent / "image-dfa/image_dfa.py"]
    hashes = {
        str(p.relative_to(HERE.parent.parent.parent)): hashlib.sha256(
            p.read_bytes()
        ).hexdigest()
        for p in files
    }
    assert (
        hashes["experiments/rule30/image-dfa/image_dfa.py"]
        == "ce1f09b2968b15ded0310d4266dfb809326804f0183064bdd298786083bfeecb"
    )
    result = {
        "state_cap": 100_000,
        "records": records,
        "capped": capped,
        "membership_and_witness_checks": checks,
        "source_sha256": hashes,
    }
    (HERE / "preimage-languages.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps({"completed": len(records), "capped": capped, "checks": checks}),
        flush=True,
    )


if __name__ == "__main__":
    main()
