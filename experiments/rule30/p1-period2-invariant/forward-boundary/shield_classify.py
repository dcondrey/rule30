"""Seed-independent classification of robust shields of the driven right half-line.

A robust shield is an L-periodic block of columns 1..j* (rows c^(phi), phi = 0..L-1, with the
pin phi mod 2 as column 0) that Rule 30 maps c^(phi) -> c^(phi+1) on columns 1..j*-1, together
with a nonempty set S of (phase, columns 1..J) states, J >= j*, agreeing with the block on
columns 1..j* and closed under the driven step for BOTH values of column J+1.  S is computed as
the greatest fixed point inside the block's cylinder: start from every state agreeing with the
block and delete states with a successor outside the set until stable.  Candidate blocks are
enumerated as periodic orbits of columns 1..j*-1 driven by a periodic column j*.

usage: shield_classify.py [jmax=16] [buffer=10]
"""
import json
import sys
import time
from collections import Counter

import numpy as np

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."


def step_block(states, jw, phase, col_j):
    """states: int array of columns 1..jw-1 (bit i-1 = column i); column jw = col_j (0/1 array or
    scalar); returns the next columns 1..jw-1."""
    mask = (1 << (jw - 1)) - 1
    left = ((states << 1) | (phase & 1)) & mask
    right = (states >> 1) | (np.asarray(col_j, dtype=np.int64) << (jw - 2))
    return (left ^ (states | right)) & mask


def periodic_blocks(jw, L):
    """All L-periodic blocks of columns 1..jw: for every L-periodic column-jw sequence, the
    initial columns 1..jw-1 that return to themselves after L driven steps."""
    n = 1 << (jw - 1)
    init = np.arange(n, dtype=np.int64)
    blocks = set()
    for seq in range(1 << L):
        bits = [(seq >> i) & 1 for i in range(L)]
        st = init.copy()
        rows = [st]
        for phi in range(L):
            st = step_block(st, jw, phi, bits[phi])
            rows.append(st)
        ok = np.flatnonzero(rows[L] == init)
        for s in ok:
            block = tuple((int(rows[phi][s]) | (bits[phi] << (jw - 1))) for phi in range(L))
            # canonical under phase rotation by 2 (the pin has period 2): rotate by even shifts
            rots = [block[k:] + block[:k] for k in range(0, L, 2)] if L >= 2 else [block]
            blocks.add(min(rots))
    return blocks


def trap(block, jw, L, buf):
    """Greatest closed set inside the block's cylinder with buffer columns jw+1..jw+buf.
    Returns the number of surviving states (0 = not a robust shield with this buffer)."""
    J = jw + buf
    maskJ = (1 << J) - 1
    B = 1 << buf
    # state = (phi, b) with b the buffer bits; full cols = block[phi] | (b << jw)
    alive = np.ones((L, B), bool)
    bidx = np.arange(B, dtype=np.int64)
    while True:
        changed = False
        for phi in range(L):
            cols = block[phi] | (bidx << jw)
            left = ((cols << 1) | (phi & 1)) & maskJ
            nxt = (phi + 1) % L
            keep = alive[phi].copy()
            for inp in (0, 1):
                new = (left ^ (cols | ((cols >> 1) | (inp << (J - 1))))) & maskJ
                good = ((new & ((1 << jw) - 1)) == block[nxt]) & alive[nxt][new >> jw]
                keep &= good
            if (keep != alive[phi]).any():
                alive[phi] = keep
                changed = True
        if not changed:
            break
    return int(alive.sum())


def main():
    jmax = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    buf = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    Ls = tuple(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else (2, 4, 8)
    tag = sys.argv[4] if len(sys.argv) > 4 else ""
    t0 = time.time()
    found = []
    # the pin has period 2, so a block's period is even; a trace of period p needs L = 2p
    for L in Ls:
        for jw in range(2, jmax + 1):
            blocks = periodic_blocks(jw, L)
            robust = []
            for block in blocks:
                n = trap(block, jw, L, buf)
                if n:
                    robust.append((block, n))
            trace = Counter()
            for block, n in robust:
                # column 1 at even phases = the trace pattern
                trace[tuple((block[phi] & 1) for phi in range(0, L, 2))] += 1
            print(f"L={L:2d} j*={jw:2d}: periodic blocks {len(blocks):6d}, robust shields (buffer {buf}) {len(robust):4d}"
                  f"{'; trace patterns ' + str(dict(trace)) if robust else ''}  [{time.time() - t0:.0f}s]")
            for block, n in robust:
                found.append(dict(L=L, jstar=jw, block=[format(b, f'0{jw}b')[::-1] for b in block], trap_states=n))
    minimal = []
    for f in found:
        # minimal if no robust shield with the same L and smaller j* has the same columns 1..j'
        ext = any(g["L"] == f["L"] and g["jstar"] < f["jstar"] and all(f["block"][phi][:g["jstar"]] == g["block"][phi] for phi in range(f["L"]))
                  for g in found)
        if not ext:
            minimal.append(f)
    print(f"\nrobust shields found: {len(found)}; minimal (not an extension of a narrower shield with the same period): {len(minimal)}")
    for f in minimal[:40]:
        print(f"  L={f['L']} j*={f['jstar']} trap {f['trap_states']} states; rows (column 1 first): " + " ".join(f["block"]))
    json.dump(dict(jmax=jmax, buffer=buf, L=Ls, shields=found, minimal=minimal), open(HERE + f"/shield_classify{tag}.json", "w"), indent=1)
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
