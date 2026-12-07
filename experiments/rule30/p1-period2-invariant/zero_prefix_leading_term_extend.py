#!/usr/bin/env python3
"""Push the zero-prefix greedy lemma (RESULTS-SCALE-TELESCOPING.md sec.5)
past the length-22 exhaustive horizon.

Preregistered task (see RESULTS-ZERO-PREFIX-LEADING-TERM-EXTEND.md):

  metric       -- for a hard-core word W of length n and tail c in {2,3}:
                  does the deterministic zero-prefix greedy frontier (6)
                  miss no nonfinal survival row, and (tail 2 only) not miss
                  the final row either?  Equivalently: does the greedy
                  witness realize s_2(W)<=n and s_3(W)<=n+1?
  kill cond.   -- any word W with greedy_failures>0 (tail 2) or
                  nonfinal_miss_failures>0 (either tail): a concrete row the
                  greedy frontier misses that isn't the tail-3 final row.
  disconfirm   -- a printed "FAIL" line naming the word, tail, survival,
                  and the missed row(s).

Three independent probes, all reusing the frozen, already-verified
zero_prefix_bitsliced_graph / greedy_matching machinery from
constant_tail_zero_prefix_bitsliced.py (no new graph definition -- a new
graph would be a new, unverified claim, not an extension of the old one):

  1. exhaustive continuation of the length census, time-boxed (Fibonacci
     growth of hard-core words makes full exhaustion slow well before
     memory becomes the limiter);
  2. large-length structured adversarial families, built by scaling the
     three known sharp/adversary words from RESULTS-SCALE-TELESCOPING.md
     (the tail-3 sharp word, the tail-2 repair word, the length-21
     derivative adversary) to run lengths far beyond 22 -- these are the
     patterns that broke *other* certificates (pointwise derivative, fixed
     selector) at small length, so they are the natural place to look for a
     greedy failure too, per the the project rules discipline of testing structure
     that is titled to catch it rather than generic random words;
  3. random hard-core words at large n (n up to a few thousand), many
     trials, for statistical coverage a targeted family cannot give.
"""

from __future__ import annotations

import argparse
import random
import time

from constant_tail_zero_prefix_bitsliced import (
    greedy_matching,
    zero_prefix_bitsliced_graph,
)
from constant_tail_zero_prefix_matching import correction
from rank_zero_separator import hard_core_prefixes


def check_word(word: tuple[int, ...], tail: int) -> tuple[bool, str]:
    """Return (ok, detail). ok=False is the kill condition firing."""
    graph, survival = zero_prefix_bitsliced_graph(word, tail)
    budget = correction(tail)
    greedy_pairs = greedy_matching(graph)
    greedy = len(greedy_pairs) + budget
    nonfinal_misses = [
        step for step in range(max(0, survival - 1)) if step not in greedy_pairs
    ]
    final_missed = (survival - 1) not in greedy_pairs if survival > 0 else False
    ok = True
    reasons = []
    if nonfinal_misses:
        ok = False
        reasons.append(f"nonfinal-misses={nonfinal_misses}")
    if tail == 2 and final_missed and survival > 0:
        ok = False
        reasons.append("final-row-missed(tail=2)")
    if greedy < survival:
        ok = False
        reasons.append(f"greedy={greedy}<survival={survival}")
    detail = (
        f"tail={tail} n={len(word)} W={''.join(map(str, word))} "
        f"survival={survival} greedy={greedy} " + " ".join(reasons)
    )
    return ok, detail


def run_exhaustive(first: int, last: int, time_budget: float) -> dict:
    start = time.time()
    result = {
        "reached_length": first - 1,
        "cases": 0,
        "failures": [],
        "timed_out": False,
    }
    for length in range(first, last + 1):
        length_start = time.time()
        length_cases = 0
        for word in hard_core_prefixes(length):
            for tail in (2, 3):
                ok, detail = check_word(word, tail)
                length_cases += 1
                if not ok:
                    result["failures"].append(detail)
        result["cases"] += length_cases
        result["reached_length"] = length
        elapsed = time.time() - start
        print(
            f"exhaustive length={length:2d} cases={length_cases:8d} "
            f"cum_cases={result['cases']:9d} "
            f"length_time={time.time()-length_start:7.2f}s "
            f"cum_time={elapsed:7.2f}s "
            f"failures_so_far={len(result['failures'])}",
            flush=True,
        )
        if result["failures"]:
            print("KILL CONDITION FIRED -- stopping exhaustive sweep")
            break
        if elapsed > time_budget:
            result["timed_out"] = True
            print(
                f"time budget {time_budget}s exceeded after length "
                f"{length}; stopping exhaustive sweep"
            )
            break
    return result


