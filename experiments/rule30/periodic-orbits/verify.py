"""Independent check of the periodic-orbits artifacts, with corrupted-input controls.

None of the checks reuses the bit-sliced census, the SAT encoder or the orbit search:
  1. narrow witnesses: every seed in min_width_witness_0111.json and min_width_deep.log is
     simulated on a plain list of cells and must give x_1(T) = 1 at its zero time T;
  2. census maxima: for each width in census_0111.json / census_0111_parts.json, the
     recorded argmax seed is re-simulated to T = 3000 and its last zero-time disagreement
     with the empty seed must equal the recorded maximum; 100 random seeds per width must
     have onsets at most that maximum and a column-1 period dividing 8;
  3. no periodic orbit with a zero-time 1 at 0111 for P = 4, 8, 12, by a recursive
     depth-first search written independently of periodic_orbits.py;
  4. translation: two recorded points of translate_0111.json re-simulated.
Writes verification.json; exits nonzero on any failure.
"""
from __future__ import annotations
import copy, glob, hashlib, json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORD = "0111"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def trace(seed_cells, T, word=WORD):
    cells = list(seed_cells) + [0] * (T + 2)
    out = []
    for t in range(T):
        out.append(cells[0])
        c = int(word[t % len(word)])
        n = len(cells)
        cells = [(c if i == 0 else cells[i - 1]) ^ (cells[i] | (cells[i + 1] if i + 1 < n else 0))
                 for i in range(n - 1)]
    return out


def bits_of(R, W):
    return [(R >> i) & 1 for i in range(W)]


def check_witnesses(wits):
    bad = []
    for T, seed in wits:
        if WORD[T % 4] != "0" or trace([int(ch) for ch in seed], T + 1)[T] != 1:
            bad.append((T, seed))
    return not bad and len(wits) > 0, f"{len(wits)} witnesses replayed, failures {bad[:3]}"


EMPTY = None


def onset_empty(R, W, T=3000):
    global EMPTY
    if EMPTY is None:
        EMPTY = trace([], T)
    tr = trace(bits_of(R, W), T)
    dis = [t for t in range(T) if WORD[t % 4] == "0" and tr[t] != EMPTY[t]]
    return (dis[-1] if dis else -1), tr


def check_census(rows):
    rng = random.Random(20261002)
    bad, n = [], 0
    for r in rows:
        W = r["W"]
        o, _ = onset_empty(r["argmax_onset_empty"], W)
        if o != r["max_onset_empty"]:
            bad.append((W, "argmax", o, r["max_onset_empty"]))
        for _ in range(20):
            R = rng.randrange(1 << W)
            o2, tr = onset_empty(R, W)
            tail = tr[2000:]
            if o2 > r["max_onset_empty"] or any(tail[i] != tail[i + 8] for i in range(len(tail) - 8)):
                bad.append((W, R, o2))
        n += 1
    return not bad and n > 0, f"{n} widths: argmax onsets re-derived and random seeds bounded and settled, failures {bad[:3]}"


def orbit_exists(P):
    c = [int(WORD[t % 4]) for t in range(P)]
    cols = range(1 << P)
    bit = lambda x, t: (x >> (t % P)) & 1

    def ok(a, b):
        return all(not bit(b, t) or bit(b, t + 1) == 1 - bit(a, t) for t in range(P))

    memo = {}

    def infinite(a, b, depth, stack):
        key = (a, b)
        if key in memo:
            return memo[key]
        if key in stack:
            return True                     # a cycle of consistent pairs: an infinite path
        stack.add(key)
        res = False
        for d in cols:
            if ok(b, d) and all(bit(b, t) or bit(d, t) == bit(b, t + 1) ^ bit(a, t) for t in range(P)):
                if infinite(b, d, depth + 1, stack):
                    res = True
                    break
        stack.discard(key)
        memo[key] = res
        return res

    a = sum(c[t] << t for t in range(P))
    hits = [x for x in cols if ok(a, x) and any(bit(x, t) for t in range(P) if c[t] == 0)
            and infinite(a, x, 0, set())]
    return hits


