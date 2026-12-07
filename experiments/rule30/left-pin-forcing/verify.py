"""Independent check of the left-pin-forcing artifacts, with corrupted-input controls.

None of the checks reuses the left-completion or anti-diagonal code that produced them:
  1. left-only sustain: every left half y of width W (cells -W..-1) is simulated forward in
     the driven left half-plane on a plain list, and T_L(W, f) is the first one-time t at
     which the pin l_t = 1 XOR c_(t+1) fails, maximised over y. Compared with
     extend_<word>.json and left_only_sustain.json at every width both cover with W <= 10;
  2. forced cells: for 0111 every assignment of the free bits u is enumerated explicitly and
     each cell of columns -1..-16 at block 0 is checked for being constant, against the
     table printed by forced_phases.py (recorded below as FORCED_0111);
  3. late traces: the distinct windows (x_1(W), ..., x_1(W+J-1)) of the driven right
     half-line over all R of width 12, J = 160, on a plain-list simulator, against
     late_trace_counts_<word>.json.
Writes verification.json; exits nonzero on any failure.
"""
from __future__ import annotations
import copy, hashlib, itertools, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

# forced_phases.py 0111 16: per column -1..-16, phase 0..3: '0'/'1' forced, '.' free
FORCED_0111 = [".001", ".10.", ".1..", "0.00", ".1..", "..0.", ".1..", "....",
               "....", "..0.", "....", "....", "....", "....", "....", "...."]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def f30(a, b, d):
    return a ^ (b | d)


def left_only_forward(word, phase, W, cap=200):
    p = len(word)
    c = [int(word[(t + phase) % p]) for t in range(cap + 2)]
    best = -1
    for y in range(1 << W):
        cells = [(y >> i) & 1 for i in range(W)]          # cells[i] = s(t, -(i+1))
        T = cap
        for t in range(cap + 1):
            l = cells[0] if cells else 0
            if c[t] == 1 and l != 1 ^ c[t + 1]:
                T = t
                break
            n = len(cells) + 1
            ext = cells + [0, 0]
            right = lambda i: c[t] if i == 0 else ext[i - 1]
            cells = [f30(ext[i + 1], ext[i], right(i)) for i in range(n)]
        best = max(best, T)
    return best


def check_left_only(ext, full):
    bad, n = [], 0
    for r in ext + full:
        if r["W"] > 10 or r.get("capped"):
            continue
        T = left_only_forward(r["word"], r["phase"], r["W"])
        n += 1
        if T != r["T"]:
            bad.append((r["word"], r["phase"], r["W"], r["T"], T))
    return not bad and n > 0, f"{n} (word, phase, W) maxima re-derived by forward simulation, failures {bad[:3]}"


def check_forced(table):
    c = [0, 1, 1, 1]
    T = 16 + 12
    zt = [t for t in range(T) if c[t % 4] == 0]
    seen = None
    for bits in itertools.product((0, 1), repeat=len(zt)):
        u = dict(zip(zt, bits))
        col0 = [c[t % 4] for t in range(T)]
        col1 = [u[t] if c[t % 4] == 0 else 1 ^ c[(t + 1) % 4] for t in range(T)]
        cols = [col0, col1]
        for k in range(2, 17):
            a, b = cols[k - 1], cols[k - 2]
            cols.append([a[t + 1] ^ (a[t] | b[t]) for t in range(len(a) - 1)])
        vals = [tuple(cols[k][ph] for ph in range(4)) for k in range(1, 17)]
        if seen is None:
            seen = [[{v[ph]} for ph in range(4)] for v in vals]
        else:
            for k, v in enumerate(vals):
                for ph in range(4):
                    seen[k][ph].add(v[ph])
    got = ["".join(str(next(iter(s))) if len(s) == 1 else "." for s in row) for row in seen]
    bad = [(k + 1, table[k], got[k]) for k in range(16) if table[k] != got[k]]
    return not bad, f"columns -1..-16 by explicit enumeration of {2 ** len(zt)} u assignments, failures {bad[:3]}"


def late_count(word, W, J):
    p = len(word)
    seen = set()
    for R in range(1 << W):
        cells = [(R >> i) & 1 for i in range(W)] + [0] * (W + J + 2)
        out = []
        for t in range(W + J):
            if t >= W:
                out.append(cells[0])
            c = int(word[t % p])
            cells = [f30(c if i == 0 else cells[i - 1], cells[i], cells[i + 1] if i + 1 < len(cells) else 0)
                     for i in range(len(cells))]
        seen.add(tuple(out))
    return len(seen)


def check_late(counts):
    bad = []
    for word, byW in counts.items():
        rec = byW["12"]["160"]
        got = late_count(word, 12, 160)
        if got != rec:
            bad.append((word, rec, got))
    return not bad, f"distinct late traces at W = 12, J = 160 re-derived for {sorted(counts)}, failures {bad}"


def main():
    ext, full = [], json.load(open(os.path.join(HERE, "left_only_sustain.json")))
    ext_files = [os.path.join(HERE, f"extend_{w}.json") for w in ("0111", "0011", "0001")]
    for f in ext_files:
        ext += json.load(open(f))
    small = json.load(open(os.path.join(HERE, "left_only_small_0011_0001.json")))
    count_files = {w: os.path.join(HERE, f"late_trace_counts_{w}.json") for w in ("0111", "0011", "0001")}
    counts = {w: json.load(open(f)) for w, f in count_files.items()}

    results, failures, controls = [], [], []

    def run(name, fn, *a):
        ok, detail = fn(*a)
        print(("ok   " if ok else "FAIL ") + name + " : " + detail, flush=True)
        results.append(dict(check=name, ok=ok, detail=detail))
        if not ok:
            failures.append(name)

    def control(name, fn, *a):
        ok, detail = fn(*a)
        print(("ok   " if not ok else "FAIL ") + "control " + name + " : mutated input "
              + ("rejected" if not ok else "ACCEPTED"), flush=True)
        controls.append(dict(control=name, rejected=not ok, detail=detail))
        if ok:
            failures.append("control " + name)

    run("left-only sustain by forward simulation", check_left_only, ext, full + small)
    run("forced cells at 0111", check_forced, FORCED_0111)
    run("late column-1 trace counts", check_late, counts)

    m = copy.deepcopy(full)
    next(r for r in m if r["W"] == 10 and not r["capped"])["T"] += 1
    control("a left-only maximum raised by one", check_left_only, [], m)
    t2 = list(FORCED_0111); t2[9] = "...."
    control("a forced cell at column -10 erased", check_forced, t2)
    c2 = copy.deepcopy(counts); c2["0111"]["12"]["160"] -= 1
    control("a late-trace count lowered", check_late, {"0111": c2["0111"]})

    inputs = [os.path.join(HERE, "left_only_sustain.json"), os.path.join(HERE, "left_only_small_0011_0001.json")] \
        + ext_files + list(count_files.values())
    rp = os.path.join(HERE, "RESULTS.md")
    report = dict(date="2026-10-01", status="pass" if not failures else "fail", ok=not failures,
                  results_sha256=sha(rp) if os.path.exists(rp) else None,
                  inputs={os.path.basename(p): sha(p) for p in inputs},
                  checks=results, controls=controls, failures=failures)
    json.dump(report, open(os.path.join(HERE, "verification.json"), "w"), indent=1)
    print("status:", report["status"])
    sys.exit(0 if not failures else 1)


if __name__ == "__main__":
    main()
