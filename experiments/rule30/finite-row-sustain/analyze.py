"""Summarise generated/sustain_state.json: the overhang K(W) = T_c(W) - W per word.

Prints per (rule, word) the width range reached, K's minimum, maximum, mean and the
least-squares slope of K against W over the upper half of the widths (the trend test),
the per-phase maxima, and the solver time growth. Writes generated/summary.json.
No reading is attached here; RESULTS.md does that.
"""
from __future__ import annotations
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def slope(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    return None if sxx == 0 else sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx


def main(path):
    state = json.load(open(path))
    by = collections.defaultdict(dict)
    for r in state["results"]:
        by[(r["rule"], r["word"], r["phase"])][r["W"]] = r
    summary = {}
    words = sorted({(k[0], k[1]) for k in by})
    for rule, word in words:
        phases = sorted(k[2] for k in by if k[:2] == (rule, word))
        Wmax_common = min(max(by[(rule, word, f)]) for f in phases)
        rows = []
        for f in phases:
            for W, r in by[(rule, word, f)].items():
                if r["status"] == "exact":
                    rows.append((W, r["T"] - W, f, r["seconds"]))
        rows.sort()
        Ws = [w for w, *_ in rows]
        Ks = [k for _, k, *_ in rows]
        # T_c(W) = max over phases, so K(W) = max over phases at that width
        Kmax_by_W = collections.defaultdict(int)
        for W, K, f, _ in rows:
            Kmax_by_W[W] = max(Kmax_by_W[W], K)
        xs = sorted(W for W in Kmax_by_W if W <= Wmax_common)
        ys = [Kmax_by_W[W] for W in xs]
        half = xs[len(xs) // 2:]
        upper_slope = slope(half, [Kmax_by_W[W] for W in half])
        times = sorted((W, s) for W, _, _, s in rows)
        decades = {}
        for W, s in times:
            decades.setdefault(W // 10 * 10, []).append(s)
        summary[f"rule{rule}:{word}"] = dict(
            phases=phases, Wmax_by_phase={f: max(by[(rule, word, f)]) for f in phases},
            Wmax_common=Wmax_common, n_results=len(rows),
            K_min=min(Ks), K_max=max(Ks), K_mean=round(sum(Ks) / len(Ks), 2),
            K_argmax=[(W, f) for W, K, f, _ in rows if K == max(Ks)][:5],
            K_of_W_over_phases={W: Kmax_by_W[W] for W in xs},
            upper_half_slope=None if upper_slope is None else round(upper_slope, 4),
            upper_half_widths=[half[0], half[-1]] if half else None,
            median_seconds_by_decade={d: round(sorted(v)[len(v) // 2], 1)
                                      for d, v in sorted(decades.items())},
            stopped={f: by[(rule, word, f)][max(by[(rule, word, f)])]["status"]
                     for f in phases},
        )
        s = summary[f"rule{rule}:{word}"]
        print(f"rule {rule} {word}: W to {s['Wmax_by_phase']} (common {Wmax_common}), "
              f"K in [{s['K_min']}, {s['K_max']}] mean {s['K_mean']}, "
              f"upper-half slope {s['upper_half_slope']} over W {s['upper_half_widths']}, "
              f"stopped {s['stopped']}")
        print("   median s by decade:", s["median_seconds_by_decade"])
    json.dump(summary, open(os.path.join(HERE, "generated", "summary.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "generated", "sustain_state.json"))
