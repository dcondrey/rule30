"""Aggregate the per-state records of bfs_exponent.c into bfs_exponent_E{E}.json (the format of bfs_exponent_int.py).

Reads <prefix>.bin (uint16 width, uint8 exponent, int16 last, int16 entry, uint16 events per state, in BFS order),
<prefix>_args.json (per-exponent extremal strips) and the C program's log line for the state count and the
number of period-decreasing transitions; writes E, states, blocks, period_drops, by_exponent, F (largest last
event over strips of least width <= w), strips_by_width and the histogram over (exponent, last, entry).
Usage: uv run --no-project --with numpy python bfs_exponent_post.py E prefix log BLOCKS [out.json]
"""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    E, prefix, log, blocks = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4])
    out = sys.argv[5] if len(sys.argv) > 5 else f"{HERE}/bfs_exponent_E{E}.json"
    head = re.search(r"E=(\d+): (\d+) reachable strips \(periods <= (\d+)\).*max depth (\d+); transitions with a period decrease: (\d+)", open(log).read())
    assert head and int(head.group(1)) == E and int(head.group(3)) == 1 << E, log
    states, maxdepth, drops = int(head.group(2)), int(head.group(4)), int(head.group(5))
    dt = np.dtype([("w", "<u2"), ("e", "u1"), ("last", "<i2"), ("entry", "<i2"), ("nev", "<u2")])
    assert dt.itemsize == 9
    rec = np.fromfile(prefix + ".bin", dtype=dt)
    assert len(rec) == states, (len(rec), states)
    args = json.load(open(prefix + "_args.json"))
    by_e = {}
    for e in np.unique(rec["e"]):
        m = rec["e"] == e
        d = dict(strips=int(m.sum()), never=int((rec["entry"][m] < 0).sum()), max_last=int(rec["last"][m].max()), max_entry=int(rec["entry"][m].max()),
                 arg=args[str(int(e))]["arg"])
        assert (d["strips"], d["never"], d["max_last"], d["max_entry"]) == tuple(args[str(int(e))][k] for k in ("strips", "never", "max_last", "max_entry"))
        by_e[str(int(e))] = d
    widths = np.arange(1, maxdepth + 2)
    cnt = np.bincount(rec["w"], minlength=maxdepth + 2)[1:]
    assert cnt.sum() == states and cnt[-1] > 0
    per_w = np.full(maxdepth + 2, -1, dtype=np.int64)
    np.maximum.at(per_w, rec["w"], rec["last"].astype(np.int64))
    F = np.maximum.accumulate(per_w[1:])
    keys = np.stack([rec["e"].astype(np.int64), rec["last"].astype(np.int64) + 1, rec["entry"].astype(np.int64) + 1], axis=1)
    u, c = np.unique(keys, axis=0, return_counts=True)
    hist = [[int(b), int(l) - 1, int(n) - 1, int(k)] for (b, l, n), k in zip(u, c)]
    for e in sorted(by_e, key=int):
        d = by_e[e]; a = d["arg"]
        print(f"  exponent {e}: {d['strips']} strips, never entered {d['never']}, E({e}) = max last event {d['max_last']} (entry {a['entry']}, width {a['width']}), max entry over exponent {d['max_entry']}")
    print("  F_E(w): " + " ".join(f"{w}:{F[w - 1]}" for w in widths if w <= 20 or F[w - 1] != F[w - 2]))
    json.dump(dict(E=E, states=states, blocks=blocks, period_drops=drops, by_exponent=by_e,
                   F={str(int(w)): int(F[w - 1]) for w in widths}, strips_by_width={str(int(w)): int(cnt[w - 1]) for w in widths}, hist=hist), open(out, "w"))
    print(f"  wrote {out}: {states} strips, max least width {maxdepth + 1}, {len(hist)} histogram rows")


if __name__ == "__main__":
    main()
