"""Exact tail-independent quietness at the X window: the sixteen-exterior game is not exact, the exact
set at window 14 is certified by wider game windows, and every other head-01 word has a rising tail."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
from tempfile import TemporaryDirectory

from lattice_frame import front_step, greatest_safe, rule30
from survivors import CAP_PATH, macro
from zero_suffix import DRIVE


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "exact-tail-certificate.json"
WINDOW = 14
MOVES = ("advance", "stay", "retreat", "decision")
# Front moves by (phase, residue) from the front rule (87): a decision is resolved by x_{F+1}(t),
# zero keeping the front at F and one sending it beyond F.
FRONT_TABLE = {
    0: ("advance", "advance", "advance", "stay", "advance", "advance", "advance"),
    1: ("advance", "advance", "decision", "decision", "stay", "advance", "advance"),
    2: ("advance", "decision", "stay", "advance", "advance", "stay", "advance"),
    3: ("decision", "retreat", "advance", "decision", "decision", "decision", "decision"),
}


def front_moves() -> dict:
    """Classify every (phase, residue) by the exact front rule and check the table."""
    table = {}
    for phase in range(4):
        row = []
        for residue in range(7):
            advance0, stay0 = front_step(residue, phase, 0)
            advance1, stay1 = front_step(residue, phase, 1)
            assert advance0 == advance1
            if advance0:
                move = "advance"
            elif stay0 and stay1:
                move = "stay"
            elif not stay0 and not stay1:
                move = "retreat"
            else:
                assert stay0 and not stay1
                move = "decision"
            row.append(move)
        table[phase] = tuple(row)
    assert table == FRONT_TABLE
    decisions = sorted((phase, residue) for phase in range(4) for residue in range(7)
                       if table[phase][residue] == "decision")
    assert decisions == [(1, 2), (1, 3), (2, 1), (3, 0), (3, 3), (3, 4), (3, 5), (3, 6)]
    assert [(p, r) for p in range(4) for r in range(7) if table[p][r] == "retreat"] == [(3, 1)]
    return {"table": {str(phase): table[phase] for phase in range(4)},
            "decisions": decisions, "unconditional_retreat": [(3, 1)],
            "every_block_moves": every_block_moves(table), "always_stay": always_stay(table)}


def every_block_moves(table: dict) -> bool:
    """From any phase-zero residue, the four microsteps of a block contain an advance or a retreat."""
    for residue in range(7):
        front, moved = residue, False
        for phase in range(4):
            move = table[phase][front % 7]
            if move == "advance":
                front, moved = front - 1, True
            elif move in ("retreat", "decision"):
                moved = True
                break
        assert moved, residue
    return True


def always_stay(table: dict) -> dict:
    """Resolve every decision as stay from residue 5 at phase 3: the front returns to that
    position one period lower after twelve microsteps and three decisions."""
    front, phase, decisions = 5, 3, 0
    for _ in range(12):
        move = table[phase % 4][front % 7]
        assert move != "retreat"
        if move == "advance":
            front -= 1
        elif move == "decision":
            decisions += 1
        phase += 1
    assert front == -2 and phase % 4 == 3
    return {"microsteps": 12, "cells": 7, "decisions": decisions}


def empty_safe_sets(low: int = 6, high: int = 13) -> dict:
    """No window narrower than the X window carries a tail-independent quiet word."""
    sizes = {}
    for width in range(low, high + 1):
        safe, _, _ = greatest_safe(width)
        assert not safe, width
        sizes[str(width)] = 0
    return sizes


def images_table(width: int) -> list[list[int]]:
    mask = (1 << width) - 1
    return [[macro(word | (exterior << width)) & mask for exterior in range(16)] for word in range(1 << width)]


def game_depths(width: int, images: list[list[int]] | None = None) -> list[int]:
    """Forced-rise depth of every width-cell word in the sixteen-exterior game, -1 if never forced.

    Depth 0 is a word with x_1 = 1; depth k > 0 means some exterior sequence rises within k blocks and
    none within k-1."""
    images = images or images_table(width)
    size = 1 << width
    depth = [0 if word & 1 else -1 for word in range(size)]
    alive = [not word & 1 for word in range(size)]
    level = 0
    while True:
        level += 1
        nxt = [alive[word] and all(alive[image] for image in images[word]) for word in range(size)]
        newly = [word for word in range(size) if alive[word] and not nxt[word]]
        if not newly:
            break
        for word in newly:
            depth[word] = level
        alive = nxt
    return depth


def exterior_image_sizes() -> dict:
    """At a phase zero the next exterior (cells n+1..n+4 one block later) depends on cells n-3..n+8.
    For each value of cells n-3..n+4 count the distinct next exteriors over cells n+5..n+8."""
    sizes = {}
    for context in range(256):
        outputs = set()
        for free in range(16):
            cells = [(context >> i) & 1 for i in range(8)] + [(free >> i) & 1 for i in range(4)]
            for _ in range(4):
                cells = [rule30(cells[i - 1], cells[i], cells[i + 1]) for i in range(1, len(cells) - 1)]
            outputs.add(tuple(cells))
        sizes[len(outputs)] = sizes.get(len(outputs), 0) + 1
    assert max(sizes) < 16
    return {str(size): count for size, count in sorted(sizes.items())}


def reachable_window_gap(width: int = WINDOW, blocks: int = 2) -> int:
    """Head-01 words whose game-reachable windows after `blocks` blocks exceed the windows reached
    by actual tails of 4*blocks cells (the game set always contains the actual set)."""
    mask = (1 << width) - 1
    images = images_table(width)
    gap = 0
    for word in range(2, 1 << width, 4):
        game = {word}
        for _ in range(blocks):
            game = {images[w][e] for w in game for e in range(16)}
        actual = set()
        for tail in range(1 << (4 * blocks)):
            row, size = word | (tail << width), width + 4 * blocks
            for _ in range(blocks):
                row = macro(row) & ((1 << (size - 4)) - 1)
                size -= 4
            actual.add(row & mask)
        assert actual <= game
        gap += actual != game
    return gap


def alternating_word_images() -> dict:
    """The ten-cell alternating word 0101010101 maps to the protected X prefix 674 for every exterior."""
    word = 682
    assert format(word, "010b")[::-1] == "0101010101"
    images = {macro(word | (exterior << 10)) & 1023 for exterior in range(16)}
    assert images == {674}
    return {"word": word, "images": sorted(images)}


def pullback(width: int, wider_safe: set[int], level: int) -> set[int]:
    """Head-01 width-cell words all of whose level-cell extensions lie in the wider safe set."""
    return {word for word in range(2, 1 << width, 4)
            if all(word | (tail << width) in wider_safe for tail in range(1 << level))}


def exact_chain(exact: set[int], width: int = WINDOW) -> dict:
    """Exact sets below the window by the prefix law (104): a word is tail-independent iff both of
    its one-cell extensions are. Returns the sizes down to the first empty width and the members of
    the two narrowest nonempty widths."""
    current, sizes, members = set(exact), {}, {}
    while current:
        sizes[str(width)] = len(current)
        if len(current) <= 8:
            members[str(width)] = sorted(current)
        width -= 1
        current = {word for word in range(2, 1 << width, 4)
                   if word in current and (word | (1 << width)) in current}
    sizes[str(width)] = 0
    return {"sizes": sizes, "members": members, "least_width": width + 1}


def replay_witness(word: int, groups: list[int], width: int = WINDOW) -> int:
    """Per-cell Rule 30 replay of the finite row word|groups; returns the first rising block, which
    must equal the number of groups (the rise depends on exactly those cells)."""
    if not groups:
        raise ValueError("a witness needs at least one tail group")
    cells = [(word >> i) & 1 for i in range(width)]
    for group in groups:
        if not 0 <= group < 16:
            raise ValueError("tail groups are four cells")
        cells += [(group >> i) & 1 for i in range(4)]
    row = cells
    for block in range(len(groups) + 1):
        if row[0] == 1:
            if block != len(groups):
                raise ValueError(f"word {word} rises at block {block}, before its {len(groups)} groups")
            return block
        if block == len(groups):
            break
        for wall in DRIVE:
            padded = [wall, *row]
            row = [rule30(padded[i - 1], padded[i], padded[i + 1]) for i in range(1, len(row))]
    raise ValueError(f"word {word} does not rise within its witness")


def verify_certificate(certificate: dict) -> dict:
    """Check the partition of the head-01 14-cell words into the exact tail-independent set and
    words with replayed rising tails, and recompute what pure Python can recompute."""
    assert certificate["window"] == WINDOW
    exact = set(certificate["exact_words"])
    witnesses = {int(word): groups for word, groups in certificate["witnesses"].items()}
    head = set(range(2, 1 << WINDOW, 4))
    assert exact <= head and set(witnesses) <= head
    assert not exact & set(witnesses), "a rising tail for an exactly tail-independent word"
    assert exact | set(witnesses) == head, "the partition misses a head-01 word"
    safe14, images14, _ = greatest_safe(WINDOW)
    assert set(safe14) <= exact
    extras = {item["word"]: item["level"] for item in certificate["extras"]}
    assert set(extras) == exact - set(safe14)
    assert all(level >= 1 for level in extras.values())
    verified_levels = {}
    for level in (1, 2):
        wider, _, _ = greatest_safe(WINDOW + level)
        wider_set = set(wider)
        pulled = pullback(WINDOW, wider_set, level)
        assert set(safe14) <= pulled
        for word, minimal in extras.items():
            if minimal <= level:
                assert word in pulled, (word, level)
            elif level == 2:
                assert word not in pulled, (word, level)
        if level == 1:
            assert not any(word in wider_set and (word | (1 << WINDOW)) in wider_set
                           for word in range(2, 1 << WINDOW, 4) if word not in pulled)
        verified_levels[str(level)] = len(pulled)
    depths = game_depths(WINDOW, images14)
    assert {word for word in head if depths[word] < 0} == set(safe14)
    assert all(depths[word] > 0 for word in extras), "an extra is game-safe"
    assert all(depths[word] > 0 for word in witnesses)
    longest = 0
    for word, groups in witnesses.items():
        longest = max(longest, replay_witness(word, groups))
    for item in certificate["depth_agreement"]:
        level = item["K"]
        game = sum(1 for word in head if depths[word] < 0 or depths[word] > level)
        assert game == item["game"], (level, game, item)
        assert item["exact"] == item["game"], item
    chain = exact_chain(exact)
    assert chain["least_width"] == 10 and chain["members"]["10"] == [682]
    return {"head01_words": len(head), "exact_words": len(exact), "game_safe_words": len(safe14),
            "exact_chain": chain,
            "extras": len(extras), "extras_verified_in_pure_python": sum(1 for level in extras.values() if level <= 2),
            "extras_by_level": {str(level): sum(1 for value in extras.values() if value == level)
                                for level in sorted(set(extras.values()))},
            "pullback_sizes_recomputed": verified_levels, "witnesses": len(witnesses),
            "longest_witness_blocks": longest, "game_depth_max": max(depths[word] for word in head),
            "depth_agreement_levels": [item["K"] for item in certificate["depth_agreement"]]}


def compile_program(destination: Path) -> str:
    compiler = shlex.split(os.environ.get("CC", "cc"))
    if not compiler:
        raise ValueError("CC must name a compiler")
    version = subprocess.run([*compiler, "--version"], check=True, capture_output=True,
                             text=True).stdout.splitlines()[0]
    subprocess.run([*compiler, "-std=c11", "-O3", "-Wall", "-Wextra", "-Werror",
                    str(HERE / "search_rising_tails.c"), "-o", str(destination)], check=True, capture_output=True)
    return version


def numpy_safe(width: int):
    import numpy as np

    size = 1 << width
    words = np.arange(size, dtype=np.uint64)
    mask = np.uint64(size - 1)
    images = []
    for exterior in range(16):
        rows = words | (np.uint64(exterior) << np.uint64(width))
        for wall in DRIVE:
            rows = ((rows << np.uint64(1)) | np.uint64(wall)) ^ (rows | (rows >> np.uint64(1)))
        images.append((rows & mask).astype(np.uint32))
    alive = (np.arange(size, dtype=np.uint32) & np.uint32(3)) == np.uint32(2)
    while True:
        nxt = alive.copy()
        for exterior in range(16):
            nxt &= alive[images[exterior]]
        if np.array_equal(nxt, alive):
            break
        alive = nxt
    return alive


def numpy_pullbacks(high: int = 21) -> tuple[dict, dict]:
    """Minimal level at which each head-01 14-cell word becomes game-safe at a wider window."""
    import numpy as np

    base = np.arange(1 << WINDOW, dtype=np.int64)
    head = (base & 3) == 2
    minimal = {}
    sizes = {}
    for width in range(WINDOW, high + 1):
        alive = numpy_safe(width)
        level = width - WINDOW
        ok = head.copy()
        for tail in range(1 << level):
            ok &= alive[base | (tail << WINDOW)]
        for word in np.nonzero(ok)[0].tolist():
            minimal.setdefault(word, level)
        sizes[str(width)] = int(ok.sum())
    return minimal, sizes


def parse_output(text: str) -> tuple[dict, list[int]]:
    witnesses, failed = {}, []
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[1] == "FAIL":
            failed.append(int(parts[0]))
        else:
            word, blocks = int(parts[0]), int(parts[1])
            groups = list(map(int, parts[2:]))
            assert len(groups) == blocks
            witnesses[word] = groups
    return witnesses, failed


def produce(max_depth_agreement: int = 5, budget: int = 200000, max_blocks: int = 28,
            structured_groups: int = 2, structured_blocks: int = 300) -> dict:
    minimal, sizes = numpy_pullbacks()
    exact = sorted(minimal)
    safe14, images14, _ = greatest_safe(WINDOW)
    extras = sorted((word, level) for word, level in minimal.items() if word not in set(safe14))
    depths = game_depths(WINDOW, images14)
    with TemporaryDirectory() as tmp:
        program = Path(tmp) / "search_rising_tails"
        compiler = compile_program(program)
        agreement = []
        head = range(2, 1 << WINDOW, 4)
        for level in range(1, max_depth_agreement + 1):
            exact_count = int(subprocess.run([str(program), "depth", str(WINDOW), str(level)], check=True,
                                             capture_output=True, text=True).stdout)
            game = sum(1 for word in head if depths[word] < 0 or depths[word] > level)
            agreement.append({"K": level, "exact": exact_count, "game": game})
        safe_file, depth_file = Path(tmp) / "safe.txt", Path(tmp) / "depth.txt"
        safe_file.write_text("\n".join(map(str, exact)) + "\n")
        depth_file.write_text("\n".join(map(str, depths)) + "\n")
        search = subprocess.run([str(program), "search", str(WINDOW), str(safe_file), str(depth_file),
                                 str(max_blocks), str(budget)], check=True, capture_output=True, text=True)
        witnesses, failed = parse_output(search.stdout)
        structured = {}
        if failed:
            word_file = Path(tmp) / "words.txt"
            word_file.write_text("\n".join(map(str, failed)) + "\n")
            second = subprocess.run([str(program), "structured", str(WINDOW), str(word_file),
                                     str(structured_groups), str(structured_blocks)],
                                    check=True, capture_output=True, text=True)
            structured, unresolved = parse_output(second.stdout)
            assert not unresolved, f"unresolved words {unresolved}"
        witnesses.update(structured)
    return {"window": WINDOW, "exact_words": exact,
            "extras": [{"word": word, "level": level} for word, level in extras],
            "pullback_sizes": sizes,
            "search": {"compiler": compiler, "dfs_budget_per_depth": budget, "dfs_max_blocks": max_blocks,
                       "dfs_witnesses": len(witnesses) - len(structured),
                       "dfs_longest_blocks": max((len(g) for w, g in witnesses.items() if w not in structured), default=0),
                       "structured_witnesses": len(structured),
                       "structured_longest_blocks": max((len(g) for g in structured.values()), default=0),
                       "structured_free_groups": structured_groups, "structured_continuation_blocks": structured_blocks},
            "depth_agreement": agreement,
            "witnesses": {str(word): groups for word, groups in sorted(witnesses.items())}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--produce", action="store_true",
                        help="rebuild the certificate (needs numpy and a C11 compiler)")
    args = parser.parse_args()
    if args.produce:
        certificate = produce()
        CERTIFICATE.write_text(json.dumps(certificate, separators=(",", ":")) + "\n")
    certificate = json.loads(CERTIFICATE.read_text())
    report = {
        "status": "passed",
        "scope": "The sixteen-exterior game under-approximates exact tail-independent quietness; at the X window the exact set is 185 words, certified by game windows through 21, and every other head-01 word has a replayed rising tail. No universal attraction theorem.",
        "front_moves": front_moves(),
        "empty_safe_sets": empty_safe_sets(),
        "exterior_image_sizes": exterior_image_sizes(),
        "reachable_window_gap_two_blocks": reachable_window_gap(),
        "alternating_word": alternating_word_images(),
        "certificate_check": verify_certificate(certificate),
        "pullback_sizes": certificate["pullback_sizes"],
        "search": certificate["search"],
        "depth_agreement": certificate["depth_agreement"],
        "certificate": CERTIFICATE.name,
        "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest(),
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "exact_tails.py", "search_rising_tails.c", "test_exact_tails.py",
                                "lattice_frame.py", "survivors.py", "zero_suffix.py", "verify.py")},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    (HERE / "exact-tail-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "front_moves", "empty_safe_sets", "exterior_image_sizes",
                                                   "reachable_window_gap_two_blocks", "alternating_word",
                                                   "certificate_check", "pullback_sizes", "search", "depth_agreement")},
                     indent=2))


if __name__ == "__main__":
    main()
