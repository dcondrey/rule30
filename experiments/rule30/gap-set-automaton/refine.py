"""Intersect the closed strip graph with avoidance of certified cone words.

This transfers each finite UNSAT certificate to every onset, then removes all
paths containing it. Full diagrams remain included; surviving cycles remain
candidates. The product has its own explicit memory cap.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from collections import deque
from pathlib import Path

import numpy as np
from explore import summarize_cycles

HERE = Path(__file__).resolve().parent


class Avoid:
    def __init__(self, words):
        self.words = sorted(set(words))
        self.next = [{}]
        self.fail = [0]
        self.bad = [False]
        for word in self.words:
            state = 0
            for bit in word:
                if bit not in self.next[state]:
                    self.next[state][bit] = len(self.next)
                    self.next.append({})
                    self.fail.append(0)
                    self.bad.append(False)
                state = self.next[state][bit]
            self.bad[state] = True
        queue = deque(self.next[0].values())
        while queue:
            state = queue.popleft()
            for bit, child in self.next[state].items():
                queue.append(child)
                fallback = self.fail[state]
                while fallback and bit not in self.next[fallback]:
                    fallback = self.fail[fallback]
                self.fail[child] = self.next[fallback].get(bit, 0)
                self.bad[child] |= self.bad[self.fail[child]]
        self.cache = {}

    def step(self, state, word):
        key = (state, word)
        if key not in self.cache:
            q = state
            for bit in word:
                while q and bit not in self.next[q]:
                    q = self.fail[q]
                q = self.next[q].get(bit, 0)
                if self.bad[q]:
                    q = -1
                    break
            self.cache[key] = q
        return self.cache[key]


def control(machine):
    small = Avoid(["001", "111", "01010"])
    count = 0
    for n in range(11):
        for letters in itertools.product("01", repeat=n):
            word = "".join(letters)
            assert (small.step(0, word) == -1) == any(w in word for w in small.words)
            count += 1
    rng = random.Random(3092026)
    examples = list(machine.words)
    examples += ["".join(rng.choice("01") for _ in range(256)) for _ in range(200)]
    for word in machine.words:
        examples.extend(["1" + word + "0", word[:-1], word[1:]])
    for word in examples:
        assert (machine.step(0, word) == -1) == any(w in word for w in machine.words)
        # Arbitrary splits test matches spanning gap/chunk junctions.
        for k in (0, len(word) // 2, len(word)):
            a = machine.step(0, word[:k])
            b = -1 if a == -1 else machine.step(a, word[k:])
            assert (b == -1) == (machine.step(0, word) == -1)
        count += 1
    return count


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int, default=24)
    parser.add_argument("--cones", nargs="+", type=Path, required=True)
    parser.add_argument("--cap", type=int, default=1000000)
    args = parser.parse_args()
    summary = json.loads((HERE / f"results-w{args.width}.json").read_text())
    assert summary["closed"], (
        "Cannot certify product closure from an incomplete base graph"
    )
    base = np.load(HERE / f"graph-w{args.width}.npz")["edges"]
    forbidden, provenance = set(), {}
    for path in args.cones:
        report = json.loads(path.read_text())
        provenance[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        for record in report["cycles"]:
            for query in record["queries"]:
                if query["status"] != "certified_unsat":
                    continue
                assert query["proof_checked"]
                for filename, wanted in query["files"].items():
                    assert (
                        hashlib.sha256((HERE / filename).read_bytes()).hexdigest()
                        == wanted
                    )
                forbidden.add(query["word"])
    # Longer words containing a certified shorter word add no constraint.
    words = sorted(forbidden, key=lambda w: (len(w), w))
    minimal = []
    for word in words:
        if not any(short in word for short in minimal):
            minimal.append(word)
    machine = Avoid(minimal)
    checks = control(machine)
    initial = (summary["seed_ids"]["universe"], machine.step(0, "1"))
    assert initial[1] >= 0
    states, ids, edges = [initial], {initial: 0}, []
    cap = False
    for state, ac in states:
        row = []
        for g, target in enumerate(base[state], 1):
            next_ac = machine.step(ac, "0" * g + "1")
            if target < 0 or next_ac < 0:
                row.append(-1)
                continue
            key = (int(target), next_ac)
            if key not in ids:
                ids[key] = len(states)
                states.append(key)
            row.append(ids[key])
            if len(states) > args.cap:
                row.extend([-2] * (4 - len(row)))
                cap = True
                break
        edges.append(row)
        if cap:
            break
    sccs, cycles = summarize_cycles(edges, len(states))
    known = {(1,), (2,), (4,), (1, 4)}
    # Direct product-path regression for every known necklace, until pair
    # (product state, gap phase) repeats, not a finite survival horizon.
    for gaps in known:
        q, phase, seen = 0, 0, set()
        while (q, phase) not in seen:
            seen.add((q, phase))
            assert q < len(edges), "Incomplete positive control at product cap"
            q = edges[q][gaps[phase] - 1]
            assert q >= 0, (gaps, phase)
            phase = (phase + 1) % len(gaps)
    sufficient = (
        not cap and all(s["simple_cycle"] for s in sccs) and set(cycles) <= known
    )
    out = {
        "width": args.width,
        "closed": not cap,
        "cap": args.cap,
        "states": len(states),
        "expanded": len(edges),
        "original_certified_words": len(forbidden),
        "minimal_forbidden_words": minimal,
        "avoidance_automaton_states": len(machine.next),
        "matcher_controls": checks,
        "cyclic_sccs": sccs,
        "representative_gap_cycles": cycles,
        "representatives_exhaust_all_cycles": all(s["simple_cycle"] for s in sccs)
        and len(cycles) < 100,
        "sufficient_for_terminal_period_theorem": sufficient,
        "known_four_necklaces_survive": True,
        "cone_report_sha256": provenance,
    }
    (HERE / f"refined-w{args.width}.json").write_text(json.dumps(out, indent=2) + "\n")
    np.savez_compressed(
        HERE / f"refined-graph-w{args.width}.npz",
        states=np.asarray(states),
        edges=np.asarray(edges),
    )
    print(
        json.dumps(
            {
                k: v
                for k, v in out.items()
                if k not in ("minimal_forbidden_words", "representative_gap_cycles")
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
