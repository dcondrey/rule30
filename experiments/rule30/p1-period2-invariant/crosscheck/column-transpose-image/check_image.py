"""Independent check of the image of the pair CA G'(u,v) = (v, G(u,v)).

Written from the definition as the paper states it, eq:recon / "The rotated form":
G(u,v)[t] = v[t+1] XOR (v[t] OR u[t]), a second-order CA on time sequences whose
"time" is the spatial column index.  The claim under test is Theorem 3 of
docs/rule30/RESULTS-second-order-reversible-lift.md section 6, which this checker
was written without reading experiments/rule30/column-transpose/column_transpose_surjectivity.py:

  (a) image(G') at visible height h is exactly {(v,w) : v[t]=1 => w[t] != v[t+1], t < h-1};
  (b) |image at height h| = 4 * 3^(h-1), against 4^h for the full pair shift.

Brute force over all (u,v) at each height, no transfer-matrix shortcut, so (b) is
counted rather than derived.  Also checks that G itself reproduces Rule 30 columns,
so a sign or orientation error in the recurrence cannot pass silently.

Run from P1:
  uv run --no-project --with numpy python crosscheck/column-transpose-image/check_image.py
"""

import json
import os
import sys
from itertools import product

import numpy as np


def G(u, v, h):
    """G(u,v)[t] = v[t+1] XOR (v[t] OR u[t]) for t < h; needs u, v of length h+1."""
    return tuple((v[t + 1] ^ (v[t] | u[t])) for t in range(h))


def predicate_holds(v, w, h):
    """v[t] = 1 => w[t] != v[t+1], for every t where v[t+1] is visible, i.e. t < h-1."""
    return all(not (v[t] == 1 and w[t] == v[t + 1]) for t in range(h - 1))


def brute_image(h):
    """Every (v, w) visible at height h, over all sources of height h+1.

    Both members of the pair are truncated to their first h entries, which is what
    "visible at height h" means: w[h-1] is determined by v[h] and u[h-1], both outside
    the window, so it carries no constraint.
    """
    seen = set()
    for u in product((0, 1), repeat=h + 1):
        for v in product((0, 1), repeat=h + 1):
            seen.add((v[:h], G(u, v, h)))
    return seen


def rule30_row(prev):
    left = np.roll(prev, 1)
    right = np.roll(prev, -1)
    return left ^ (prev | right)


def orientation_control(width=161, steps=40, seeds=8):
    """G must reconstruct the next column of a real Rule 30 spacetime diagram.

    Rule 30 is s(t+1,x) = s(t,x-1) XOR (s(t,x) OR s(t,x+1)), left-permutive, so
    s(t,x-1) = s(t+1,x) XOR (s(t,x) OR s(t,x+1)).  With m = -x increasing leftward
    that is col_(m+1) = G(col_(m-1), col_m).  Checked on the lone seed and random seeds,
    away from the array edges so the roll wrap cannot contribute.
    """
    rng = np.random.default_rng(20260917)
    mismatches = 0
    cells = 0
    for s in range(seeds):
        row = np.zeros(width, dtype=np.uint8)
        if s == 0:
            row[width // 2] = 1
        else:
            row[width // 2 - 6:width // 2 + 7] = rng.integers(0, 2, 13, dtype=np.uint8)
        st = [row]
        for _ in range(steps):
            st.append(rule30_row(st[-1]))
        st = np.array(st)
        margin = steps + 2
        for x in range(margin, width - margin):
            u = st[:, x + 1]
            v = st[:, x]
            w = st[:, x - 1]
            for t in range(steps):
                cells += 1
                if w[t] != (v[t + 1] ^ (v[t] | u[t])):
                    mismatches += 1
    return cells, mismatches


def main():
    cells, mism = orientation_control()
    print(f"orientation control: {cells} cells of real Rule 30 spacetime, {mism} mismatches")
    if mism:
        print("ORIENTATION CONTROL FAILED; the recurrence below would be checking the wrong object")
        return 1

    print("h  |image|  4*3^(h-1)  4^h  predicate-set  image==predicate  surjective")
    ok = True
    rows = []
    for h in range(1, 10):
        img = brute_image(h)
        pred = {
            (v, w)
            for v in product((0, 1), repeat=h)
            for w in product((0, 1), repeat=h)
            if predicate_holds(v, w, h)
        }
        closed = 4 * 3 ** (h - 1)
        full = 4 ** h
        agree = img == pred
        ok &= agree and len(img) == closed
        rows.append(dict(h=h, image=len(img), closed_form=closed, full=full,
                         predicate=len(pred), agree=agree, surjective=len(img) == full))
        print(f"{h:<3}{len(img):<9}{closed:<12}{full:<6}{len(pred):<15}{str(agree):<18}{len(img) == full}")
    print("all heights agree with both the predicate and the closed form:", ok)
    json.dump(dict(orientation_cells=cells, orientation_mismatches=mism, rows=rows, agree=ok),
              open(os.path.dirname(os.path.abspath(__file__)) + "/check_image.json", "w"), indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
