"""Verifier for proof_attempt.md and RESULTS.md: the last-event bound in terms of the strip period, at the 0001 drive.

Drive c_t = 1 iff t = 3 (mod 4).  Row integers: bit j-1 = x_j.  Event at block k: cells 1..4 at time 4k are 0 1 1 1.
Strip of a right row: A(t) = x_(t+1)(t), B(t) = x_(t+2)(t).  Cone: cells 1..t at time t, determined by the drive and
the strip (Lemma S (i)).

Part A  Lemma S (ii): for every finite seed of width 1..12 the strip is periodic from t = 0 with A | 2^(w-1), B | 2^(w-2).
Part B  Period 8, exact.  (1) The cap Z (window 15) and the families D^m Z, 0 D^m Z (D = 0010000) are re-verified
        from caps.json: closed under one block for all 16 exteriors, pattern 001/000, and no member begins 0111.
        (2) Every one of the 65536 strip pairs of period 8 is driven until its prefix enters a family (entry proves
        no event at any later block, whatever the strip does after); the last event block and entry block are
        recorded per strip.  g(8) = max last event.  Cross-checked against the tick-1 bit-sliced sweep.
        (3) Subsets: strips passing the two-diagonal realizability conditions; Lemma-S strips of seeds of width <= 14.
        (4) The block-60 SAT witness periodised with period 240 reproduces its event: g(240) >= 60 for arbitrary strips.
Part B2 SAT with 16 free strip bits at k = 60 (expect SAT), k = g(8) (expect SAT), k = g(8)+1 (expect UNSAT), bounded time.
Part C  f(w) = 16 w: (i) proved for w <= 26 from the catalog family census (entry bounds last event);
        (ii) 65536 random seeds at widths 27..64, last event against 16 w; (iii) hill climbing at widths 28, 32, 40.
Run:  uv run --no-project --with python-sat --with numpy python verify.py   (writes verify_period8.npz and exact_fw.json beside it;
      SAT results are cached in sat_strip8_block{k}.log beside it and reused when present)
"""
import json, os, subprocess, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
drive = (0, 0, 0, 1)
ROOT = "experiments/rule30"
CAPS = {c["name"]: c for c in json.load(open(f"{ROOT}/safe-invariant-multi/caps.json"))}
Zs = frozenset(2 * u for u in CAPS["X"]["states"]); LZ = 15
D = 0b0000100                      # word 0010000, x_1 leftmost: bit 2 set
T_HORIZON = 6000
M_CHECK = 14


def step(row, c):
    return ((row << 1) | c) ^ (row | (row >> 1))


def block(u, z, L):
    """one block of cells 1..L+4 with exterior z = cells L+1..L+4; returns (L-prefix, x_1 at the 4 phases)"""
    row = u | (z << L); x1 = []
    for c in drive:
        x1.append(row & 1)
        row = step(row, c) & ((1 << (L + 4)) - 1)
    return row & ((1 << L) - 1), tuple(x1)


def family(m, pre0):
    """members of D^m Z (pre0 = 0) or 0 D^m Z (pre0 = 1) and the window"""
    stack = sum(D << (7 * i) for i in range(m))
    mem = frozenset((stack | (z << (7 * m))) << pre0 for z in Zs)
    return mem, LZ + 7 * m + pre0


def closed(mem, L, pattern):
    for u in mem:
        if (u & 15) == 0b1110:
            return False, "member begins 0111"
        for z in range(16):
            nxt, x1 = block(u, z, L)
            if nxt not in mem or x1[:3] != pattern:
                return False, f"member {u} exterior {z}: next {nxt} in={nxt in mem} x1={x1}"
    return True, ""


