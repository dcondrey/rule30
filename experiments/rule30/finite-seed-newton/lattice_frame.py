"""The relay lattice as a full-line orbit: columns, fronts, safe sets, and debt-free capture."""

from __future__ import annotations

from functools import cache
import hashlib
import json
from pathlib import Path

from defect_rank import core_step, normalize
from supports import nonnegative
from survivors import CAP_PATH, macro
from verify import numbered_block
from zero_suffix import DRIVE, cap_prefix_width, cap_states


HERE = Path(__file__).resolve().parent

# Lattice ones by phase: the full-line configuration with ones at sites 2 mod 7 at phase zero
# and its three Rule 30 successors (section 24 of RESULTS.md).
LATTICE_ONES = ({2}, {1, 2, 3}, {0, 1, 4}, {0, 2, 3, 4, 5, 6})
QUIET_HEADS = frozenset((2, 6, 10, 18, 26))
X_PROTECTED = (522, 674)


def lattice(site: int, time: int) -> int:
    return 1 if site % 7 in LATTICE_ONES[time % 4] else 0


def rule30(left: int, center: int, right: int) -> int:
    return (30 >> (4 * left + 2 * center + right)) & 1


def verify_lattice_orbit() -> dict:
    """The seven-periodic relay word is a period-four full-line orbit; columns by residue."""
    row = [lattice(site, 0) for site in range(7)]
    assert row == [0, 0, 1, 0, 0, 0, 0]
    columns = [[] for _ in range(7)]
    gates = 0
    for time in range(4):
        assert row == [lattice(site, time) for site in range(7)]
        for site in range(7):
            columns[site].append(row[site])
        row = [rule30(row[(site - 1) % 7], row[site], row[(site + 1) % 7]) for site in range(7)]
        gates += 7
    assert row == [lattice(site, 0) for site in range(7)]
    columns = tuple("".join(map(str, column)) for column in columns)
    assert columns == ("0011", "0110", "1101", "0101", "0011", "0001", "0001")
    assert columns[0] == "".join(map(str, DRIVE))
    return {"period": 4, "spatial_period": 7, "columns_by_residue": columns, "numbered_gates": gates}


def quiet_block(head: int, exterior: int, width: int = 10):
    """Microstep rows of a width-cell prefix with four exterior cells under drive 0011."""
    row = tuple((head >> i) & 1 for i in range(width)) + tuple((exterior >> i) & 1 for i in range(4))
    rows = [row]
    for wall in DRIVE:
        padded = (wall, *row)
        row = tuple(rule30(padded[i - 1], padded[i], padded[i + 1]) for i in range(1, len(row)))
        rows.append(row)
    return rows


def verify_quiet_columns(width: int = 10) -> dict:
    """quiet next block <=> x_3 at phase two is zero <=> head in Q_5; columns 1,2 are lattice columns."""
    nonnegative(width, "width")
    assert width >= 6
    checked = 0
    for head in range(2, 1 << width, 4):
        for exterior in range(16):
            rows = quiet_block(head, exterior, width)
            quiet_next = rows[4][0] == 0
            assert quiet_next == (rows[2][2] == 0)
            assert quiet_next == (head & 31 in QUIET_HEADS)
            gate = ((head >> 2) & 1) & (((head >> 3) | (head >> 4)) & 1)
            assert quiet_next == (gate == 0)
            column_one = "".join(str(rows[t][0]) for t in range(4))
            assert column_one == "0110"
            if quiet_next:
                column_two = "".join(str(rows[t][1]) for t in range(4))
                assert column_two == "1101"
                assert "".join(str(lattice(1, t)) for t in range(4)) == column_one
                assert "".join(str(lattice(2, t)) for t in range(4)) == column_two
            checked += 1
    return {"prefix_width": width, "exteriors": 16, "complete_cones": checked}


