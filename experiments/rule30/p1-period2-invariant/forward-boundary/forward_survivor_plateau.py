"""Forward boundary census by survivor-only branching, extended to width 40, with the plateau
words and the hard-core variant.  See PREREGISTRATION-FORWARD-SURVIVOR-W40.md.

Level L (even): partial seeds on positions -L..-1 (array column 0 is position -L, column L-1 is
position -1) satisfying (L1) s(2k,-2) != s(2k,-1) at steps k = 0 .. L/2 - 1.  Level L has 2^(L/2)
seeds (H1, asserted).  Width-w words are the level-L seeds with leftmost 1 at -w, L = w rounded up
to even, run on as finite seeds; M(w) = k + extra.max() with k = L/2 - 1 counts even steps
survived from time 0; free(w) = M(w) - k.

Hard-core variant (H3): at every even step 2k >= 2 additionally kill l_(2k-2) = l_(2k) = 0
(l_t = s(t,-1)), i.e. rho_k = 1 - l_(2k) has no factor 11.  Imposed in the level construction
(no halving assertion) and in the free phase.

Gate: rows w <= 30 must reproduce forward_survivor_census_w2-30.log exactly; otherwise exit 2
before any w > 30 row is printed.
"""
import json
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_LOG = os.path.join(HERE, "forward_survivor_census_w2-30.log")
OUT_LOG = os.path.join(HERE, "forward_survivor_plateau_w2-40.log")
OUT_JSON = os.path.join(HERE, "plateau_words_w30-40.json")
W_MAX = 40
EXTRA_CAP = 80
CHUNK = 1 << 18
PLATEAU_LEVELS = 3
JSON_FROM_W = 12


def simulate(rows, t_from, t_to):
    """rows: (N, L) cells at positions -L..-1 at time t_from, zeros beyond; advance to t_to.
    Output has L + (t_to - t_from) columns, rightmost still position -1."""
    row = rows
    for t in range(t_from, t_to):
        N, L = row.shape
        ext = np.zeros((N, L + 2), dtype=np.uint8)
        ext[:, 1:L + 1] = row
        ext[:, L + 1] = t % 2
        prev_left = np.zeros((N, L + 1), dtype=np.uint8)
        prev_left[:, 1:] = ext[:, 0:L]
        row = prev_left ^ (ext[:, 0:L + 1] | ext[:, 1:L + 2])
    return row


def simulate_chunked(rows, t_from, t_to):
    if len(rows) <= CHUNK:
        return simulate(rows, t_from, t_to)
    return np.concatenate([simulate(rows[i:i + CHUNK], t_from, t_to) for i in range(0, len(rows), CHUNK)], axis=0)


def condition(row):
    return row[:, -2] != row[:, -1]


def hc_kill(l_prev, row):
    return (l_prev == 0) & (row[:, -1] == 0)


def extend(prev):
    two_bits = np.repeat(np.array([[a, b] for a in (0, 1) for b in (0, 1)], dtype=np.uint8), len(prev), axis=0)
    return np.concatenate([two_bits, np.tile(prev, (4, 1))], axis=1)


def filter_level(ext, k, hardcore):
    """Keep seeds of ext (time 0) satisfying (L1) at step k, and if hardcore also l_(2k-2) != 0 or l_(2k) != 0."""
    keep = np.zeros(len(ext), dtype=bool)
    for i in range(0, len(ext), CHUNK):
        part = ext[i:i + CHUNK]
        if hardcore:
            r_prev = simulate(part, 0, 2 * k - 2)
            l_prev = r_prev[:, -1].copy()
            rows = simulate(r_prev, 2 * k - 2, 2 * k)
            keep[i:i + CHUNK] = condition(rows) & ~hc_kill(l_prev, rows)
        else:
            rows = simulate(part, 0, 2 * k)
            keep[i:i + CHUNK] = condition(rows)
    return ext[keep]