def member(row, avail):
    """greedy membership of the avail-cell row in D^m Z or 0 D^m Z; returns (name, m) or None.
    A window L is admitted only if L + 4 <= avail, so the block map on cells 1..L reads model cells only and the
    closure under the sixteen exteriors applies to the cone's own step."""
    for pre0, name in ((0, "D*Z"), (1, "0D*Z")):
        r = row
        if pre0:
            if r & 1: continue
            r >>= 1
        m = 0
        while LZ + 7 * m + pre0 + 4 <= avail:
            if (r & ((1 << LZ) - 1)) in Zs:
                return name, m
            if (r & 127) != D:
                break
            r >>= 7; m += 1
    return None


def run_strip(args):
    """strip pair indices lo..hi (index = A | B << P); returns per-strip (last_event, entry_block, m, nevents)"""
    lo, hi, P, T = args
    out = []
    for idx in range(lo, hi):
        Aw, Bw = idx & ((1 << P) - 1), idx >> P
        row = (Aw & 1) | ((Bw & 1) << 1)
        last, nev, entry, mm = -1, 0, -1, -1
        for t in range(1, T + 1):
            c = drive[(t - 1) % 4]
            row = (step(row, c) & ((1 << t) - 1)) | (((Aw >> (t % P)) & 1) << t) | (((Bw >> (t % P)) & 1) << (t + 1))
            if t % 4 == 0:
                if (row & 15) == 0b1110:
                    last, nev = t // 4, nev + 1
                hit = member(row, t + 2)
                if hit:
                    entry, mm = t // 4, hit[1]
                    break
        out.append((last, entry, mm, nev))
    return out


def realizable_nec(Aw, Bw, P):
    for t in range(P):
        a0, a1 = (Aw >> t) & 1, (Aw >> ((t + 1) % P)) & 1
        b0, b1 = (Bw >> t) & 1, (Bw >> ((t + 1) % P)) & 1
        if b0 == 1 and a0 == a1: return False
        if b0 == 0 and b1 == 0 and a0 != a1: return False
    return True


def last_event_seed(s, T):
    row = s; le = -1
    for t in range(1, T + 1):
        row = step(row, drive[(t - 1) % 4])
        if t % 4 == 0 and (row & 15) == 0b1110: le = t // 4
    return le


