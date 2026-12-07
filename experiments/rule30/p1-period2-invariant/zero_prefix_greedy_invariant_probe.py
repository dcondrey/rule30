"""Hunt for a provable strengthening of the zero-prefix greedy lemma.

The lemma (RESULTS-SCALE-TELESCOPING.md sec.5) says the greedy set
``{k > g_(j-1) : A_(j,k) != A_(j,k+1)}`` is nonempty at every legal row.  It is
supported exhaustively to length 23 and unproved.  A lemma of this shape is
usually proved by finding the right induction hypothesis, so this probe tests
candidate strengthenings against the frozen, already-validated sensitivity sets

    S_j := zero_prefix_bitsliced_graph(word, tail)[0][j]

instead of attempting the greedy statement head-on.  No graph is redefined: the
sets come from the unmodified verified function.

PRE-REGISTRATION, in three passes.  Only C1-C6 were recorded before any run.
C7-C9 were added after the first pass killed C1, C2, C5 and C6, and C12-C13
after the second pass showed C3 surviving on the corrected legal-row filter.
Each pass fixed its candidates and kill conditions before running, but the later
passes were chosen in light of earlier results and are exploratory, not
confirmatory.  Nothing here is a confirmatory test of anything: the probe selects
a target, it does not certify one.

Candidates, each of which would imply the lemma or a usable part of it:

  C1  last-token sensitivity: n-1 in S_j for every legal row j.
      Would give the lemma outright whenever g_(j-1) < n-1, and when
      g_(j-1) = n-1 the frontier has already consumed n tokens, so the counting
      conclusion (survival <= n) holds regardless.  This is the strongest and
      cleanest candidate and the one worth most if it survives.
  C2  max S_j is nondecreasing in j.
  C3  max S_j >= j for every legal row j.
  C4  S_j is nonempty for every legal row j (the unconditioned weakening).
  C5  min S_j is nondecreasing in j.
  C6  the greedy frontier equals min S_j (greedy never has to skip past a
      sensitive token it already used).

KILL CONDITION, per candidate: a single word/tail/row violating it, reported
with the word, tail, row, S_j, and the frontier.  Each candidate is expected to
be able to fail: C1 in particular is a strong claim that nothing in the prior
documents asserts, and sec.6 of RESULTS-SCALE-TELESCOPING.md already records
that "a fixed bounded jump of the greedy frontier is false", which is adjacent
to C2/C6.  A candidate is reported as surviving only with the exact horizon it
survived to.

This probe cannot prove anything.  Its only job is to tell which strengthening
is worth an attempted proof and which are already dead.

Run (from 13-rule30/):
    PYTHONDONTWRITEBYTECODE=1 uv run python \
      experiments/rule30/p1-period2-invariant/zero_prefix_greedy_invariant_probe.py \
      --max-length 20
"""

from __future__ import annotations

import argparse
import random
from dataclasses import dataclass, field

from constant_tail_bitsliced_derivative import bitsliced_trace_states, scenario_affine
from constant_tail_scale import hard_core_extension_length
from constant_tail_zero_prefix_bitsliced import (
    zero_prefix_bitsliced_graph,
    zero_prefix_word_states,
)
from constant_tail_bitsliced_derivative import scenario_state
from rank_zero_separator import hard_core_prefixes

TAILS = (2, 3)


def greedy_frontier(graph: dict[int, set[int]], survival: int) -> list[int | None]:
    """The deterministic frontier of eq. (6); None marks a missed row."""

    frontier: list[int | None] = []
    previous = -1
    for step in range(survival):
        candidates = [token for token in graph[step] if token > previous]
        if not candidates:
            frontier.append(None)
            continue
        previous = min(candidates)
        frontier.append(previous)
    return frontier