def free_phase(sel, k, L, w, hardcore):
    """Run the width-w words (level-L seeds) from time 2k on; return (M, free, profile, argmax word, extra, capped)."""
    rows = simulate_chunked(sel, 0, 2 * k)
    alive = np.ones(len(sel), dtype=bool)
    extra = np.zeros(len(sel), dtype=np.int32)
    profile = [len(sel)]
    t = 2 * k
    for _ in range(EXTRA_CAP):
        l_prev = rows[:, -1].copy()
        rows = simulate_chunked(rows, t, t + 2)
        t += 2
        ok = condition(rows) & alive
        if hardcore:
            ok &= ~hc_kill(l_prev, rows)
        extra[ok] += 1
        alive = ok
        profile.append(int(alive.sum()))
        if not alive.any():
            break
    M = k + int(extra.max())
    arg = sel[np.argmax(extra)]
    word = "".join(str(int(x)) for x in arg[L - w:])
    return M, M - k, profile, word, extra, alive.any()


def words_of(sel, L, w, mask):
    return ["".join(str(int(x)) for x in row[L - w:]) for row in sel[mask]]


def parse_base_log(path):
    rows = {}
    with open(path) as f:
        for line in f:
            if not line.startswith("w="):
                continue
            parts = [p.strip() for p in line.rstrip("\n").split(" | ")]
            w = int(parts[0][2:])
            rows[w] = parts
    return rows


