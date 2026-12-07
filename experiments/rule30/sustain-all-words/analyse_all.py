"""Summary statistics of PREREGISTRATION.txt from allwords.out (first pass, W <= 70) and
ext_results.jsonl (second pass, W 71 to 100). Usage: analyse_all.py > analysis.txt"""
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINE = re.compile(r"rule (\d+) (\d+) f(\d+) W=(\d+) T=(-?\d+) (\w+)")


def load():
    rows = {}
    for line in open(HERE / "allwords.out"):
        m = LINE.search(line)
        if m:
            rows[(int(m[1]), m[2], int(m[3]), int(m[4]))] = (int(m[5]), m[6])
    for line in open(HERE / "ext_results.jsonl"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if "W" in r:
            rows[(30, r["word"], r["phase"], r["W"])] = (r["T"], r["status"])
    return rows


def slope(points):
    n = len(points)
    mx = sum(x for x, _ in points) / n
    my = sum(y for _, y in points) / n
    den = sum((x - mx) ** 2 for x, _ in points)
    return sum((x - mx) * (y - my) for x, y in points) / den if den else float("nan")


def main():
    rows = load()
    status = defaultdict(int)
    for (_, _, _, _), (_, s) in rows.items():
        status[s] += 1
    print("rows by status:", dict(status))
    words = sorted({w for (r, w, _, _) in rows if r == 30}, key=lambda w: (len(w), w))
    print("rule 30 words:", len(words))
    best = {}
    for w in words:
        phases = sorted({f for (r, ww, f, _) in rows if r == 30 and ww == w})
        t_of_w = {}
        for W in sorted({W for (r, ww, _, W) in rows if r == 30 and ww == w}):
            vals = [rows[(30, w, f, W)] for f in phases if (30, w, f, W) in rows]
            exact = [t for t, s in vals if s == "exact"]
            if len(vals) == len(phases) and len(exact) == len(phases):
                t_of_w[W] = max(exact)
        best[w] = t_of_w
    print("word, widths with every phase exact, last W, T at last W, overhang T-W, upper-half slope")
    worst = []
    for w, d in best.items():
        if not d:
            continue
        Ws = sorted(d)
        half = [(W, d[W]) for W in Ws[len(Ws) // 2:]]
        s = slope(half) if len(half) > 1 else float("nan")
        worst.append((s, w, Ws[-1], d[Ws[-1]]))
    worst.sort(reverse=True)
    for s, w, W, T in worst[:12]:
        print(f"  {w:>9s} lastW={W:3d} T={T:4d} T-W={T - W:4d} slope={s:.3f}")
    print("maximum over words of the upper-half slope:", f"{worst[0][0]:.3f}" if worst else "none")
    print("minimum:", f"{worst[-1][0]:.3f}" if worst else "none")
    print("words with upper-half slope above 1:", sum(1 for s, *_ in worst if s > 1), "of", len(worst))
    by_period = defaultdict(list)
    for s, w, W, T in worst:
        by_period[len(w)].append(s)
    for p in sorted(by_period):
        v = by_period[p]
        print(f"  period {p}: words {len(v)}, slope range {min(v):.3f} to {max(v):.3f}")
    budget = [(k, v) for k, v in rows.items() if v[1] != "exact"]
    print("non-exact rows:", len(budget))
    for k, v in sorted(budget, key=lambda kv: kv[0][3])[:10]:
        print("  ", k, v)
    control = [(k, v) for k, v in rows.items() if k[0] != 30]
    print("control rows (other rule):", len(control))


if __name__ == "__main__":
    main()
