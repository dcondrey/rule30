"""Exhaustive checks of the two run lemmas (RESULTS.md section 2).

Lemma R1 (Rule 30): c_0 = ... = c_(L-1) = 1  iff  x_(-j)(0) = [j even], 0 <= j < L.
Lemma R0 (Rule 30): if c_0 = ... = c_(L-1) = 0 then x_1 is nondecreasing on
times 0..L-1, x_(-1)(t) = x_1(t) for t <= L-2, and the left segment
(x_(-1)(0), ..., x_(-(L-1))(0)) is determined by the first one time a of x_1
on [0, L-2] (a = L-1 if none): zero for j <= a, and for j > a equal to one iff
j is odd or j = a + 1. It takes at most L values.

Every row on the window that determines the statement is enumerated (cells
outside the window cannot influence it by the light cone). The same checks run
on Rules 90 and 150, where the lemmas must fail; the failing counts are the
control witnesses.

Usage: uv run python run_lemmas.py
"""

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def evolve(rows: np.ndarray, width: int, rule: int) -> np.ndarray:
    mask = np.uint64((1 << width) - 1)
    left = (rows << np.uint64(1)) & mask
    right = rows >> np.uint64(1)
    if rule == 30:
        return left ^ (rows | right)
    if rule == 90:
        return left ^ right
    return left ^ rows ^ right


def cell(rows: np.ndarray, idx: int) -> np.ndarray:
    return ((rows >> np.uint64(idx)) & np.uint64(1)).astype(np.uint8)


def check(rule: int, L: int) -> dict:
    # window [-R, R] with R = L + 1, bit index i + R holds cell i
    R = L + 1
    width = 2 * R + 1
    rows = np.arange(1 << width, dtype=np.uint64)
    traj = [rows]
    for _ in range(L):
        traj.append(evolve(traj[-1], width, rule))
    # cells near the centre are exact for t <= R - |i| (light cone); we use t <= L, |i| <= 1
    c = np.stack([cell(x, R) for x in traj[:L]])
    r = np.stack([cell(x, R + 1) for x in traj[:L]])
    lft = np.stack([cell(x, R - 1) for x in traj[:L]])
    seg = np.zeros(len(rows), dtype=np.uint64)
    for j in range(1, L):
        seg |= cell(rows, R - j).astype(np.uint64) << np.uint64(j - 1)
    alt = np.ones(len(rows), dtype=bool)
    for j in range(L):
        alt &= cell(rows, R - j) == (1 if j % 2 == 0 else 0)
    ones = c.all(axis=0)
    zeros = (c == 0).all(axis=0)
    out = {"rule": rule, "L": L, "rows": int(len(rows))}
    out["R1_violations"] = int((ones != alt).sum())
    z = np.nonzero(zeros)[0]
    if L >= 2:
        rz = r[: L - 1, z].astype(np.int8)
        out["R0_column1_decreases"] = int((np.diff(rz, axis=0) < 0).any(axis=0).sum())
        out["R0_left_neq_right_t<=L-2"] = int((lft[: L - 1, z] != r[: L - 1, z]).any(axis=0).sum())
        out["R0_distinct_left_segments"] = int(len(np.unique(seg[z])))
        out["R0_bound_L"] = L
        # explicit form: column 1 on [0, L-2] is 0^a 1^m; segment x_(-j)(0) is 0 for j <= a and,
        # for j > a, 1 iff j is odd or j == a + 1
        m = r[: L - 1, z].sum(axis=0).astype(np.int64)
        a = (L - 1) - m
        bad = np.zeros(len(z), dtype=bool)
        for j in range(1, L):
            i = j - a
            want = np.where(i <= 0, 0, np.where((j % 2 == 1) | (i == 1), 1, 0))
            bad |= cell(rows[z], R - j) != want
        out["R0_explicit_form_violations"] = int(bad.sum())
    return out


def main() -> None:
    res = [check(rule, L) for rule in (30, 90, 150) for L in range(1, 11)]
    for x in res:
        print(x)
    ok30 = all(
        x["R1_violations"] == 0
        and x.get("R0_column1_decreases", 0) == 0
        and x.get("R0_left_neq_right_t<=L-2", 0) == 0
        and x.get("R0_distinct_left_segments", 0) <= x["L"]
        and x.get("R0_explicit_form_violations", 0) == 0
        for x in res
        if x["rule"] == 30
    )
    summary = {"rule30_all_hold_L1to10": ok30, "cases": res}
    (HERE / "run-lemmas.json").write_text(json.dumps(summary, indent=1) + "\n")
    print("rule30 all hold:", ok30)


if __name__ == "__main__":
    main()
