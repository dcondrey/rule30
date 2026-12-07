"""Exact tail-independent quietness beyond X: the one-step-realizable game is the wider window game,
captured windows are closed under every exterior, and the exact set at a window (15 by default, 16 with
--window 16) is the game pullback through 21, certified by a replayed rising tail for every other head-01
word. The prefix law is checked against the certified exact set one window narrower."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from exact_tails import (
    WINDOW as X_WINDOW, compile_program, exact_chain, game_depths, numpy_safe, parse_output, pullback,
    replay_witness,
)
from lattice_frame import greatest_safe, rule30
from survivors import CAP_PATH, macro
from zero_suffix import cap_prefix_width


HERE = Path(__file__).resolve().parent
WINDOW = 15
TOP = 21
ROW_BITS = 127  # the C search keeps a row in 128 bits and masks with (1 << width) - 1


def certificate_path(window: int) -> Path:
    return HERE / f"exact-window-{window}-certificate.json"


def verification_path(window: int) -> Path:
    return HERE / f"exact-window-{window}-verification.json"


def below_certificate_path(window: int) -> Path:
    """The certified exact set one window narrower: section 34's certificate at the X window, else the
    certificate of this producer at the previous window."""
    return HERE / "exact-tail-certificate.json" if window - 1 == X_WINDOW else certificate_path(window - 1)


CERTIFICATE = certificate_path(WINDOW)
VERIFICATION = verification_path(WINDOW)


def head_words(width: int) -> range:
    return range(2, 1 << width, 4)


def realizable_transitions(state: int, width: int) -> set[int]:
    """One-step-realizable successors of a (width+4)-cell state: the window moves by the sixteen-exterior
    block map and the next exterior is an image of the eight boundary cells with four free cells."""
    mask = (1 << width) - 1
    window, exterior = state & mask, state >> width
    next_window = macro(window | (exterior << width)) & mask
    boundary = [(state >> (width - 4 + i)) & 1 for i in range(8)]
    successors = set()
    for free in range(16):
        cells = boundary + [(free >> i) & 1 for i in range(4)]
        for _ in range(4):
            cells = [rule30(cells[i - 1], cells[i], cells[i + 1]) for i in range(1, len(cells) - 1)]
        successors.add(next_window | (sum(cell << i for i, cell in enumerate(cells)) << width))
    return successors


def realizable_game_is_wider_window(width: int = X_WINDOW) -> dict:
    """The realizable game on (width+4)-cell states has exactly the transitions of the sixteen-exterior
    game at window width+4, state by state."""
    wide = width + 4
    mask = (1 << wide) - 1
    checked = 0
    for state in head_words(wide):
        game = {macro(state | (free << wide)) & mask for free in range(16)}
        assert game == realizable_transitions(state, width), state
        checked += 1
    return {"window": width, "state_cells": wide, "states_checked": checked, "identical_transitions": True}


def captured_closure(low: int = X_WINDOW, high: int = TOP) -> dict:
    """Every captured word (an A_7^m X prefix inside the window) maps under every exterior to a captured
    word with the same prefix width, so the captured words form a closed family at every window."""
    counts = {}
    for width in range(low, high + 1):
        mask = (1 << width) - 1
        count = 0
        for word in head_words(width):
            prefix = cap_prefix_width(word)
            if prefix is None or prefix > width:
                continue
            count += 1
            for exterior in range(16):
                assert cap_prefix_width(macro(word | (exterior << width)) & mask) == prefix, (width, word, exterior)
        counts[str(width)] = count
    return counts


def minimal_levels(width: int, high: int) -> tuple[dict, dict]:
    """Least j such that every j-cell extension of a head-01 width-cell word is game-safe at width+j."""
    import numpy as np

    base = np.arange(1 << width, dtype=np.int64)
    head = (base & 3) == 2
    minimal, sizes = {}, {}
    for wide in range(width, high + 1):
        alive = numpy_safe(wide)
        level = wide - width
        ok = head.copy()
        for tail in range(1 << level):
            ok &= alive[base | (tail << width)]
        for word in np.nonzero(ok)[0].tolist():
            minimal.setdefault(word, level)
        sizes[str(wide)] = int(ok.sum())
    return minimal, sizes


def produce(window: int = WINDOW, top: int = TOP, budget: int = 200000, max_blocks: int = 28,
            structured_groups: int = 2, structured_blocks: int = 300, deep_budget: int = 0) -> dict:
    """Exact words by the pullback through `top`; a rising tail for every other head-01 word by the
    depth-first search, then the structured search on its failures, then (when deep_budget is set) the
    depth-first search again with that budget on the words both missed."""
    max_blocks = min(max_blocks, (ROW_BITS - window) // 4)  # the deepest lookahead row has window+4*limit cells
    minimal, sizes = minimal_levels(window, top)
    exact = sorted(minimal)
    safe, images, _ = greatest_safe(window)
    depths = game_depths(window, images)
    extras = sorted((word, level) for word, level in minimal.items() if word not in set(safe))
    with TemporaryDirectory() as tmp:
        program = Path(tmp) / "search_rising_tails"
        compiler = compile_program(program)
        safe_file, depth_file = Path(tmp) / "safe.txt", Path(tmp) / "depth.txt"
        safe_file.write_text("\n".join(map(str, exact)) + "\n")
        depth_file.write_text("\n".join(map(str, depths)) + "\n")
        search = subprocess.run([str(program), "search", str(window), str(safe_file), str(depth_file),
                                 str(max_blocks), str(budget)], check=True, capture_output=True, text=True)
        witnesses, failed = parse_output(search.stdout)
        structured, deep, unresolved = {}, {}, []
        if failed:
            word_file = Path(tmp) / "words.txt"
            word_file.write_text("\n".join(map(str, failed)) + "\n")
            second = subprocess.run([str(program), "structured", str(window), str(word_file),
                                     str(structured_groups), str(structured_blocks)],
                                    check=True, capture_output=True, text=True)
            structured, unresolved = parse_output(second.stdout)
        if unresolved and deep_budget:
            deep_file = Path(tmp) / "deep.txt"
            deep_file.write_text("\n".join(map(str, unresolved)) + "\n")
            third = subprocess.run([str(program), "search", str(window), str(safe_file), str(depth_file),
                                    str(max_blocks), str(deep_budget), str(deep_file)],
                                   check=True, capture_output=True, text=True)
            deep, unresolved = parse_output(third.stdout)
        witnesses.update(structured)
        witnesses.update(deep)
    first = {word: groups for word, groups in witnesses.items() if word not in structured and word not in deep}
    return {"window": window, "top_game_window": top, "exact_words": exact,
            "extras": [{"word": word, "level": level} for word, level in extras],
            "pullback_sizes": sizes, "unresolved": sorted(unresolved),
            "search": {"compiler": compiler, "dfs_budget_per_depth": budget, "dfs_max_blocks": max_blocks,
                       "dfs_witnesses": len(first),
                       "dfs_longest_blocks": max((len(g) for g in first.values()), default=0),
                       "structured_witnesses": len(structured),
                       "structured_longest_blocks": max((len(g) for g in structured.values()), default=0),
                       "structured_free_groups": structured_groups, "structured_continuation_blocks": structured_blocks,
                       "deep_dfs_budget_per_depth": deep_budget, "deep_dfs_witnesses": len(deep),
                       "deep_dfs_longest_blocks": max((len(g) for g in deep.values()), default=0)},
            "witnesses": {str(word): groups for word, groups in sorted(witnesses.items())}}


def verify_certificate(certificate: dict, below: set[int], window: int = WINDOW) -> dict:
    """Partition of the head-01 window-cell words into the exact set and replayed rising tails; prefix law
    against the certified exact set one window narrower; pure-Python recomputation of levels zero and one."""
    assert certificate["window"] == window and not certificate["unresolved"]
    exact = set(certificate["exact_words"])
    witnesses = {int(word): groups for word, groups in certificate["witnesses"].items()}
    head = set(head_words(window))
    assert exact <= head and set(witnesses) <= head
    assert not exact & set(witnesses), "a rising tail for an exactly tail-independent word"
    assert exact | set(witnesses) == head, "the partition misses a head-01 word"
    safe, images, _ = greatest_safe(window)
    assert set(safe) <= exact
    extras = {item["word"]: item["level"] for item in certificate["extras"]}
    assert set(extras) == exact - set(safe) and all(level >= 1 for level in extras.values())
    wider = set(greatest_safe(window + 1)[0])
    pulled = pullback(window, wider, 1)
    assert set(safe) <= pulled
    assert {word for word, level in extras.items() if level == 1} == pulled - set(safe)
    depths = game_depths(window, images)
    assert {word for word in head if depths[word] < 0} == set(safe)
    assert all(depths[word] > 0 for word in extras) and all(depths[word] > 0 for word in witnesses)
    longest = max(replay_witness(word, groups, window) for word, groups in witnesses.items())
    # prefix law (104): the exact set one window narrower is exactly the words with both one-cell extensions exact
    narrower = window - 1
    prefixes = {word for word in head_words(narrower) if word in exact and (word | (1 << narrower)) in exact}
    assert prefixes == below, f"prefix law fails against the certified exact set at window {narrower}"
    chain = exact_chain(exact, window)
    assert chain["sizes"][str(narrower)] == len(below) and chain["least_width"] == 10 and chain["members"]["10"] == [682]
    new_words = {word for word in exact if (word & ((1 << narrower) - 1)) not in below}
    return {"head01_words": len(head), "exact_words": len(exact), "game_safe_words": len(safe),
            "extras": len(extras),
            "extras_by_level": {str(level): sum(1 for value in extras.values() if value == level)
                                for level in sorted(set(extras.values()))},
            f"extensions_of_exact_{narrower}": 2 * len(below), f"new_words_at_{window}": len(new_words),
            "witnesses": len(witnesses), "longest_witness_blocks": longest,
            "game_depth_max": max(depths[word] for word in head), "exact_chain": chain}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--produce", action="store_true", help="rebuild the certificate (needs numpy and cc)")
    parser.add_argument("--window", type=int, default=WINDOW, help="window to certify (default 15)")
    parser.add_argument("--top", type=int, default=TOP, help="widest game window of the pullback (default 21)")
    parser.add_argument("--budget", type=int, default=200000, help="depth-first search nodes per depth")
    parser.add_argument("--max-blocks", type=int, default=28, help="depth-first search depth in blocks")
    parser.add_argument("--structured-groups", type=int, default=2, help="free groups of the structured search")
    parser.add_argument("--structured-blocks", type=int, default=300, help="continuation blocks of the structured search")
    parser.add_argument("--deep-budget", type=int, default=0,
                        help="nodes per depth of a second depth-first search on the words both searches miss")
    args = parser.parse_args()
    window, top = args.window, args.top
    if not X_WINDOW < window < top:
        raise SystemExit(f"window must lie strictly between {X_WINDOW} and the top game window")
    certificate_file, below_file = certificate_path(window), below_certificate_path(window)
    if args.produce:
        certificate = produce(window, top, args.budget, args.max_blocks, args.structured_groups,
                              args.structured_blocks, args.deep_budget)
        certificate_file.write_text(json.dumps(certificate, separators=(",", ":")) + "\n")
    certificate = json.loads(certificate_file.read_text())
    top = certificate["top_game_window"]  # the check form reports the pullback the certificate was built with
    below = set(json.loads(below_file.read_text())["exact_words"])
    report = {
        "status": "passed",
        "scope": f"The one-step-realizable game is the game four cells wider; captured windows are closed under every exterior; the exact tail-independent set at window {window} equals the game pullback through {top}, so exact fragility holds at window {window}. No universal attraction theorem.",
        "realizable_game": realizable_game_is_wider_window(),
        "captured_closure": captured_closure(high=top),
        "certificate_check": verify_certificate(certificate, below, window),
        "pullback_sizes": certificate["pullback_sizes"],
        "search": certificate["search"],
        "certificate": certificate_file.name,
        "below_certificate": below_file.name,
        "certificate_sha256": hashlib.sha256(certificate_file.read_bytes()).hexdigest(),
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "exact_window.py", "exact_tails.py", "search_rising_tails.c",
                                "test_exact_window.py", below_file.name, "lattice_frame.py",
                                "survivors.py", "zero_suffix.py", "verify.py")},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    verification_path(window).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "realizable_game", "captured_closure",
                                                   "certificate_check", "pullback_sizes", "search")}, indent=2))


if __name__ == "__main__":
    main()
