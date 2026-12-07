"""Exact subset exploration of the frozen strip relation; survival is not realization."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections import deque
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "family-seam"))
sys.path.insert(0, str(HERE.parent / "ladder-rung2"))
import strip_sets as ss
import verify_strip as vs
from controls import rule90_control

WORDS = {g: "0" * g + "1" for g in range(1, 5)}


def canonical(word):
    word = tuple(word)
    for p in range(1, len(word) + 1):
        if len(word) % p == 0 and word == word[:p] * (len(word) // p):
            word = word[:p]
            break
    return min(word[i:] + word[:i] for i in range(len(word)))


def summarize_cycles(edges, count):
    """SCCs use ALL recorded edges, including cross edges, not a BFS tree."""
    rows, cols = [], []
    adj = [[] for _ in range(count)]
    for a, row in enumerate(edges):
        for g, b in enumerate(row, 1):
            if b >= 0:
                rows.append(a)
                cols.append(b)
                adj[a].append((g, b))
    graph = csr_matrix(
        (np.ones(len(rows), dtype=np.uint8), (rows, cols)), shape=(count, count)
    )
    _, labels = connected_components(graph, directed=True, connection="strong")
    groups = {}
    for a in range(count):
        groups.setdefault(int(labels[a]), []).append(a)
    cyclic = []
    candidates = set()
    for group in groups.values():
        members = set(group)
        internal = [(a, g, b) for a in group for g, b in adj[a] if b in members]
        if len(group) == 1 and not internal:
            continue
        simple = all(sum(b in members for _, b in adj[a]) == 1 for a in group)
        cyclic.append(
            {
                "size": len(group),
                "internal_edges": len(internal),
                "simple_cycle": simple,
                "first_node": group[0],
            }
        )
        # One return cycle per internal edge, up to 100 distinct representatives.
        # This catalogue is explicitly NOT all cycles in a branching SCC.
        for a, g, b in internal:
            if len(candidates) >= 100:
                break
            queue = deque([b])
            parent = {b: None}
            while queue and a not in parent:
                c = queue.popleft()
                for letter, d in adj[c]:
                    if d in members and d not in parent:
                        parent[d] = (c, letter)
                        queue.append(d)
            assert a in parent
            rev = []
            c = a
            while c != b:
                c, letter = parent[c]
                rev.append(letter)
            candidates.add(canonical([g] + list(reversed(rev))))
    return sorted(cyclic, key=lambda x: -x["size"]), sorted(candidates)


def run(width, cap):
    start = time.monotonic()
    transitions = vs.tables(width, 30)
    regressions = []
    seeds = [("universe", np.arange(1, 1 << width, 2, dtype=np.uint32))]
    for gaps in ((1,), (2,), (4,), (4, 1)):
        word = "".join(WORDS[g] for g in gaps)
        rows, counts = ss.fixed_point(width, word)
        independent, counts2 = vs.fixed(width, word, transitions)
        assert np.array_equal(rows, independent) and counts == counts2 and len(rows)
        regressions.append({"gaps": gaps, "counts": counts, "exact_sets_agree": True})
        seeds.append((str(gaps), rows))
    index, keys, depths, parents, edges = {}, [], [], [], []

    def intern(rows, depth, parent):
        key = rows.astype("<u4", copy=False).tobytes()
        if key not in index:
            index[key] = len(keys)
            keys.append(key)
            depths.append(depth)
            parents.append(parent)
        return index[key]

    seed_ids = {name: intern(rows, 0, None) for name, rows in seeds}
    crosschecks = 0
    total_bytes = sum(len(k) for k in keys)
    curve = []
    done = 0
    stopped = False
    while done < len(keys):
        row = []
        rows = np.frombuffer(keys[done], dtype="<u4")
        for g in range(1, 5):
            child = ss.block(rows, WORDS[g], width)
            if done < 200 or done % 1000 == 0:
                independent = vs.image(rows, WORDS[g], transitions)
                assert np.array_equal(child, independent)
                crosschecks += 1
            if not len(child):
                row.append(-1)
                continue
            before = len(keys)
            target = intern(child, depths[done] + 1, (done, g))
            if len(keys) > before:
                total_bytes += len(keys[-1])
            row.append(target)
            if len(keys) > cap:
                stopped = True
                row.extend([-2] * (4 - len(row)))
                break
        edges.append(row)
        done += 1
        if done == 1 or done % 1000 == 0 or stopped:
            point = {
                "expanded": done,
                "discovered": len(keys),
                "depth": depths[done - 1],
                "stored_row_bytes": total_bytes,
                "seconds": time.monotonic() - start,
            }
            curve.append(point)
            print(json.dumps({"width": width, "progress": point}), flush=True)
            (HERE / f"progress-w{width}.json").write_text(
                json.dumps(curve, indent=2) + "\n"
            )
        if stopped:
            break
    sccs, candidates = summarize_cycles(edges, len(keys))
    hashes = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (Path(ss.__file__), Path(vs.__file__))
    }
    out = {
        "width": width,
        "cap": cap,
        "closed": not stopped,
        "stop_reason": "node_cap" if stopped else "closure",
        "seed_ids": seed_ids,
        "discovered": len(keys),
        "expanded": done,
        "stored_row_bytes": total_bytes,
        "max_depth": max(depths),
        "curve": curve,
        "regressions": regressions,
        "independent_image_checks": crosschecks,
        "cyclic_sccs": sccs,
        "representative_gap_cycles": candidates,
        "representatives_exhaust_all_cycles": all(s["simple_cycle"] for s in sccs)
        and len(candidates) < 100,
        "source_sha256": hashes,
        "seconds": time.monotonic() - start,
    }
    (HERE / f"results-w{width}.json").write_text(json.dumps(out, indent=2) + "\n")
    # Persist the finite transition graph, subset contents and offsets for replay.
    offsets = np.cumsum([0] + [len(k) // 4 for k in keys], dtype=np.int64)
    np.savez_compressed(
        HERE / f"graph-w{width}.npz",
        offsets=offsets,
        rows=np.frombuffer(b"".join(keys), dtype="<u4"),
        edges=np.asarray(edges, dtype=np.int32),
        depths=np.asarray(depths),
    )
    print(json.dumps(out), flush=True)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--widths", nargs="+", type=int, default=[20, 24])
    parser.add_argument("--cap", type=int, default=100000)
    args = parser.parse_args()
    control = rule90_control(6)
    assert all(r["L90_bijective"] and r["torus_ok"] for r in control)
    r90 = np.arange(1, 1 << 8, 2, dtype=np.uint32)
    assert all(
        np.array_equal(ss.block(r90, word, 8, 90), r90) for word in WORDS.values()
    )
    (HERE / "controls.json").write_text(
        json.dumps(
            {"rung2": control, "rule90_all_four_gaps_fix_universe": True}, indent=2
        )
        + "\n"
    )
    for width in args.widths:
        if run(width, args.cap)["stop_reason"] == "node_cap":
            break


if __name__ == "__main__":
    main()