def scaled_families(max_run: int) -> list[tuple[str, tuple[int, ...]]]:
    """Scale the three known sharp/adversary words to much larger run
    lengths, preserving the structural feature each one exercises."""

    families = []
    # tail-3 sharp word "121": scale as 1 (21)^k, k up to max_run.
    for k in range(1, max_run + 1):
        w = (1,) + (2, 1) * k
        families.append((f"scaled-tail3-sharp k={k}", w))
    # tail-2 repair word "12212121212121212": prefix "122" then alternating
    # "12" repeated; scale the alternating run.
    for k in range(1, max_run + 1):
        w = (1, 2, 2) + (1, 2) * k
        families.append((f"scaled-tail2-repair k={k}", w))
    # length-21 derivative adversary "122212222222221212122": scale both the
    # long run of 2's and the trailing alternation independently.
    for k in range(1, max_run + 1):
        w = (1, 2, 2, 2, 1) + (2,) * (2 * k) + (1, 2, 1, 2, 1, 2, 2)
        families.append((f"scaled-derivative-adversary-run k={k}", w))
    for k in range(1, max_run + 1):
        w = (1, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 2, 2) + (2, 1) * k + (2, 2)
        families.append((f"scaled-derivative-adversary-tail k={k}", w))
    return families


def run_families(max_run: int) -> dict:
    result = {"cases": 0, "failures": [], "max_length_seen": 0}
    for label, word in scaled_families(max_run):
        # hard-core validity check (no consecutive 1's, alphabet {1,2})
        assert all(v in (1, 2) for v in word)
        assert all(
            not (word[i] == word[i + 1] == 1) for i in range(len(word) - 1)
        )
        for tail in (2, 3):
            ok, detail = check_word(word, tail)
            result["cases"] += 1
            result["max_length_seen"] = max(result["max_length_seen"], len(word))
            if not ok:
                result["failures"].append(f"{label}: {detail}")
    return result


def random_hard_core_word(n: int, rng: random.Random) -> tuple[int, ...]:
    word = []
    prev = None
    for _ in range(n):
        choices = [1, 2] if prev != 1 else [2]
        value = rng.choice(choices)
        word.append(value)
        prev = value
    return tuple(word)


def run_random(lengths: list[int], trials_per_length: int, seed: int) -> dict:
    rng = random.Random(seed)
    result = {"cases": 0, "failures": []}
    for n in lengths:
        length_failures = 0
        for _ in range(trials_per_length):
            word = random_hard_core_word(n, rng)
            for tail in (2, 3):
                ok, detail = check_word(word, tail)
                result["cases"] += 1
                if not ok:
                    length_failures += 1
                    result["failures"].append(detail)
        print(
            f"random n={n:5d} trials={trials_per_length} "
            f"failures={length_failures}",
            flush=True,
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exhaustive-first", type=int, default=23)
    parser.add_argument("--exhaustive-last", type=int, default=40)
    parser.add_argument("--exhaustive-time-budget", type=float, default=600.0)
    parser.add_argument("--scaled-max-run", type=int, default=400)
    parser.add_argument(
        "--random-lengths",
        type=int,
        nargs="+",
        default=[50, 100, 200, 500, 1000, 2000],
    )
    parser.add_argument("--random-trials-per-length", type=int, default=200)
    parser.add_argument("--seed", type=int, default=20260906)
    parser.add_argument("--skip-exhaustive", action="store_true")
    parser.add_argument("--skip-families", action="store_true")
    parser.add_argument("--skip-random", action="store_true")
    args = parser.parse_args()

    all_failures: list[str] = []

    if not args.skip_exhaustive:
        print("=== exhaustive continuation ===", flush=True)
        exhaustive = run_exhaustive(
            args.exhaustive_first, args.exhaustive_last, args.exhaustive_time_budget
        )
        print(
            f"exhaustive: reached_length={exhaustive['reached_length']} "
            f"cases={exhaustive['cases']} "
            f"failures={len(exhaustive['failures'])} "
            f"timed_out={exhaustive['timed_out']}"
        )
        all_failures += exhaustive["failures"]

    if not args.skip_families:
        print("=== scaled structured adversarial families ===", flush=True)
        families = run_families(args.scaled_max_run)
        print(
            f"families: cases={families['cases']} "
            f"max_length_seen={families['max_length_seen']} "
            f"failures={len(families['failures'])}"
        )
        all_failures += families["failures"]

    if not args.skip_random:
        print("=== random large-n sampling ===", flush=True)
        randres = run_random(
            args.random_lengths, args.random_trials_per_length, args.seed
        )
        print(f"random: cases={randres['cases']} failures={len(randres['failures'])}")
        all_failures += randres["failures"]

    print("=== SUMMARY ===")
    if all_failures:
        print(f"KILL CONDITION FIRED: {len(all_failures)} failure(s)")
        for f in all_failures[:20]:
            print(f"  {f}")
    else:
        print("no kill condition fired across all probes")


if __name__ == "__main__":
    main()
