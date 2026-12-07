"""Free-phase census under the hard-core and the hard-core + no-00000 trace filters (targets S3-hc, S3-hc5).

The smallest statement left sufficient for S3-hc5 after the wall-state refutation is a free-phase
bound: every width-w seed whose trace rho (rho_k = 1 - s(2k,-1)) avoids 11 and 00000 loses (L1)
within B even steps after the controllable phase.  This census measures free_hc(w) and free_hc5(w),
the maximal number of successive even steps kept beyond the controllable phase (k >= L_w/2,
L_w = w rounded up to even), with the trace filters applied at every even step from time 0.
Seeds are built level by level as in forward_survivor_census.py (halving-branching), filtered by
the trace conditions available at each level.  Cross-check: the hard-core level counts must be
the Fibonacci numbers of RESULTS-FORWARD-SURVIVOR-W40.md (3, 5, 8, ... at L = 4, 6, 8, ...).
Usage: uv run --no-project --with numpy python backward-tree_hc5_census.py [W_MAX=40]
"""
import sys

W_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 40
CAP = 100


def F(X):
    return (X >> 1) ^ (X | (X << 1))


def C(X):
    return (X & 1) ^ ((X >> 1) & 1)


def trace_ok(rho, hc5):
    """rho: list of trace symbols so far.  Hard-core: no 11.  hc5: also no 00000."""
    n = len(rho)
    if n >= 2 and rho[-1] == 1 and rho[-2] == 1:
        return False
    if hc5 and n >= 5 and all(r == 0 for r in rho[-5:]):
        return False
    return True


def run(X, k_from, k_to):
    """Advance X from even step k_from to k_to, returning the row and the trace symbols rho_(k_from..k_to-1)."""
    rho = []
    for _ in range(k_from, k_to):
        rho.append(1 - (X & 1))
        X = F(F(X))
    return X, rho


def build_levels(hc5, L_max):
    """level L: seeds on positions 1..L with C_0..C_(L/2-1) = 1 and the trace filter on rho_0..rho_(L/2-1)."""
    levels = {}
    level = {}
    for X in range(4):
        if C(X) == 1:
            rho = [1 - (X & 1)]
            if trace_ok(rho, hc5):
                level[X] = rho
    levels[2] = level
    L = 2
    while L < L_max:
        k = L // 2
        new = {}
        for X, rho in level.items():
            for hi in range(4):
                Z = X | (hi << L)
                Y, _ = run(Z, 0, k)
                if C(Y) != 1:
                    continue
                r = rho + [1 - (Y & 1)]
                if trace_ok(r, hc5):
                    new[Z] = r
        L += 2
        level = new
        levels[L] = level
    return levels


for hc5 in (False, True):
    name = "hc5" if hc5 else "hc"
    print(f"=== filter {name}: (L1) at every even step, trace avoids 11{' and 00000' if hc5 else ''}")
    L_max = W_MAX if W_MAX % 2 == 0 else W_MAX + 1
    levels = build_levels(hc5, L_max)
    print("level counts: " + " ".join(f"L={L}:{len(levels[L])}" for L in sorted(levels)))
    print("w | seeds of width w past the controllable phase | free profile | free(w) | first argmax")
    for w in range(12, W_MAX + 1):
        Lw = w if w % 2 == 0 else w + 1
        k0 = Lw // 2
        seeds = {X: rho for X, rho in levels[Lw].items() if X.bit_length() == w}
        alive = {}
        for X, rho in seeds.items():
            Y, _ = run(X, 0, k0)
            alive[X] = (Y, list(rho))
        profile = []
        best, arg = -1, None
        extra = 0
        while alive and extra < CAP:
            nxt = {}
            for X, (Y, rho) in alive.items():
                if C(Y) != 1:
                    continue
                r = rho + [1 - (Y & 1)]
                if not trace_ok(r, hc5):
                    continue
                nxt[X] = (F(F(Y)), r)
            if not nxt:
                break
            extra += 1
            profile.append(len(nxt))
            alive = nxt
            best, arg = extra, min(nxt)
        word = "" if arg is None else "".join(str((arg >> i) & 1) for i in range(w))[::-1]
        print(f"{w:2d} | {len(seeds):6d} | {' '.join(map(str, profile))} | {max(best, 0)} | {word}")