def front_step(residue: int, phase: int, right: int):
    """Exact next-step front of a lattice difference at F (residue mod 7) with x_{F+1} = right.

    Returns (advances, stays): advances means the new front is F-1, stays means it is F.
    Otherwise the new front is beyond F."""
    l_prev = lattice(residue - 1, phase)
    l_here = lattice(residue, phase)
    l_next = lattice(residue + 1, phase)
    advances = l_prev == 0
    stays = (l_here == 1 and right == 0) or (l_here == 0 and l_next == 0)
    return advances, stays


def verify_front_rule() -> dict:
    """Exhaust phase, residue and the cell right of the front against numbered gates."""
    checked = 0
    for phase in range(4):
        for residue in range(7):
            for right in (0, 1):
                for beyond in range(4):
                    site = 21 + residue
                    row = [lattice(i, phase) for i in range(45)]
                    row[site] ^= 1
                    row[site + 1] = right
                    row[site + 2] = (beyond >> 0) & 1
                    row[site + 3] = (beyond >> 1) & 1
                    nxt = [rule30(row[i - 1], row[i], row[i + 1]) for i in range(1, 44)]
                    diffs = [i for i in range(1, 43) if nxt[i - 1] != lattice(i, phase + 1)]
                    advances, stays = front_step(residue, phase, right)
                    front = diffs[0]
                    if advances:
                        assert front == site - 1
                    elif stays:
                        assert front == site
                    else:
                        assert front > site
                    assert nxt[site - 2] == lattice(site - 1, phase + 1) or advances
                    checked += 1
    schedule = {}
    for phase in range(4):
        schedule[phase] = sorted(residue for residue in range(7) if front_step(residue, phase, 0)[0])
    assert schedule == {0: [0, 1, 2, 4, 5, 6], 1: [0, 1, 5, 6], 2: [0, 3, 4, 6], 3: [2]}
    return {"cases": checked, "advancing_residues_by_phase": schedule}


@cache
def x_classes() -> dict:
    cap = next(c for c in json.loads(CAP_PATH.read_text()) if c["name"] == "X")
    assert cap["protected_width"] == 10
    classes = {}
    for word in cap_states():
        images = {macro(word | (exterior << 14)) & 16383 for exterior in range(16)}
        assert images <= cap_states()
        protected = {macro(word | (exterior << 14)) & 1023 for exterior in range(16)}
        assert len(protected) == 1
        classes[word] = word & 1023
    assert set(classes.values()) == set(X_PROTECTED)
    return classes


def greatest_safe(width: int):
    """Greatest set of width-cell words with head 01 closed under all sixteen exteriors."""
    nonnegative(width, "width")
    assert width >= 6
    size = 1 << width
    mask = size - 1
    images = [[macro(word | (exterior << width)) & mask for exterior in range(16)]
              for word in range(size)]
    alive = bytearray(1 if word & 3 == 2 else 0 for word in range(size))
    rounds = 0
    while True:
        rounds += 1
        changed = False
        for word in range(size):
            if alive[word] and any(not alive[image] for image in images[word]):
                alive[word] = 0
                changed = True
        if not changed:
            break
    return [word for word in range(size) if alive[word]], images, rounds


def captured(word: int, width: int) -> bool:
    prefix = cap_prefix_width(word)
    return prefix is not None and prefix <= width


def attraction_depth(safe: list[int], images, width: int) -> int:
    """Longest exterior path inside the safe set before an A_7^m X prefix; asserts acyclicity."""
    safe_set = set(safe)
    pending = {word for word in safe if not captured(word, width)}
    assert all(all(image in safe_set for image in images[word]) for word in safe)
    depth = {}
    layer = 0
    while pending:
        settled = {word for word in pending
                   if all(image not in pending for image in images[word])}
        assert settled, "a closed family of safe words avoids X"
        layer += 1
        for word in settled:
            depth[word] = layer
        pending -= settled
    return max(depth.values(), default=0)


