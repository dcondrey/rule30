"""Independent finite controls for the written alternating-run transport proof."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def step(row):
    if not row:
        return set()
    return {
        i
        for i in range(min(row) - 1, max(row) + 2)
        if (30 >> ((int(i - 1 in row) << 2)
                   | (int(i in row) << 1) | int(i + 1 in row))) & 1
    }


def heights(row):
    result = {}
    for i in row:
        length = 1
        while (i - length in row) != (i - length + 1 in row):
            length += 1
        result[i] = length
    return result


def height_update(h, i):
    a = lambda j: h.get(j, 0)
    if a(i):
        return a(i) - 1
    if a(i - 1) and not a(i + 1):
        return 1 + a(i - 2)
    if not a(i - 1) and a(i + 1):
        if a(i - 2):
            return 1
        if not a(i - 3):
            return 2
        return 3 + a(i - 4)
    return 0


def tags(h, time):
    result = defaultdict(list)
    for i, height in sorted(h.items()):
        result[time + height - i].append(i)
    return dict(result)


def word(row, start, length):
    return tuple(int(start + k in row) for k in range(length))


def ordered_event_update(row):
    if not row:
        return set()
    occupied = sorted(row)
    output = {i for i in occupied if i - 1 not in row}
    output.update((occupied[0] - 1, occupied[-1] + 1))
    for left, right in zip(occupied, occupied[1:]):
        if right - left >= 3:
            output.update((left + 1, right - 1))
    return output


def fresh_gap_births(row, h):
    if not row:
        return {}
    occupied = sorted(row)
    fresh = {occupied[0] - 1: 2}
    if h[occupied[-1]] >= 2:
        fresh[occupied[-1] + 1] = 1
    for left, right in zip(occupied, occupied[1:]):
        gap = right - left
        if gap < 3:
            continue
        if h[left] >= 2:
            fresh[left + 1] = 1
        if gap == 3:
            fresh[right - 1] = 1
        elif gap == 4:
            if h[left] >= 2:
                fresh[right - 1] = 3
        else:
            fresh[right - 1] = 2
    return fresh


def finite_controls():
    counts = defaultdict(int)
    for bits in range(512):
        row = {i for i in range(9) if (bits >> i) & 1}
        h = heights(row)
        updated = step(row)
        actual = heights(updated)
        assert ordered_event_update(row) == updated
        counts["ordered_event_row_checks"] += 1
        for i in range(-1, 10):
            assert height_update(h, i) == actual.get(i, 0), (bits, i)
            counts["height_site_updates"] += 1

        history = [row]
        for _ in range(max(h.values(), default=0)):
            history.append(step(history[-1]))
        for i, height in h.items():
            assert all(i in history[t] for t in range(height))
            assert i not in history[height]
            counts["temporal_run_checks"] += 1

        before, after = tags(h, 0), tags(actual, 1)
        fresh = {i: height for i, height in actual.items()
                 if 1 + height - i not in before}
        assert fresh_gap_births(row, h) == fresh
        counts["fresh_gap_row_checks"] += 1
        for i, height in actual.items():
            if i in row:
                continue
            parent = None
            if i - 1 in row and i + 1 not in row and h.get(i - 2, 0):
                parent = i - 2
            elif (i - 1 not in row and i + 1 in row
                  and i - 2 not in row and i - 3 in row
                  and h.get(i - 4, 0)):
                parent = i - 4
            tag = 1 + height - i
            if parent is None:
                assert height <= 3 and tag not in before
                counts["fresh_carrier_noncollision_checks"] += 1
            else:
                assert tag == h[parent] - parent
        for tag, sites in after.items():
            assert sites == list(range(min(sites), max(sites) + 1, 2))
            assert len({i - actual[i] + 1 for i in sites}) == 1
            if tag not in before:
                assert max(actual[i] for i in sites) <= 3
                counts["new_tag_checks"] += 1

        for tag, sites in before.items():
            j = max(sites)
            extension = 0
            if word(row, j, 4) == (1, 1, 0, 0):
                extension = 2
                if word(row, j, 6) == (1, 1, 0, 0, 0, 1):
                    extension = 4
                consumed = h[j + 1] - (j + 1)
                assert h[j + 1] == 1
                assert before[consumed] == [j + 1]
                assert consumed not in after
                counts["consumed_neighbor_checks"] += 1
            following = sorted(i for i in row if i > j)
            gap_extension = 0
            if following and following[0] == j + 1:
                next_site = following[1] if len(following) > 1 else None
                if next_site is None or next_site >= j + 4:
                    gap_extension = 4 if next_site == j + 5 else 2
            assert gap_extension == extension
            counts["ordered_extension_checks"] += 1
            maximum = h[j] + extension - 1
            assert (tag in after) == (maximum > 0)
            descendants = [i for i in sites if h[i] > 1]
            if extension:
                descendants.append(j + 2)
            if extension == 4:
                descendants.append(j + 4)
            assert after.get(tag, []) == sorted(descendants)
            if maximum > 0:
                new_sites = after[tag]
                assert max(new_sites) == j + extension
                assert actual[j + extension] == maximum
                old_left = j - h[j] + 1
                assert all(i - actual[i] + 1 == old_left + 1
                           for i in new_sites)
                counts[f"surviving_extension_{extension}"] += 1
            else:
                counts["extinct_tags"] += 1
            counts["old_tag_checks"] += 1

    assert counts["surviving_extension_2"] > 0
    assert counts["surviving_extension_4"] > 0
    return {"finite_rows": 512, **dict(sorted(counts.items()))}


def singleton_control():
    expected = [{0}, {-1, 0, 1}, {-2, -1, 2}, {-3, -2, 0, 1, 2, 3}]
    row = {0}
    records = []
    for time in range(4):
        assert row == expected[time]
        h = heights(row)
        grouping = tags(h, time)
        records.append({"time": time, "support": sorted(row),
                        "heights": h, "tags": grouping})
        if time == 1:
            assert grouping[4] == [-1] and h[-1] == 2
            assert grouping[1] == [1] and h[1] == 1
        if time == 2:
            assert grouping[4] == [-1] and h[-1] == 1
            assert grouping[6] == [-2] and h[-2] == 2
            assert 1 not in grouping
        if time == 3:
            assert 4 not in grouping
            assert grouping[6] == [-2, 0] and h[0] == 3
            assert grouping[1] == [3] and h[3] == 1
        row = step(row)
    return records


def prefix_lineage_controls():
    records = []
    for depth in (1, 2, 4, 6):
        mask = (1 << (depth + 1)) - 1
        state = 1
        activity = []
        while True:
            row = {-k for k in range(depth + 1) if (state >> k) & 1}
            h = heights(row)
            grouping = tags(h, 0)
            bit = lambda k: (state >> k) & 1 if k >= 0 else 0
            indicator = (bit(depth) == bit(depth - 1)
                         and bool(bit(depth - 1) or bit(depth - 2)))
            assert indicator == (depth in grouping)
            activity.append(int(indicator))
            time = len(activity) - 1
            assert bit(0) == 1
            assert bit(1) == time % 2
            if depth >= 2:
                assert bit(2) == time % 2
                assert grouping[2] == ([0] if time % 2 == 0 else [-1])
                assert h[grouping[2][0]] == (2 if time % 2 == 0 else 1)
                assert (1 in grouping) == (time % 2 == 1)

            literal = {i - 1 for i in step(row) if -depth <= i - 1 <= 0}
            packed = (state ^ ((state << 1) | (state << 2))) & mask
            assert literal == {-k for k in range(depth + 1)
                               if (packed >> k) & 1}
            state = packed
            if state == 1:
                break
            assert len(activity) < 1 << depth
        period = len(activity)
        assert (1 << depth) % period == 0
        if depth != 2:
            assert activity[0] == 0
            run = maximum = 0
            for present in activity + activity:
                run = run + 1 if present else 0
                maximum = max(maximum, run)
            assert maximum <= period - 1
        else:
            assert all(activity)
            maximum = None
        records.append({"tag": depth, "prefix_period": period,
                        "activity": activity,
                        "maximum_cyclic_active_run": maximum})
    return records


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    controls = finite_controls()
    singleton = singleton_control()
    prefix_lineages = prefix_lineage_controls()
    result = {
        "status": "PASS",
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Finite independent controls; arbitrary-height theorem is a written proof.",
        "open_target": "Unbounded singleton center one-run lengths are not proved.",
        "controls": controls,
        "singleton_times_0_to_3": singleton,
        "finite_prefix_lineage_controls": prefix_lineages,
        "sha256": {name: digest(HERE / name) for name in ("RESULTS.md", "verify.py")},
    }
    if args.write:
        (HERE / "verification.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "controls": controls,
                      "prefix_cycles": [{"tag": r["tag"],
                                         "period": r["prefix_period"]}
                                        for r in prefix_lineages],
                      "receipt_written": args.write}, sort_keys=True))


if __name__ == "__main__":
    main()
