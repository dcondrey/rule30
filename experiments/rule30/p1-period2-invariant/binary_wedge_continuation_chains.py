#!/usr/bin/env python3
"""Suffix relations among the maximal forced continuations of the binary wedge.

Section 4a of RESULTS-BINARY-WEDGE-HORIZON.md records that several extremal
continuations `Q` are nested: the length-`n+1` word is the length-`n` word with
its first two symbols deleted, `M` falling by two as `n` rises by one.  The
question left open there is whether that is a law.

This parses the `--continuations` output of `binary_wedge_census_exhaustive.py`
and reports every suffix relation among the collected words, so the answer does
not depend on reading a log by eye.  It also re-derives the distinct-`Q` tally,
which is the statistic section 4a summarises.
"""

from __future__ import annotations

import argparse
import re
from collections import defaultdict

HEAD = re.compile(
    r"n=\s*(\d+)\s+c=(\d)\s+M=\s*(\d+)\s+maximisers=\s*(\d+)\s+distinct Q=\s*(\d+)"
)
WORD = re.compile(r"Q = ([123]+)\s*$")


def parse(paths: list[str]) -> tuple[dict, dict]:
    """(n, c) -> (M, maximisers, distinct) and (n, c) -> [Q, ...]."""
    stats: dict[tuple[int, int], tuple[int, int, int]] = {}
    words: dict[tuple[int, int], list[str]] = defaultdict(list)
    key: tuple[int, int] | None = None
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                head = HEAD.search(line)
                if head:
                    n, c, m, count, distinct = (int(g) for g in head.groups())
                    key = (n, c)
                    stats[key] = (m, count, distinct)
                    continue
                word = WORD.search(line)
                if word and key is not None:
                    words[key].append(word.group(1))
    return stats, words


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+")
    args = parser.parse_args()

    stats, words = parse(args.logs)
    listed = sum(len(v) for v in words.values())
    declared = sum(d for _, _, d in stats.values())
    print(f"{len(stats)} (n,c) pairs, {declared} distinct Q declared, "
          f"{listed} listed", flush=True)
    if listed != declared:
        print("  NOTE: the script only prints Q when distinct Q <= 2, so a pair "
              "with more is counted but not listed.", flush=True)

    tally = defaultdict(int)
    for _, _, distinct in stats.values():
        tally[distinct] += 1
    print("distinct-Q tally: " + ", ".join(
        f"{count} pairs with {distinct}" for distinct, count in sorted(tally.items())
    ), flush=True)

    print("\nsuffix relations Q(n+1,c) == Q(n,c)[2:], same tail, consecutive lengths:",
          flush=True)
    hits = misses = 0
    for (n, c), longer in sorted(words.items()):
        nxt = words.get((n + 1, c))
        if not nxt:
            continue
        for a in longer:
            match = [b for b in nxt if b == a[2:]]
            if match:
                hits += 1
                print(f"  n={n}->{n + 1} c={c}  M {stats[(n, c)][0]} -> "
                      f"{stats[(n + 1, c)][0]}   {a} -> {a[2:]}", flush=True)
            else:
                misses += 1
    print(f"  {hits} hold, {misses} fail, over the consecutive same-tail pairs listed",
          flush=True)

    print("\nany other proper suffix relation among all listed words "
          "(either tail, any lengths):", flush=True)
    flat = [(k, w) for k, ws in sorted(words.items()) for w in ws]
    other = 0
    for (ka, a) in flat:
        for (kb, b) in flat:
            if a is b or len(b) >= len(a) or not a.endswith(b):
                continue
            tag = "  [the consecutive same-tail relation above]" if (
                kb == (ka[0] + 1, ka[1]) and len(a) - len(b) == 2
            ) else ""
            other += not tag
            print(f"  Q{ka} ends with Q{kb}   (drop {len(a) - len(b)}){tag}", flush=True)
    print(f"  {other} relations beyond the consecutive same-tail ones", flush=True)

    # The forward direction is definitional: Q(n+1) = Q(n)[2:] forces
    # M(n+1) = M(n) - 2, because M is the word length.  Only the converse
    # carries information, so it is the one reported.
    print("\nconverse only: does M(n+1) = M(n) - 2 imply the suffix relation?",
          flush=True)
    drop_two = held = 0
    for (n, c), (m, _count, _distinct) in sorted(stats.items()):
        nxt = stats.get((n + 1, c))
        if not nxt or nxt[0] != m - 2:
            continue
        drop_two += 1
        ok = any(b == a[2:] for a in words[(n, c)] for b in words.get((n + 1, c), []))
        held += ok
        print(f"  n={n}->{n + 1} c={c}  M {m} -> {nxt[0]}   "
              f"{'suffix relation HOLDS' if ok else 'suffix relation FAILS'}",
          flush=True)
    print(f"  {held} of {drop_two} steps with M(n+1) = M(n) - 2 also satisfy it",
          flush=True)


if __name__ == "__main__":
    main()