def verify_safe_sets(widths: tuple[int, ...] = (14, 15, 16)) -> list[dict]:
    result = []
    x_classes()
    for width in widths:
        safe, images, rounds = greatest_safe(width)
        captured_words = [word for word in safe if captured(word, width)]
        depth = attraction_depth(safe, images, width)
        independent = 0
        for word in safe:
            assert word & 3 == 2
            for exterior in range(16):
                output, _ = numbered_block(word, exterior, width, DRIVE)
                assert output == images[word][exterior]
                independent += 1
        safe_set = set(safe)
        assert all(images[word][exterior] in safe_set for word in safe for exterior in range(16))
        expected = sum(1 for word in range(1 << width) if captured(word, width))
        assert len(captured_words) == expected
        result.append({"width": width, "safe_words": len(safe), "closure_rounds": rounds,
                       "captured_words": len(captured_words), "closed_non_X_families": 0,
                       "max_blocks_to_X_prefix": depth, "numbered_rule_transitions": independent,
                       "sha256": hashlib.sha256(json.dumps(safe).encode()).hexdigest()})
    return result


def debt_free_sweep(width: int, block_limit: int = 2000) -> dict:
    """Falsification run for (QC''): every normalized core's T-orbit reaches X."""
    nonnegative(width, "width")
    nonnegative(block_limit, "block_limit")
    unresolved = []
    slowest = (-1, None)
    deepest = (0, None)
    cores = 0
    for core in range(1 << width):
        if core & 127 == 2:
            continue
        cores += 1
        current, balance, minimum, block = core, 0, 0, 0
        while cap_prefix_width(current) is None:
            if block == block_limit:
                unresolved.append(core)
                break
            change, current = core_step(current)
            balance += change
            minimum = min(minimum, balance)
            block += 1
        else:
            if block > slowest[0]:
                slowest = block, core
        if minimum < deepest[0]:
            deepest = minimum, core
    return {"core_width_limit": width, "normalized_cores": cores, "block_limit": block_limit,
            "unresolved": unresolved, "latest_first_X_block": slowest[0],
            "latest_core": slowest[1], "minimum_debt": deepest[0], "minimum_debt_core": deepest[1]}


def lattice_row(span: int, time: int) -> int:
    return sum(lattice(site, time) << site for site in range(span))


