"""Small exact witnesses for what a finite zero-cost strip forgets."""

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
sys.path.insert(0, str(HERE.parent / "panel"))
from cert33 import direct_step
from image_dfa import final_symbol, trans_step


def scan(word, memory=0):
    out = []
    for symbol in word:
        emitted, memory = trans_step(memory, symbol)
        out.append(emitted)
    return tuple(out), memory


def main():
    completion = []
    for memory in range(8):
        queue = deque([(memory, ())])
        seen = {memory}
        while queue:
            h, word = queue.popleft()
            if final_symbol(h) is not None:
                completion.append(
                    {"memory": memory, "completion": word, "final_memory": h}
                )
                break
            for symbol in range(4):
                _, h2 = trans_step(h, symbol)
                if h2 not in seen:
                    seen.add(h2)
                    queue.append((h2, word + (symbol,)))
        else:
            raise AssertionError("A scan memory has no accepted finite completion")
    profiles = []
    checked = 0
    for width in range(1, 7):
        states = [
            (first,) + rest
            for first in (2, 3)
            for rest in itertools.product(range(4), repeat=width - 1)
        ]
        image = set()
        for word in states:
            emitted, memory = scan(word)
            aa, bb, survives, _ = direct_step(
                [x >> 1 for x in word], [x & 1 for x in word], 1
            )
            assert emitted == tuple(2 * a + b for a, b in zip(aa[:-1], bb[:-1]))
            assert bool(survives) == (final_symbol(memory) is not None)
            if survives:
                assert final_symbol(memory) == 2 * aa[-1] + bb[-1]
            assert emitted[0] in (2, 3)
            image.add(emitted)
            checked += 1
        # Follow the autonomous prefix map to an exact repeated state.
        word = states[0]
        seen, history = {}, []
        while word not in seen:
            seen[word] = len(history)
            history.append(word)
            word, _ = scan(word)
        profiles.append(
            {
                "width": width,
                "states": len(states),
                "one_step_image": len(image),
                "transient": seen[word],
                "cycle": history[seen[word] :],
            }
        )
    conflict = None
    # Same terminal symbol but different earlier prefix => different terminal test.
    for n in range(2, 7):
        seen = {}
        for first in (2, 3):
            for rest in itertools.product(range(4), repeat=n - 1):
                word = (first,) + rest
                emitted, memory = scan(word)
                surviving = final_symbol(memory) is not None
                key = word[-1]
                if key in seen and seen[key][1] != surviving:
                    conflict = {
                        "length": n,
                        "retained_suffix": [key],
                        "first": seen[key],
                        "second": [word, surviving, memory, emitted],
                    }
                    break
                seen[key] = [word, surviving, memory, emitted]
            if conflict:
                break
        if conflict:
            break
    assert conflict
    suffix_profiles = []
    for width in range(1, 5):
        degrees = []
        for word in itertools.product(range(4), repeat=width):
            accepted = []
            for memory in range(8):
                emitted, last = scan(word, memory)
                symbol = final_symbol(last)
                if symbol is not None:
                    accepted.append((emitted + (symbol,))[-width:])
            assert len(accepted) == 4
            degrees.append(len(set(accepted)))
        suffix_profiles.append(
            {
                "width": width,
                "states": 4**width,
                "accepting_memories_per_word": 4,
                "min_successors": min(degrees),
                "max_successors": max(degrees),
            }
        )
    out = {
        "scan_memory_completions": completion,
        "prefix_profiles": profiles,
        "direct_macro_checks": checked,
        "suffix_terminal_conflict": conflict,
        "suffix_profiles": suffix_profiles,
        "source_sha256": {
            name: hashlib.sha256(Path(module).read_bytes()).hexdigest()
            for name, module in (
                ("image_dfa.py", sys.modules["image_dfa"].__file__),
                ("cert33.py", sys.modules["cert33"].__file__),
            )
        },
    }
    (HERE / "results.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
