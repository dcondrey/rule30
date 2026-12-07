"""Original-source obstruction to two-site/two-step coarse consumer closure."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

from check_defect_consumer import physical_rows
from check_restricted_rectangle import truth


def macro_pair(word: int) -> int:
    first = [truth((word >> site) & 1, (word >> (site + 1)) & 1,
                   (word >> (site + 2)) & 1) for site in range(4)]
    return truth(*first[:3]) + 2 * truth(*first[1:])


def partitions() -> list[tuple[int, ...]]:
    return [code for code in itertools.product(range(3), repeat=4)
            if code[0] == 0 and all(code[site] <= 1 + max(code[:site]) for site in range(1, 4))]


def main() -> None:
    here = Path(__file__).resolve()
    root = here.parents[4]
    rows = physical_rows(76)
    contexts = {}
    for time in range(0, 75, 2):
        for left in range(-time - 6, time + 2, 2):
            word = sum(int(left + site in rows[time]) << site for site in range(6))
            contexts.setdefault((time // 2 % 2, word), (time, left))
    assert len(contexts) == 128
    source = []
    for (phase, word), (time, left) in sorted(contexts.items()):
        output = int(left + 2 in rows[time + 2]) + 2 * int(left + 3 in rows[time + 2])
        assert output == macro_pair(word)
        source.append({"macro_phase": phase, "input_word": word, "fine_clock": time,
                       "left_site": left, "actual_output_pair": output})
    codes = partitions()
    assert len(codes) == 14 and sum(len(set(code)) == 2 for code in codes) == 7
    failures = []
    for before in codes:
        for after in codes:
            if len(set(after)) == 1:
                continue
            seen = {}
            for word in range(64):
                coarse = tuple(before[(word >> (2 * site)) & 3] for site in range(3))
                output = after[macro_pair(word)]
                if coarse in seen and seen[coarse][1] != output:
                    other, other_output = seen[coarse]
                    failures.append({"entering_code": before, "exiting_code": after,
                                     "same_coarse_triple": coarse, "input_words": [other, word],
                                     "different_coarse_outputs": [other_output, output],
                                     "actual_contexts_by_phase": [
                                         [{"fine_clock": contexts[phase, value][0],
                                           "left_site": contexts[phase, value][1]}
                                          for value in (other, word)] for phase in range(2)]})
                    break
                seen[coarse] = word, output
            else:
                raise AssertionError("A nonconstant blocked code closed")
    assert len(failures) == 182
    times = 2, 18
    triples = [tuple(int(site in rows[time]) for site in (-2, 0, 2)) for time in times]
    outputs = [int(0 in rows[time + 2]) for time in times]
    assert triples == [(1, 0, 1), (1, 0, 1)] and outputs == [1, 0]
    assert [time // 2 % 2 for time in times] == [1, 1]
    paths = [here, here.with_name("check_defect_consumer.py"), here.with_name("check_restricted_rectangle.py"),
             root / "docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md"]
    result = {"status": "PASS", "schema": "rule30.blocked-consumer.v1",
              "bound_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in paths},
              "complete_original_rule_rows": [sorted(row) for row in rows],
              "actual_contexts": source, "last_required_fine_clock": max(time for time, _ in contexts.values()),
              "canonical_partitions": codes, "all_nonconstant_transition_failures": failures,
              "actual_center_diagonal_witness": {"source_clocks": times, "macro_phase": 1,
                                                "coarse_even_site_triples": triples,
                                                "selected_final_clocks": [4, 20], "physical_centers": outputs},
              "scope": "Two-site memoryless codes into at most three states, two fine updates per coarse update, nearest-neighbor coarse rule; no general blocking or P3 lower bound"}
    here.with_name("blocked_consumer_verification.json").write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({"status": "PASS", "actual_source_contexts": len(source),
                      "nonconstant_code_transition_failures": len(failures),
                      "last_required_fine_clock": result["last_required_fine_clock"],
                      "actual_center_witness": [4, 20]}, indent=2))


if __name__ == "__main__":
    main()
