"""Independent verifier for the exclusions claimed in RESULTS.md, with corrupted-input controls.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B verify.py

Shares no code with cones.py / cascade.py.  Rule 30 is written out as x' = l XOR (m OR r) on Python lists.
For each claimed word (canonical rotation, drive from phase 0) and each zero residue r with claimed (depth T, value v):
  A. right cone, exhaustive: if T + 1 <= 23, every assignment of cells 1..T+1 (numpy, one row per integer) gives
     x_1(T) = v;
  B. right cone, two further solvers: a separately written Tseitin encoding (XOR and OR gates), Glucose 4 and
     Minisat 2.2 both report x_1(T) = 1 - v UNSAT;
  C. least depth: at T - p (if >= 0) a satisfying row for the other value exists and its direct simulation shows it;
  D. forward simulation: 3000 random and structured right rows of width up to 3T, simulated on cell lists for
     T + 8p steps, show x_1 = v at every time >= T in the residue;
  E. left column recursion: with column -1 = w and column 0 fully pinned, columns j = 1..400 are computed by left
     permutivity on periodic words; the pair (column j-1, column j) is found to recur, and every column of the cycle
     carries a one; separately, a left half-plane of 300 columns is built by solving left permutivity row by row
     from the two pinned columns and evolved forward with the cell-list rule, reproducing column 0.
  F. the pins-only cascade (cascade.json) for every partially forced word: for t < p and j <= 12 the forced pattern
     is recomputed by enumerating every assignment of the free column-0 entries in [t, t + j] (no solver).
Controls (each must be rejected): a flipped value, a depth one period too shallow, a word with one zero residue
dropped from the pin set (the recursion must then leave a free cell), and a Rule 90 cone (never single-valued).
Writes verification.json.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent

CLAIMS = {
    # word: {residue: (depth, value)} as read from cones.json; re-derived below, not trusted
}


def r30(l, m, r):
    return l ^ (m | r)


def step_right(row, drive):
    """row[0] is cell 1; the drive is cell 0; cells beyond the list are 0."""
    ext = [drive] + row + [0, 0]
    return [r30(ext[i - 1], ext[i], ext[i + 1]) for i in range(1, len(row) + 2)]


def x1_series(word, row, steps):
    p = len(word)
    out = []
    for t in range(steps + 1):
        out.append(row[0] if row else 0)
        row = step_right(row, int(word[t % p]))
    return out


class Tseitin:
    def __init__(self):
        self.n = 0
        self.cl = []

    def var(self):
        self.n += 1
        return self.n

    def xor(self, a, b):
        z = self.var()
        self.cl += [[-a, -b, -z], [a, b, -z], [a, -b, z], [-a, b, z]]
        return z

    def or_(self, a, b):
        z = self.var()
        self.cl += [[-a, z], [-b, z], [a, b, -z]]
        return z


def cone_cnf(word, T):
    """Variables for cells 1..T+1 at time 0; returns (clauses, literal of x_1(T), first-row variables)."""
    e = Tseitin()
    tru = e.var()
    e.cl.append([tru])
    p = len(word)
    row = [e.var() for _ in range(T + 1)]  # cells 1..T+1
    first = list(row)
    for t in range(T):
        d = tru if word[t % p] == "1" else -tru
        ext = [d] + row
        row = [e.xor(ext[i - 1], e.or_(ext[i], ext[i + 1])) for i in range(1, len(ext) - 1)]
    return e.cl, row[0], first


def solver_says_forced(word, T, v, name):
    cl, lit, _ = cone_cnf(word, T)
    with Solver(name=name, bootstrap_with=cl) as s:
        return not s.solve(assumptions=[lit if v == 0 else -lit])


def witness_other_value(word, T, v):
    cl, lit, first = cone_cnf(word, T)
    with Solver(name="g4", bootstrap_with=cl) as s:
        if not s.solve(assumptions=[lit if v == 0 else -lit]):
            return None
        m = set(s.get_model())
        return [1 if x in m else 0 for x in first]


def exhaustive_forced(word, T, v):
    n = T + 1
    p = len(word)
    vals = set()
    CH = 1 << min(n, 22)
    for base in range(0, 1 << n, CH):
        idx = np.arange(base, base + CH, dtype=np.uint64)
        cells = [((idx >> np.uint64(i)) & np.uint64(1)).astype(np.uint8) for i in range(n)]  # cell i+1
        for t in range(T):
            d = np.full_like(cells[0], int(word[t % p]))
            ext = [d] + cells + [np.zeros_like(d)]
            cells = [ext[i - 1] ^ (ext[i] | ext[i + 1]) for i in range(1, len(ext) - 2)]
        vals |= set(np.unique(cells[0]).tolist())
        if len(vals) == 2:
            break
    return vals == {v}


def forward_sim(word, claims, trials=3000, seed=5):
    rng = random.Random(seed)
    p = len(word)
    Tm = max(T for T, _ in claims.values())
    steps = Tm + 8 * p
    bad = 0
    for k in range(trials):
        width = rng.randint(1, 3 * Tm)
        dens = rng.choice([0.5, 0.1, 0.9, 0.3])
        row = [1 if rng.random() < dens else 0 for _ in range(width)]
        if k % 10 == 0:
            pat = [rng.randint(0, 1) for _ in range(rng.randint(1, 6))]
            row = (pat * (3 * Tm))[:3 * Tm]
        xs = x1_series(word, row, steps)
        for r, (T, v) in claims.items():
            for t in range(T, steps + 1, p):
                if t % p == r and xs[t] != v:
                    bad += 1
    return bad


def left_recursion(word, col0, jmax=400):
    """Columns as p-periodic tuples; x_t(j+1) = x_(t+1)(j) XOR (x_t(j) OR x_t(j-1))."""
    p = len(word)
    cols = [tuple(int(c) for c in word), tuple(col0)]
    pos = {}
    for j in range(jmax):
        a, b = cols[-2], cols[-1]
        if any(v is None for v in a + b):
            return {"complete": False, "free_column": len(cols) - 2}
        key = (a, b)
        if key in pos:
            start = pos[key]
            cyc = cols[start + 1:len(cols) - 1]
            return {"complete": True, "cycle_start_column": start, "cycle_length": len(cyc),
                    "every_cycle_column_has_one": all(1 in c for c in cyc),
                    "every_column_has_one_by_time": max(min(t for t in range(p) if c[t] == 1) for c in cols[1:])
                    if all(1 in c for c in cols[1:]) else None}
        pos[key] = len(cols) - 2
        cols.append(tuple(b[(t + 1) % p] ^ (b[t] | a[t]) for t in range(p)))
    return {"complete": True, "no_cycle_found": True}


def pinned_col0(word, residues):
    p = len(word)
    col = []
    for t in range(p):
        c, cn = int(word[t]), int(word[(t + 1) % p])
        if c == 1:
            col.append(1 ^ cn)
        elif t in residues:
            col.append(cn ^ residues[t][1])
        else:
            col.append(None)
    return col


def half_plane_check(word, col0, J=300):
    """Solve the left row at time 0 from columns -1 and 0 over times 0..J, then evolve it with the cell-list rule
    (centre imposed as the right boundary) and compare column 0 and the first-one times."""
    p = len(word)
    M = J + 1
    colm1 = [int(word[t % p]) for t in range(M + 1)]
    colz = [col0[t % p] for t in range(M + 1)]
    # cols[j][t] for j = -1, 0, 1, ...: x_t(j+1) = x_(t+1)(j) XOR (x_t(j) OR x_t(j-1))
    prev, cur = colm1, colz
    row0 = [cur[0]]
    first_one_ok = True
    for j in range(1, J):
        nxt = [cur[t + 1] ^ (cur[t] | prev[t]) for t in range(len(cur) - 1)]
        if 1 not in nxt[:p]:
            first_one_ok = False
        row0.append(nxt[0])
        prev, cur = cur, nxt
    # forward evolution of the left row (cells -1..-J) with the centre as the right neighbour of cell -1
    row = list(row0)
    mism = 0
    for t in range(J // 3):
        if row[0] != colz[t]:
            mism += 1
        c = colm1[t]
        ext = row + [0]
        row = [ext[k + 1] ^ (ext[k] | (row[k - 1] if k > 0 else c)) for k in range(len(row))]
    return {"columns_1_to_J_each_one_before_p": first_one_ok, "column0_mismatches_forward": mism}


def cascade_bruteforce(word, col0s, jmax=12):
    """Forced pattern {j: string over t < p} by enumeration of the free entries of column 0 in [t, t + jmax]."""
    p = len(word)
    pat = {j: ["."] * p for j in range(1, jmax + 1)}
    for t in range(p):
        times = list(range(t, t + jmax + 1))
        free = [s for s in times if col0s[s % p] == "*"]
        seen = {j: set() for j in range(1, jmax + 1)}
        for mask in range(1 << len(free)):
            c0 = {}
            for k, s in enumerate(times):
                ch = col0s[s % p]
                c0[s] = ((mask >> free.index(s)) & 1) if ch == "*" else int(ch)
            prev = {s: int(word[s % p]) for s in times}
            cur = c0
            for j in range(1, jmax + 1):
                nxt = {s: cur[s + 1] ^ (cur[s] | prev[s]) for s in times[:len(times) - j]}
                seen[j].add(nxt[t])
                prev, cur = cur, nxt
        for j in range(1, jmax + 1):
            if len(seen[j]) == 1:
                pat[j][t] = str(seen[j].pop())
    return {str(j): "".join(v) for j, v in pat.items()}


def main():
    cones = json.loads((HERE / "cones.json").read_text())
    claimed = cones["summary"]["fully_forced"]
    out = {"date": "2026-10-07", "words": {}, "controls": {}}
    all_ok = True
    for w in claimed:
        res = {int(k): (v["depth"], v["value"]) for k, v in cones["words"][w]["residues"][str(len(w))].items()}
        p = len(w)
        rec = {"residues": {}}
        for r, (T, v) in sorted(res.items()):
            e = {"depth": T, "value": v}
            e["exhaustive"] = exhaustive_forced(w, T, v) if T + 1 <= 23 else "skipped (2^%d rows)" % (T + 1)
            e["glucose4"] = solver_says_forced(w, T, v, "g4")
            e["minisat22"] = solver_says_forced(w, T, v, "m22")
            if T - p >= 0:
                row = witness_other_value(w, T - p, v)
                e["least_depth_witness"] = (row is not None and x1_series(w, row, T - p)[T - p] == 1 - v)
            else:
                e["least_depth_witness"] = "depth < p"
            ok = e["glucose4"] and e["minisat22"] and e["exhaustive"] is not False and e["least_depth_witness"] is not False
            e["ok"] = ok
            all_ok &= ok
            rec["residues"][str(r)] = e
        rec["forward_sim_mismatches"] = forward_sim(w, res)
        all_ok &= rec["forward_sim_mismatches"] == 0
        col0 = pinned_col0(w, res)
        rec["column0"] = "".join(str(x) for x in col0)
        rec["left_recursion"] = left_recursion(w, col0)
        rec["half_plane"] = half_plane_check(w, col0)
        all_ok &= rec["left_recursion"].get("every_cycle_column_has_one", False)
        all_ok &= rec["half_plane"]["columns_1_to_J_each_one_before_p"] and rec["half_plane"]["column0_mismatches_forward"] == 0
        out["words"][w] = rec
        print(w, json.dumps(rec)[:400], flush=True)
    casc = json.loads((HERE / "cascade.json").read_text())
    mism = []
    checked = 0
    for w, r in casc["words"].items():
        col0s = r["column0"]
        if max(sum(col0s[s % len(w)] == "*" for s in range(t, t + 13)) for t in range(len(w))) > 12:
            continue
        bf = cascade_bruteforce(w, col0s)
        got = r["exact"]["forced_by_column_1_to_16"]
        for j in range(1, 13):
            if bf[str(j)] != got.get(str(j), "." * len(w)):
                mism.append([w, j, bf[str(j)], got.get(str(j))])
        checked += 1
    out["cascade_bruteforce"] = {"words_checked": checked, "mismatches": mism[:20], "mismatch_count": len(mism)}
    all_ok &= not mism
    print("cascade brute force: words", checked, "mismatches", len(mism), flush=True)
    # controls
    w = claimed[0]
    res = {int(k): (v["depth"], v["value"]) for k, v in cones["words"][w]["residues"][str(len(w))].items()}
    r, (T, v) = max(res.items(), key=lambda kv: kv[1][0])
    ctl = {}
    ctl["flipped_value_rejected"] = not solver_says_forced(w, T, 1 - v, "g4")
    ctl["too_shallow_rejected"] = not solver_says_forced(w, T - len(w), v, "g4") if T >= len(w) else None
    dropped = dict(res)
    dropped.pop(r)
    ctl["dropped_residue_leaves_free_cell"] = not left_recursion(w, pinned_col0(w, dropped))["complete"]
    ctl["forward_sim_flags_flipped_claim"] = forward_sim(w, {r: (T, 1 - v)}, trials=50) > 0
    wc = next(x for x in casc["words"] if "1" in "".join(casc["words"][x]["exact"]["forced_by_column_1_to_16"].values()))
    col0s = casc["words"][wc]["column0"]
    k = col0s.index("*")
    pinned_flip = col0s[:k] + "0" + col0s[k + 1:]
    ctl["bruteforce_detects_altered_pins"] = cascade_bruteforce(wc, pinned_flip) != {
        str(j): casc["words"][wc]["exact"]["forced_by_column_1_to_16"].get(str(j), "." * len(wc)) for j in range(1, 13)}

    # Rule 90 control: x_1(T) = cell T+1 XOR (other cells), never single-valued
    def r90_forced(word, T):
        e = Tseitin()
        tru = e.var()
        e.cl.append([tru])
        row = [e.var() for _ in range(T + 1)]
        for t in range(T):
            d = tru if word[t % len(word)] == "1" else -tru
            ext = [d] + row
            row = [e.xor(ext[i - 1], ext[i + 1]) for i in range(1, len(ext) - 1)]
        with Solver(name="g4", bootstrap_with=e.cl) as s:
            return not (s.solve(assumptions=[row[0]]) and s.solve(assumptions=[-row[0]]))

    ctl["rule90_never_forced"] = not any(r90_forced(w, T) for T in range(0, 40))
    out["controls"] = ctl
    ctl_ok = all(x in (True, None) for x in ctl.values())
    out["all_claims_verified"] = bool(all_ok)
    out["all_controls_rejected"] = bool(ctl_ok)
    print(json.dumps(ctl), "claims ok:", all_ok, "controls ok:", ctl_ok)
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