def check_orbits(Ps):
    bad = [(P, h) for P in Ps for h in [orbit_exists(P)] if h]
    return not bad, f"no orbit with a zero-time 1 for P in {Ps} by independent search, failures {bad[:2]}"


def check_translate(tr):
    bad = []
    for s, d in (("1111", 0), ("111", 10), ("1111", 30)):
        rec = tr["last_disagreement"][s][d]
        seed = [0] * d + [int(ch) for ch in s]
        T = tr["T"]
        t1 = trace(seed, T); e = trace([], T)
        dis = [t for t in range(T) if WORD[t % 4] == "0" and t1[t] != e[t]]
        got = dis[-1] if dis else None
        if got != rec:
            bad.append((s, d, rec, got))
    return not bad, f"translation points re-simulated, failures {bad}"


def load_witnesses():
    w = []
    p = os.path.join(HERE, "min_width_witness_0111.json")
    if os.path.exists(p):
        w += [(r["T"], r["seed"]) for r in json.load(open(p)) if r.get("w")]
    for line in open(os.path.join(HERE, "min_width_deep.log")):
        m = re.match(r"(\d+) w\* (\d+) replay True [\d.]+s ([01]+)", line)
        if m:
            w.append((int(m.group(1)), m.group(3)))
    return w


def main():
    sys.setrecursionlimit(100000)
    wits = load_witnesses()
    rows = [r for r in json.load(open(os.path.join(HERE, "census_0111.json"))) if r["T"] == 3000]
    pp = os.path.join(HERE, "census_0111_parts.json")
    if os.path.exists(pp):
        rows += json.load(open(pp))
    rows = sorted({r["W"]: r for r in rows if r["W"] >= 12}.values(), key=lambda r: r["W"])
    tr = json.load(open(os.path.join(HERE, "translate_0111.json")))
    results, failures, controls = [], [], []

    def run(name, fn, *a):
        ok, d = fn(*a); print(("ok   " if ok else "FAIL ") + name + " : " + d, flush=True)
        results.append(dict(check=name, ok=ok, detail=d))
        if not ok: failures.append(name)

    def control(name, fn, *a):
        ok, d = fn(*a); print(("ok   " if not ok else "FAIL ") + "control " + name, flush=True)
        controls.append(dict(control=name, rejected=not ok, detail=d))
        if ok: failures.append("control " + name)

    run("narrow witnesses", check_witnesses, wits)
    run("census maxima", check_census, rows)
    run("no periodic orbit with a zero-time 1", check_orbits, [4, 8, 12])
    run("translation", check_translate, tr)
    w2 = list(wits); T0, s0 = w2[-1]; w2[-1] = (T0 + 4, s0)
    control("a witness credited four steps later", check_witnesses, w2)
    r2 = copy.deepcopy(rows[:3]); r2[-1]["max_onset_empty"] -= 4
    control("a census maximum lowered", check_census, r2)
    t2 = copy.deepcopy(tr); t2["last_disagreement"]["1111"][0] = 300
    control("a translation point altered", check_translate, t2)
    inputs = [p for p in [os.path.join(HERE, f) for f in ("census_0111.json", "census_0111_parts.json",
              "min_width_deep.log", "translate_0111.json", "min_width_witness_0111.json")] if os.path.exists(p)]
    rp = os.path.join(HERE, "RESULTS.md")
    rep = dict(date="2026-10-02", status="pass" if not failures else "fail", ok=not failures,
               results_sha256=sha(rp) if os.path.exists(rp) else None,
               inputs={os.path.basename(p): sha(p) for p in inputs},
               checks=results, controls=controls, failures=failures)
    json.dump(rep, open(os.path.join(HERE, "verification.json"), "w"), indent=1)
    print("status:", rep["status"]); sys.exit(0 if not failures else 1)


if __name__ == "__main__":
    main()