def absorb_defect(defect: int, block_limit: int = 400) -> dict | None:
    """Evolve the two-sided lattice with a defect in one aligned period; find an X interface.

    The window is wider than the light cone of the defect through the block limit, so the
    boundary cells, reset to the lattice after every microstep, never influence the result."""
    nonnegative(defect, "defect")
    assert 1 <= defect < 128
    span = 8 * block_limit + 48
    origin = 7 * ((span // 2) // 7) + 1
    phases = [lattice_row(span, time) for time in range(4)]
    mask = (1 << span) - 1
    row = phases[0] ^ (defect << origin)
    leftmost = origin
    for block in range(block_limit + 1):
        diff = row ^ phases[0]
        front = (diff & -diff).bit_length() - 1
        leftmost = min(leftmost, front)
        aligned = front - (front - 1) % 7
        word = (row >> aligned) & 16383
        if aligned > 20 and diff & ((1 << aligned) - 1) == 0 and word in cap_states():
            return {"defect": defect, "block": block, "interface_site": aligned - origin,
                    "cap_word": word, "front_excursion": origin - leftmost}
        for time in range(4 * block, 4 * block + 4):
            row = (((row << 1) | lattice(-1, time)) ^ (row | (row >> 1))) & mask
            row = (row & ~(1 | (1 << (span - 1)))) | lattice(0, time + 1) | (lattice(span - 1, time + 1) << (span - 1))
    return None


def verify_single_period_defects(block_limit: int = 400) -> dict:
    records = []
    for defect in range(1, 128):
        record = absorb_defect(defect, block_limit)
        assert record is not None, f"defect {defect} not absorbed through block {block_limit}"
        records.append(record)
    return {"defects": len(records), "block_limit": block_limit,
            "latest_absorption_block": max(r["block"] for r in records),
            "largest_front_excursion": max(r["front_excursion"] for r in records),
            "interface_sites": sorted({r["interface_site"] for r in records}),
            "cap_words": sorted({r["cap_word"] for r in records}), "records": records}


def extended_safe_sets(low: int, high: int) -> list[dict]:
    """Sizes and X-attraction depths of S_n for wider windows, vectorized; needs numpy."""
    import numpy as np

    result = []
    for width in range(low, high + 1):
        size = 1 << width
        words = np.arange(size, dtype=np.uint64)
        mask = np.uint64(size - 1)
        images = np.empty((16, size), dtype=np.uint64)
        for exterior in range(16):
            rows = words | (np.uint64(exterior) << np.uint64(width))
            for wall in DRIVE:
                rows = ((rows << np.uint64(1)) | np.uint64(wall)) ^ (rows | (rows >> np.uint64(1)))
            images[exterior] = rows & mask
        alive = (words & np.uint64(3)) == np.uint64(2)
        while True:
            nxt = alive.copy()
            for exterior in range(16):
                nxt &= alive[images[exterior]]
            if np.array_equal(nxt, alive):
                break
            alive = nxt
        safe = np.nonzero(alive)[0]
        caught = np.array([captured(int(word), width) for word in safe], dtype=bool)
        pending = np.zeros(size, dtype=bool)
        pending[safe[~caught]] = True
        depth = 0
        while pending.any():
            blocked = np.zeros(size, dtype=bool)
            for exterior in range(16):
                blocked |= pending[images[exterior]]
            settled = pending & ~blocked
            assert settled.any(), "a closed family of safe words avoids X"
            pending &= ~settled
            depth += 1
        result.append({"width": width, "safe_words": int(len(safe)), "captured_words": int(caught.sum()),
                       "closed_non_X_families": 0, "max_blocks_to_X_prefix": depth})
        print(json.dumps(result[-1]), flush=True)
    return result


def main() -> None:
    import sys

    if len(sys.argv) == 4 and sys.argv[1] == "--extend":
        extended_safe_sets(int(sys.argv[2]), int(sys.argv[3]))
        return
    lattice_orbit = verify_lattice_orbit()
    columns = verify_quiet_columns()
    front = verify_front_rule()
    classes = {str(word): cls for word, cls in sorted(x_classes().items())}
    safe = verify_safe_sets()
    defects = verify_single_period_defects()
    sweep = debt_free_sweep(18)
    assert not sweep["unresolved"]
    report = {
        "status": "passed",
        "scope": "The relay lattice as a period-four full-line orbit; quietness is the phase-two pin of cell three with lattice columns at sites one and two; exact front kinematics; greatest tail-independent quiet sets funnel into X; every one-period lattice defect is absorbed into an X interface; the debt-free capture statement (QC'') is unfalsified. No universal termination theorem.",
        "lattice_orbit": lattice_orbit, "quiet_columns": columns, "front_rule": front,
        "x_protected_classes": classes, "safe_sets": safe,
        "single_period_defects": {key: value for key, value in defects.items() if key != "records"},
        "debt_free_sweep": sweep,
        "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("RESULTS.md", "lattice_frame.py", "test_lattice_frame.py",
                                "relay_debt.py", "defect_rank.py", "zero_suffix.py", "survivors.py", "verify.py")},
        "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
    }
    artifact = json.dumps({"single_period_defects": defects["records"]}, separators=(",", ":")) + "\n"
    (HERE / "lattice-defect-certificate.json").write_text(artifact)
    report["certificate"] = "lattice-defect-certificate.json"
    report["certificate_sha256"] = hashlib.sha256(artifact.encode()).hexdigest()
    (HERE / "lattice-frame-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "lattice_orbit", "quiet_columns", "front_rule",
                                                   "safe_sets", "single_period_defects", "debt_free_sweep")}, indent=2))


if __name__ == "__main__":
    main()