class Log:
    def __init__(self, path):
        self.f = open(path, "w")

    def __call__(self, s=""):
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def main():
    log = Log(OUT_LOG)
    base = parse_base_log(BASE_LOG)
    plateau = {"W_MAX": W_MAX, "EXTRA_CAP": EXTRA_CAP, "plateau_levels": PLATEAU_LEVELS,
               "note": "levels[j] lists every word alive after `extra` free even steps, i.e. surviving (L1) "
                       "through even step k + extra counted from time 0; words listed under a smaller extra "
                       "include those under a larger one.  Widths 12..29 are recorded for the suffix-extension "
                       "check; the pre-registered range is 30..40.",
               "widths": {}}

    log("=== Table 1: (L1) only, survivor-only branching, W_MAX = %d (gate against %s for w <= 30) ==="
        % (W_MAX, os.path.basename(BASE_LOG)))
    log("w | width-w words surviving the controllable phase | M(w) | free-phase survivor profile | argmax | free(w)")
    level = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    gate_ok = True
    gate_lines = []
    L = 2
    while L <= W_MAX + 1:
        k = L // 2 - 1
        if L >= 4:
            prev = level
            level = filter_level(extend(prev), k, hardcore=False)
            assert len(level) == 2 * len(prev), ("H1 halving failed", L, len(level), len(prev))
            assert len(level) == 1 << (L // 2), ("H1 level size", L, len(level))
            log(f"# level L={L}: {len(level)} seeds = 2^{L // 2} (H1 holds)")
        for w in (L - 1, L):
            if w < 2 or w > W_MAX:
                continue
            first_one = np.argmax(level == 1, axis=1)
            sel = level[first_one == (L - w)]
            if len(sel) == 0:
                continue
            M, free, profile, word, extra, capped = free_phase(sel, k, L, w, hardcore=False)
            fields = [f"w={w:2d}", f"{len(sel):8d}", f"M(w)={M:3d}{' (cap)' if capped else ''}", str(profile), word]
            line = " | ".join(fields) + f" | free(w)={free}"
            log(line)
            if w <= 30:
                got = [p.strip() for p in fields]
                exp = base.get(w)
                if exp is None or got != exp:
                    gate_ok = False
                    gate_lines.append(f"GATE MISMATCH w={w}: got {got} expected {exp}")
            if w >= JSON_FROM_W:
                nonempty = [j for j, n in enumerate(profile) if n > 0]
                last = nonempty[-PLATEAU_LEVELS:]
                plateau["widths"][str(w)] = {
                    "L": L, "k": k, "M": M, "free": free, "profile": profile, "argmax": word,
                    "levels": [{"extra": j, "even_steps": k + j, "count": profile[j],
                                "words": words_of(sel, L, w, extra >= j)} for j in last],
                }
            if w == 30:
                for gl in gate_lines:
                    log(gl)
                log("GATE PASS" if gate_ok else "GATE FAIL")
                if not gate_ok:
                    sys.exit(2)
        L += 2

    with open(OUT_JSON, "w") as f:
        json.dump(plateau, f, indent=1)
    log(f"# wrote {OUT_JSON}")
    log("")
    log("# free(w) for w = 12..%d: %s" % (W_MAX, ", ".join(
        f"{w}:{plateau['widths'][str(w)]['free']}" for w in range(12, W_MAX + 1))))
    fmax = max(plateau["widths"][str(w)]["free"] for w in range(12, W_MAX + 1))
    log(f"H2 (free(w) <= 11 for all w <= {W_MAX}): {'HOLDS' if fmax <= 11 else 'FAILS'}, max free = {fmax} at w = "
        + ",".join(str(w) for w in range(12, W_MAX + 1) if plateau["widths"][str(w)]["free"] == fmax))

    log("")
    log("=== Table 2: (L1) and hard-core (no l_(2k-2) = l_(2k) = 0) at every even step, W_MAX = %d ===" % W_MAX)
    log("w | width-w words surviving the controllable phase | M_hc(w) | free_hc(w) | free(w) | free-phase survivor profile | argmax")
    level = np.array([[0, 1], [1, 0]], dtype=np.uint8)
    hc = {}
    L = 2
    while L <= W_MAX + 1:
        k = L // 2 - 1
        if L >= 4:
            prev = level
            level = filter_level(extend(prev), k, hardcore=True)
            log(f"# hc level L={L}: {len(level)} seeds (of {4 * len(prev)} extensions; (L1)-only level has {1 << (L // 2)})")
        for w in (L - 1, L):
            if w < 12 or w > W_MAX:
                continue
            first_one = np.argmax(level == 1, axis=1)
            sel = level[first_one == (L - w)]
            if len(sel) == 0:
                log(f"w={w:2d} | {0:8d} | no hard-core word survives the controllable phase")
                continue
            M, free, profile, word, extra, capped = free_phase(sel, k, L, w, hardcore=True)
            f_l1 = plateau["widths"][str(w)]["free"]
            hc[w] = {"count": len(sel), "M_hc": M, "free_hc": free, "free": f_l1, "profile": profile, "argmax": word}
            log(f"w={w:2d} | {len(sel):8d} | M_hc(w)={M:3d}{' (cap)' if capped else ''} | free_hc(w)={free:2d} | free(w)={f_l1:2d} | {profile} | {word}")
        L += 2
    plateau["hardcore"] = {str(w): v for w, v in hc.items()}
    with open(OUT_JSON, "w") as f:
        json.dump(plateau, f, indent=1)

    log("")
    viol = [w for w in range(20, W_MAX + 1) if w in hc and hc[w]["free_hc"] > hc[w]["free"] - 2]
    kill = [w for w in range(20, W_MAX + 1) if w in hc and hc[w]["free_hc"] == hc[w]["free"]]
    log("H3 (free_hc(w) <= free(w) - 2 for all w >= 20): " + ("HOLDS" if not viol else "FAILS at w = " + ",".join(map(str, viol))))
    log("H3 kill (free_hc(w) = free(w) for some w >= 20): " + ("NOT FIRED" if not kill else "FIRED at w = " + ",".join(map(str, kill))))
    log("# free_hc - free for w = 12..%d: %s" % (W_MAX, ", ".join(f"{w}:{hc[w]['free_hc'] - hc[w]['free']:+d}" for w in sorted(hc))))


if __name__ == "__main__":
    main()