@dataclass
class Candidate:
    name: str
    detail: str
    checked: int = 0
    failures: list[tuple] = field(default_factory=list)

    def note(self, ok: bool, witness: tuple) -> None:
        self.checked += 1
        if not ok and len(self.failures) < 5:
            self.failures.append(witness)
        elif not ok:
            self.failures.append(("...",))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-length", type=int, default=18)
    parser.add_argument("--random-lengths", type=int, nargs="*", default=[])
    parser.add_argument("--random-trials", type=int, default=40)
    parser.add_argument("--seed", type=int, default=20260906)
    options = parser.parse_args()

    candidates = {
        "C1": Candidate("C1", "n-1 in S_j"),
        "C2": Candidate("C2", "max S_j nondecreasing in j"),
        "C3": Candidate("C3", "max S_j >= j"),
        "C4": Candidate("C4", "S_j nonempty"),
        "C5": Candidate("C5", "min S_j nondecreasing in j"),
        "C6": Candidate("C6", "greedy frontier == min S_j"),
        "C7": Candidate("C7", "S_j is a contiguous interval"),
        "C8": Candidate("C8", "max S_j > g_(j-1)  [the lemma itself]"),
        "C9": Candidate("C9", "max S_j >= n-1 whenever g_(j-1) >= n-2  [tight case]"),
        "C14": Candidate("C14", "j in S_j  [the speed-1 claim; implies C3]"),
        "C12": Candidate("C12", "A_(j,j) != A_(j,n)  [implies C3, implies (1)]"),
        "C13": Candidate("C13", "A_(j,k) == A_(j,n) for every k > j  [C12 sharp]"),
    }
    words = 0
    slack: dict[int, int] = {}
    c3_slack: dict[int, int] = {}
    tight_rows: list[tuple] = []

    def corpus():
        for length in range(1, options.max_length + 1):
            for word in hard_core_prefixes(length):
                yield word
        rng = random.Random(options.seed)
        for length in options.random_lengths:
            for _ in range(options.random_trials):
                symbols = []
                for _ in range(length):
                    if symbols and symbols[-1] == 1:
                        symbols.append(2)
                    else:
                        symbols.append(rng.choice((1, 2)))
                yield tuple(symbols)

    for word in corpus():
        if word:
            length = len(word)
            words += 1
            states, mask = zero_prefix_word_states(word)
            for tail in TAILS:
                graph, survival = zero_prefix_bitsliced_graph(word, tail)
                frontier = greedy_frontier(graph, survival)
                extension, affines = bitsliced_trace_states(
                    states, length, tail, mask
                )
                assert survival == hard_core_extension_length(
                    word, tuple(scenario_state(state, 0) for state in extension)
                )
                previous_max: int | None = None
                previous_min: int | None = None
                previous_frontier: int = -1
                for step in range(survival):
                    sensitive = graph[step]
                    where = (word, tail, step, sorted(sensitive), frontier[step])
                    # The lemma exempts exactly one row: tail 3's final one.
                    legal = tail == 2 or step + 1 < survival
                    if legal:
                        candidates["C1"].note(length - 1 in sensitive, where)
                        # A row with j >= n has no token j at all, which would
                        # also refute C3; scored as a failure rather than skipped.
                        candidates["C14"].note(step in sensitive, where)
                        candidates["C4"].note(bool(sensitive), where)
                    if legal:
                        at_step = scenario_affine(affines[step], step)
                        at_zero = scenario_affine(affines[step], length)
                        candidates["C12"].note(at_step != at_zero, where)
                        candidates["C13"].note(
                            all(
                                scenario_affine(affines[step], k) == at_zero
                                for k in range(step + 1, length + 1)
                            ),
                            where,
                        )
                    if sensitive:
                        high, low = max(sensitive), min(sensitive)
                        if legal:
                            candidates["C3"].note(high >= step, where)
                            c3_slack[high - step] = c3_slack.get(high - step, 0) + 1
                            if high == step and len(tight_rows) < 8:
                                tight_rows.append(where)
                            candidates["C6"].note(frontier[step] == low, where)
                            candidates["C7"].note(
                                sensitive == set(range(low, high + 1)), where
                            )
                            candidates["C8"].note(high > previous_frontier, where)
                            if previous_frontier >= length - 2:
                                candidates["C9"].note(high >= length - 1, where)
                            slack[high - previous_frontier] = (
                                slack.get(high - previous_frontier, 0) + 1
                            )
                            if previous_max is not None and previous_min is not None:
                                candidates["C2"].note(high >= previous_max, where)
                                candidates["C5"].note(low >= previous_min, where)
                        previous_max, previous_min = high, low
                    chosen = frontier[step]
                    if chosen is not None:
                        previous_frontier = chosen

    print(f"hard-core words 1..{options.max_length}: {words}, tails {TAILS}")
    print("legal rows only (tail 3's final row is exempt by the lemma)\n")
    for candidate in candidates.values():
        verdict = "SURVIVES" if not candidate.failures else "KILLED"
        print(f"{candidate.name}  {verdict:8s} {candidate.detail}")
        print(f"       rows checked {candidate.checked}, failures {len(candidate.failures)}")
        for failure in candidate.failures[:2]:
            if failure == ("...",):
                continue
            word, tail, step, sensitive, chosen = failure
            print(
                f"       W={''.join(map(str, word))} tail={tail} row={step} "
                f"S_j={sensitive} greedy={chosen}"
            )
    print("\nC3 tight rows (max S_j == j), the sharp cases any proof must cover:")
    for word, tail, step, sensitive, chosen in tight_rows:
        print(
            f"    W={''.join(map(str, word))} tail={tail} row={step} "
            f"S_j={sensitive} greedy={chosen}"
        )
    report_slack(c3_slack, "C3  max S_j - j")
    report_slack(slack, "C8  max S_j - g_(j-1)")


def report_slack(table: dict[int, int], label: str) -> None:
    if not table:
        print(f"\n{label} slack: no rows")
        return
    tight = table.get(0, 0)
    print(
        f"\n{label} slack: min {min(table)}, max {max(table)}, "
        f"rows at the minimum {tight if 0 in table else table[min(table)]} "
        f"of {sum(table.values())}"
    )


if __name__ == "__main__":
    main()