def main():
    # ------------------------------------------------------------ Part A
    print("== Part A: Lemma S (ii) on every seed of width 1..12", flush=True)
    okA = True
    for w in range(1, 13):
        PA, PB = 1 << max(w - 1, 0), 1 << max(w - 2, 0)
        steps = 3 * PA + 8
        for s in range(1 << (w - 1), 1 << w):
            row = s; A = []; B = []
            for t in range(steps):
                A.append((row >> t) & 1); B.append((row >> (t + 1)) & 1)
                row = step(row, drive[t % 4])
            if not (all(A[t] == A[t + PA] for t in range(steps - PA)) and all(B[t] == B[t + PB] for t in range(steps - PB))):
                okA = False; print(f"  VIOLATION width {w} seed {s:b}")
        print(f"  width {w:2d}: {1 << (w - 1)} seeds, A {PA}-periodic and B {PB}-periodic from t = 0", flush=True)
    print("Lemma S (ii) exact check:", "PASS" if okA else "FAIL", flush=True)

    # ------------------------------------------------------------ Part B (1)
    print("== Part B (1): families at 0001 re-verified from caps.json", flush=True)
    okB1 = True
    r, why = closed(Zs, LZ, (0, 0, 1)); okB1 &= r
    print(f"  cap Z: {len(Zs)} members, window {LZ}, closed with pattern 001 and no member begins 0111: {r} {why}")
    for pre0, name in ((0, "D^m Z"), (1, "0 D^m Z")):
        pat = (0, 0, 1) if pre0 == 0 else (0, 0, 0)
        res = []
        for m in range(M_CHECK + 1):
            mem, L = family(m, pre0)
            r, why = closed(mem, L, pat); res.append(r)
            if not r: print(f"  {name} m={m}: {why}")
        okB1 &= all(res)
        print(f"  {name}: closed, pattern {''.join(map(str, pat))}, no member begins 0111, for m = 0..{M_CHECK}: {all(res)}")
    stack_ok = {}
    for r3 in (0, 1):
        xs = [(D >> j) & 1 for j in range(7)]; trace = []; first = []
        for ph, c in enumerate(drive):
            trace.append(xs[-1]); first.append(xs[0])
            ext = [c] + xs + [(0, 0, 1, r3)[ph]]
            xs = [ext[j - 1] ^ (ext[j] | ext[j + 1]) for j in range(1, 8)]
        stack_ok[r3] = (xs == [(D >> j) & 1 for j in range(7)], tuple(trace), tuple(first))
    print(f"  stack lemma, D under right-neighbour column (0,0,1,r3): r3=0 -> returns {stack_ok[0][0]}, last-cell column {stack_ok[0][1]}, "
          f"first-cell column {stack_ok[0][2]}; r3=1 -> returns {stack_ok[1][0]}, last-cell column {stack_ok[1][1]}, first-cell column {stack_ok[1][2]}  (drive column {drive})")
    z_phase3 = {block(z, ext, LZ)[1][3] for z in Zs for ext in range(16)}
    print(f"  x_1 at phase 3 over all members of Z and all exteriors: {sorted(z_phase3)}")
    print("Part B (1):", "PASS" if okB1 else "FAIL", flush=True)

    # ------------------------------------------------------------ Part B (2)
    print("== Part B (2): all 65536 strip pairs of period 8, driven until family entry", flush=True)
    P = 8; N = 1 << (2 * P)
    t0 = time.time()
    chunk = 2048
    jobs = [(lo, min(lo + chunk, N), P, T_HORIZON) for lo in range(0, N, chunk)]
    with Pool(max(1, min(8, os.cpu_count() - 1))) as pool:
        parts = pool.map(run_strip, jobs, chunksize=1)
    res = np.array([r for p in parts for r in p], dtype=np.int64)
    last, entry, mval, nev = res[:, 0], res[:, 1], res[:, 2], res[:, 3]
    np.savez(f"{HERE}/verify_period8.npz", last=last, entry=entry, m=mval, nevents=nev)
    never = int((entry < 0).sum())
    g8 = int(last.max()); arg = np.flatnonzero(last == g8)
    print(f"  {N} strips in {time.time() - t0:.0f} s; never entered within {T_HORIZON // 4} blocks: {never}")
    mdist = dict(zip(*(a.tolist() for a in np.unique(mval, return_counts=True))))
    print(f"  entry block: max {int(entry.max())}, median {float(np.median(entry)):.0f}; m distribution {mdist}")
    print(f"  max m used = {int(mval.max())}; family closure verified above to m = {M_CHECK}: {'covers all entries' if mval.max() <= M_CHECK else 'NOT COVERED'}")
    print(f"  g(8) = max last event block = {g8}, attained by {len(arg)} strip(s):")
    for r in arg:
        print(f"     A={''.join(str((int(r) >> j) & 1) for j in range(P))} B={''.join(str((int(r) >> (P + j)) & 1) for j in range(P))} events={int(nev[r])} entry block {int(entry[r])} m={int(mval[r])}")
    print(f"  strips with no event at all: {int((last < 0).sum())}; max events per strip {int(nev.max())}")
    print(f"  last-event quantiles .5/.9/.99/1: {np.quantile(last, [.5, .9, .99, 1]).tolist()}")
    print(f"  entry minus last event: min {int((entry - last).min())}, max {int((entry - last).max())}")
    npy = f"{ROOT}/strip-driven-cone/last_event_P8.npy"
    if os.path.exists(npy):
        le1 = np.load(npy)
        print(f"  cross-check against tick-1 bit-sliced sweep (300 blocks): identical last events on all strips: {bool(np.array_equal(le1, last))}, tick-1 max {int(le1.max())}")
    okB2 = never == 0 and mval.max() <= M_CHECK
    print("Part B (2) exhaustive settling proof for period 8:", "PASS" if okB2 else "FAIL", flush=True)

    nec = np.array([realizable_nec(i & 255, i >> 8, 8) for i in range(N)])
    print(f"  strips passing the two-diagonal realizability conditions: {int(nec.sum())}; g over them = {int(last[nec].max())}")
    lemS = {}
    for w in range(1, 15):
        PA = 1 << (w - 1)
        for s in range(1 << (w - 1), 1 << w):
            row = s; A = 0; B = 0; per8 = True
            for t in range(PA + 8):
                a, b = (row >> t) & 1, (row >> (t + 1)) & 1
                if t < 8: A |= a << t; B |= b << t
                elif ((A >> (t % 8)) & 1) != a or ((B >> (t % 8)) & 1) != b: per8 = False; break
                row = step(row, drive[t % 4])
            if per8:
                lemS.setdefault(A | (B << 8), []).append(s)
    seeds_p8 = sum(len(v) for v in lemS.values())
    gS = max(int(last[i]) for i in lemS)
    small = {i: v for i, v in lemS.items() if any(s < 16 for s in v)}
    print(f"  Lemma-S strips of period dividing 8 among seeds of width <= 14: {len(lemS)} distinct strips from {seeds_p8} seeds; "
          f"max last event over them {gS}")
    print(f"  width-<=4 seeds: strips {[(f'{i & 255:08b}'[::-1], f'{i >> 8:08b}'[::-1]) for i in small]} last events {[int(last[i]) for i in small]}")
    bad = 0
    for i, seeds in lemS.items():
        for s in seeds[:2]:
            if last_event_seed(s, 4 * (int(entry[i]) + 1)) != last[i]: bad += 1
    print(f"  seed-vs-strip last event agreement (two seeds per strip): {'all agree' if bad == 0 else f'MISMATCH x{bad}'}")
    w60 = open(f"{HERE}/sat_block60.log").read().split("width 241): ")[1].split()[0]
    row = int(w60[::-1], 2)
    A240 = []; B240 = []
    for t in range(240):
        A240.append((row >> t) & 1); B240.append((row >> (t + 1)) & 1); row = step(row, drive[t % 4])
    row = A240[0] | (B240[0] << 1)
    for t in range(1, 241):
        row = (step(row, drive[(t - 1) % 4]) & ((1 << t) - 1)) | (A240[t % 240] << t) | (B240[t % 240] << (t + 1))
    ev60 = (row & 15) == 0b1110
    print(f"  block-60 witness strip periodised with period 240 fed to the cone: event at block 60 = {ev60}  (so g(240) >= 60 over arbitrary strips)")

    # ------------------------------------------------------------ Part B2
    print("== Part B2: SAT, strip of period 8 as 16 free bits (bounded time)", flush=True)
    SAT_TMO = int(os.environ.get("SAT_TMO", "900"))
    procs = {}
    for k in (60, g8, g8 + 1):
        if os.path.exists(f"{HERE}/sat_strip8_block{k}.log"):
            procs[k] = None                     # cached result from an earlier run of this script
            continue
        procs[k] = subprocess.Popen(["timeout", str(SAT_TMO), sys.executable, f"{HERE}/sat_strip8.py", str(k), "8"],
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    # ------------------------------------------------------------ Part C
    print("== Part C (i): f(w) <= 16 w. Exact f(w) for w <= 18 (every seed, last event and family entry, exact_fw.py);", flush=True)
    print("   widths 19..26 bounded by the catalog family census (entry bounds the last event)", flush=True)
    sys.path.insert(0, HERE)
    from exact_fw import census_exact
    ex = census_exact(18, max(1, min(8, os.cpu_count() - 1)))
    json.dump(ex, open(f"{HERE}/exact_fw.json", "w"), indent=1)
    okC = all(v["never"] == 0 and v["f"] <= 16 * w and v["f"] < v["entry_max"] for w, v in ex.items())
    cens = {}
    for W in (20, 22, 24, 26):
        p = f"{ROOT}/safe-invariant-multi/family_census_0001_W{W}.json"
        if os.path.exists(p):
            d = json.load(open(p)); cens[W] = (d["latest_entry"], d["never_entered"], d["argmax"])
    for w in range(19, 27):
        W = min(Wc for Wc in cens if Wc >= w); le, nv, am = cens[W]
        bound = le // 4 - 1
        ok = nv == 0 and bound <= 16 * w
        okC &= ok
        print(f"  width {w:2d}: every seed of width <= {W} enters a family by step {le} (block {le // 4}, catalog census); last event <= {bound} <= 16w = {16 * w}: {ok}")
    print("Part C (i):", "PASS (f(w) <= 16 w proved for all w <= 26; exact f(w) to 18)" if okC else "FAIL", flush=True)

    print("== Part C (ii): random seeds of width 27..64, 65536 per width, bit-sliced, 700 blocks", flush=True)
    rng = np.random.default_rng(7)
    S = 65536
    full = (1 << S) - 1
    def rand_mask():
        return int.from_bytes(np.packbits(rng.integers(0, 2, size=S, dtype=np.uint8), bitorder="little").tobytes(), "little")
    for w in (27, 28, 32, 40, 48, 64):
        cells = [rand_mask() for _ in range(w - 1)] + [full]
        lastw = np.full(S, -1, dtype=np.int64)
        T = 2800
        for t in range(1, T + 1):
            c = full if drive[(t - 1) % 4] else 0
            ext = [c] + cells + [0, 0]
            cells = [ext[j - 1] ^ (ext[j] | ext[j + 1]) for j in range(1, len(cells) + 2)]
            if t % 4 == 0:
                ev = (full ^ cells[0]) & cells[1] & cells[2] & cells[3]
                if ev:
                    e = np.unpackbits(np.frombuffer(ev.to_bytes((S + 7) // 8, "little"), dtype=np.uint8), bitorder="little")[:S].astype(bool)
                    lastw[e] = t // 4
        print(f"  width {w}: max last event {int(lastw.max())} (16w = {16 * w}), late (>= {T // 4 - 40}): {int((lastw >= T // 4 - 40).sum())}, "
              f"quantiles .5/.99/1: {np.quantile(lastw, [.5, .99, 1]).tolist()}", flush=True)

    print("== Part C (iii): hill climbing on the last event at widths 28, 32, 40 (3000 flips each)", flush=True)
    rs = np.random.default_rng(11)
    for w in (28, 32, 40):
        best_s = (1 << (w - 1)) | int(rs.integers(0, 1 << (w - 1)))
        best = last_event_seed(best_s, 4 * 16 * w + 400)
        for it in range(3000):
            cand = best_s ^ (1 << int(rs.integers(0, w - 1)))
            if rs.random() < 0.3: cand ^= 1 << int(rs.integers(0, w - 1))
            le = last_event_seed(cand, 4 * 16 * w + 400)
            if le >= best: best, best_s = le, cand
        print(f"  width {w}: best last event found {best} (16w = {16 * w}) seed {best_s}", flush=True)

    print("== Part B2 results", flush=True)
    for k, pr in procs.items():
        if pr is None:
            print(f"  k={k} (cached): {open(f'{HERE}/sat_strip8_block{k}.log').read().strip()}"); continue
        out, _ = pr.communicate()
        tag = "timeout" if pr.returncode == 124 else f"exit {pr.returncode}"
        if pr.returncode == 124:
            open(f"{HERE}/sat_strip8_block{k}.log", "w").write(f"period 8 strip, block {k}: timeout after {SAT_TMO} s\n")
        print(f"  k={k}: {out.strip() if out.strip() else tag}")
    print("DONE")


if __name__ == "__main__":
    main()
