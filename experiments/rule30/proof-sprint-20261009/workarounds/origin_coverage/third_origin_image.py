from __future__ import annotations

import hashlib
import json
from collections import deque
from pathlib import Path

from second_origin_image import machine, member, START, FINAL
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def image(source):
    states = sorted(source)
    indices = {s: i for i, s in enumerate(states)}
    edges = [[(a, indices[t]) for a, _, _, t in source[s]] for s in states]

    def epsilon(mask):
        todo = deque(i for i in range(len(states)) if mask >> i & 1)
        while todo:
            for a, t in edges[todo.popleft()]:
                if a == -1 and not mask >> t & 1:
                    mask |= 1 << t
                    todo.append(t)
        return mask

    def step(mask, a):
        targets = 0
        for i in range(len(states)):
            if mask >> i & 1:
                for b, t in edges[i]:
                    if b == a:
                        targets |= 1 << t
        return epsilon(targets)

    initial = (0, 1, epsilon(1 << indices[START]))
    reached, todo = {initial}, deque([initial])
    answer = {START: [(-1, -1, -1, initial)], FINAL: []}
    while todo:
        q, first, mask = state = todo.popleft()
        outgoing = []
        for a in range(3):
            next_mask = step(mask, a)
            if not next_mask or first and a == 0:
                continue
            b = 2 if q else int(a == 2)
            if first and b == 0:
                b = -1
            target = (q ^ int(a != 0), 0, next_mask)
            outgoing.append((b, a, -1, target))
            if target not in reached:
                reached.add(target)
                if len(reached) > 200000:
                    return None, len(reached)
                todo.append(target)
        if mask >> indices[FINAL] & 1:
            for c in (0, 1):
                b = 2 if q else c
                if first and b == 0:
                    b = -1
                outgoing.append((b, -1, c, FINAL))
        answer[state] = outgoing
    return answer, len(reached)


def main():
    third, count = image(machine())
    data = {"status": "complete_image_constructed" if third is not None else "construction_cap_unresolved",
            "construction_complete": third is not None, "reachable_quotient_states": count,
            "independent_verification_required": True, "all_onset_necessary_third_image_proved": False,
            "all_onset_exclusion_proved": False, "representatives_closed": []}
    if third is not None:
        data["machine"] = [[list(s), [[b, a, c, list(t)] for b, a, c, t in third[s]]] for s in sorted(third)]
        frozen = json.loads((HERE / "carry_width_input.json").read_text())
        data["basis_classifications"] = [{"word": c["word"], "in_third_image": member(third, tuple(reversed(c["word"])))} for c in frozen["basis"]]
        counter = json.loads((HERE / "carry_width_validation.json").read_text())["counterexample"]
        data["counter_classification"] = {"word": counter["word"], "in_third_image": member(third, tuple(reversed(counter["word"])))}
        assert member(third, ())
    sources = (Path(__file__), HERE / "second_origin_image.py", HERE / "THIRD_ORIGIN_PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    data["artifact_sha256"] = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                               for name in ("carry_width_input.json", "carry_width_validation.json")}
    save(HERE / "third_origin_image.json", data)
    print(json.dumps({"status": data["status"], "reachable_quotient_states": count,
                      "counter_in_third_image": data.get("counter_classification", {}).get("in_third_image"),
                      "basis_words_excluded": sum(not c["in_third_image"] for c in data.get("basis_classifications", []))}), flush=True)


if __name__ == "__main__":
    main()
