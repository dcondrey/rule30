"""Independent verifier for the safe-invariant certificates in this directory.

Re-implements the 0111-driven right half-line rule
    x_0(t) = (0,1,1,1)[t mod 4],  x_j(t+1) = x_(j-1)(t) XOR (x_j(t) OR x_(j+1)(t))  (j >= 1)
cell by cell (pure Python lists, plus a numpy cell-plane form vectorized over prefixes or seeds;
no shift-based row arithmetic and no imports from the sibling scripts). A prefix integer u has
bit j-1 = x_j at a time divisible by 4; a block is four updates from such a time.

Checks
  1  S20 = safe_L20.npy: x_1 = 0 on every member, closed under all 16 exteriors (pure-list,
     every transition), successors cross-checked against the numpy table, and equal to an
     independently recomputed greatest fixed point.
  2  T28 = combined_W16.json["T28"]: 44 members, x_1 = 0, closed under all 16 exteriors.
  3  lift(S20) union T28 is closed at window 28 (reduction to check 1 by locality, locality
     tested on samples, T28 images tested directly).
  4  Every seed of width <= 12 replayed by pure-list simulation to its certification time;
     2354 and 2125 replayed explicitly; S20-only statistics compared with entry_W8/W12.json.
  4b Every seed of width <= 18 replayed by a bit-sliced numpy cell simulation; S20-only
     statistics compared with entry_W14/16/18.json, combined certification with
     entry28_W16/W18.json; late-orbit block periods of the S20 misses measured.
  5  Corrupted-input controls that must be rejected.
Writes verification.json; exits 1 on any failure.
"""
import hashlib, json, os, random, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVE = (0, 1, 1, 1)
L20, L28 = 20, 28
M20 = (1 << L20) - 1
T_HORIZON = 3000
INPUTS = ["safe_L20.npy", "combined_W16.json", "entry_W8.json", "entry_W12.json", "entry_W14.json",
          "entry_W16.json", "entry_W18.json", "entry28_W16.json", "entry28_W18.json"]


def path(name):
    return os.path.join(HERE, name)


def sha256(name):
    h = hashlib.sha256()
    with open(path(name), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------- pure-list rule ----------
def step_window(cells, c):
    """One update of a finite window x_1..x_n with unknown right tail: returns x_1..x_(n-1) (exact)."""
    n = len(cells)
    return [(c if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(n - 1)]


def block_list(u, z, L):
    """L-prefix after one block from prefix u (L cells) and exterior z (cells L+1..L+4)."""
    cells = [(u >> i) & 1 for i in range(L)] + [(z >> i) & 1 for i in range(4)]
    for c in DRIVE:
        cells = step_window(cells, c)
    assert len(cells) == L
    v = 0
    for i, b in enumerate(cells):
        v |= b << i
    return v


def step_seed(cells, c):
    """One exact update of a finitely supported row x_1..x_n (zeros beyond); returns n+1 cells."""
    n = len(cells)
    out = []
    for i in range(n + 1):
        left = c if i == 0 else cells[i - 1]
        mid = cells[i] if i < n else 0
        right = cells[i + 1] if i + 1 < n else 0
        out.append(left ^ (mid | right))
    return out


def prefix_of(cells, L):
    v = 0
    for i in range(min(L, len(cells))):
        v |= cells[i] << i
    return v


# ---------- numpy cell-plane transition table at window 20 ----------
def transition_table(L):
    u = np.arange(1 << L, dtype=np.int64)
    base = [((u >> i) & 1).astype(np.uint8) for i in range(L)]
    weights = [np.int64(1) << np.int64(i) for i in range(L)]
    nxt = np.empty((16, 1 << L), dtype=np.int64)
    for z in range(16):
        cells = base + [np.full(1 << L, (z >> i) & 1, dtype=np.uint8) for i in range(4)]
        for c in DRIVE:
            n = len(cells)
            cells = [((np.uint8(c) if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1])).astype(np.uint8)
                     for i in range(n - 1)]
        v = np.zeros(1 << L, dtype=np.int64)
        for i in range(L):
            v |= cells[i].astype(np.int64) * weights[i]
        nxt[z] = v
    return nxt


def greatest_fixed_point(nxt, L):
    """Backward kill propagation: a prefix dies if x_1 = 1 or some exterior leads to a dead prefix."""
    n = 1 << L
    dead = (np.arange(n, dtype=np.int64) & 1).astype(bool)
    # reverse adjacency via sort
    src = np.tile(np.arange(n, dtype=np.int64), 16)
    dst = nxt.reshape(-1)
    order = np.argsort(dst, kind="stable")
    src_sorted = src[order]
    starts = np.searchsorted(dst[order], np.arange(n + 1, dtype=np.int64))
    frontier = np.nonzero(dead)[0]
    rounds = 0
    while frontier.size:
        rounds += 1
        preds = np.concatenate([src_sorted[starts[v]:starts[v + 1]] for v in frontier]) if frontier.size < 4096 else \
            src_sorted[np.concatenate([np.arange(starts[v], starts[v + 1]) for v in frontier])]
        preds = np.unique(preds)
        preds = preds[~dead[preds]]
        dead[preds] = True
        frontier = preds
    return ~dead, rounds


# ---------- checkers ----------
def check_S20_closure(S, early_exit=False, nxt=None):
    """Pure-list closure of S over all members and exteriors. Returns dict and list of successors."""
    members = np.nonzero(S)[0].tolist()
    x1_bad, out_bad, mismatch, transitions = 0, 0, 0, 0
    first_failure = None
    for u in members:
        if u & 1:
            x1_bad += 1
            if first_failure is None: first_failure = dict(kind="x1", u=u)
            if early_exit: break
        for z in range(16):
            v = block_list(u, z, L20)
            transitions += 1
            if nxt is not None and int(nxt[z, u]) != v:
                mismatch += 1
            if not S[v]:
                out_bad += 1
                if first_failure is None: first_failure = dict(kind="exit", u=u, z=z, v=v)
                if early_exit: break
        if early_exit and first_failure is not None:
            break
    ok = x1_bad == 0 and out_bad == 0 and mismatch == 0
    return dict(ok=ok, members=len(members), transitions=transitions, x1_violations=x1_bad,
                exits=out_bad, table_mismatches=mismatch if nxt is not None else None,
                first_failure=first_failure)


def check_T28(T28, S20):
    Tset = set(T28)
    x1_bad = [u for u in T28 if u & 1]
    exits_T, exits_union, transitions = [], [], 0
    for u in T28:
        for z in range(16):
            v = block_list(u, z, L28)
            transitions += 1
            if v not in Tset:
                exits_T.append((u, z, v))
                if not S20[v & M20]:
                    exits_union.append((u, z, v))
    return dict(size=len(T28), distinct=len(Tset), size_ok=len(T28) == 44 and len(Tset) == 44,
                x1_ok=not x1_bad, x1_violations=x1_bad[:5], transitions=transitions,
                closed_in_T28=not exits_T, exits_T28=len(exits_T),
                closed_in_union=not exits_union, exits_union=[list(e) for e in exits_union[:5]],
                overlap_with_liftS20=sum(1 for u in T28 if S20[u & M20]))


def certified(p, S20, Tset):
    if S20[p & M20]:
        return "S20"
    if p in Tset:
        return "T28"
    return None


def replay_seed(R, S20, Tset, T=T_HORIZON, stop_on_S20=True, trace=False):
    cells = [(R >> i) & 1 for i in range(max(R.bit_length(), 1))]
    first_comb, first_comb_via, first_s20 = None, None, None
    hist = []
    for t in range(T):
        if t % 4 == 0:
            p = prefix_of(cells, L28)
            via = certified(p, S20, Tset)
            if trace: hist.append(p)
            if via and first_comb is None:
                first_comb, first_comb_via = t, via
            if via == "S20" and first_s20 is None:
                first_s20 = t
                if stop_on_S20: break
        cells = step_seed(cells, DRIVE[t % 4])
    return dict(seed=R, first_certified=first_comb, via=first_comb_via, first_S20=first_s20), hist


def stats_like_census(W, s20_entry):
    """Reproduce entry_census.py's summary for seeds 0..2^W-1 from S20-only entry times (-1 = never)."""
    e = np.asarray(s20_entry[:1 << W], dtype=np.int64)
    never = np.nonzero(e < 0)[0]
    return dict(W=W, T=T_HORIZON, seeds=1 << W, never_entered=int(len(never)), latest_entry=int(e.max()),
                argmax=int(e.argmax()), never_list=[int(s) for s in never[:20]])


# ---------- bit-sliced numpy simulation over seeds ----------
def seed_planes(seeds, nrows):
    seeds = np.asarray(seeds, dtype=np.int64)
    nl = (len(seeds) + 63) // 64
    pad = nl * 64 - len(seeds)
    C = np.zeros((nrows, nl), dtype=np.uint64)
    for j in range(max(int(seeds.max()).bit_length(), 1)):
        bits = ((seeds >> j) & 1).astype(np.uint8)
        bits = np.concatenate([bits, np.zeros(pad, dtype=np.uint8)])
        C[j] = np.packbits(bits, bitorder="little").view(np.uint64)
    return C, nl


def prefixes_from_planes(C, L, nseeds):
    nl = C.shape[1]
    bits = np.unpackbits(np.ascontiguousarray(C[:L]).view(np.uint8).reshape(L, nl, 8), axis=2,
                         bitorder="little").reshape(L, nl * 64)[:, :nseeds]
    idx = np.zeros(nseeds, dtype=np.int64)
    for j in range(L):
        idx |= bits[j].astype(np.int64) << np.int64(j)
    return idx


def sliced_run(seeds, T, S20, Tarr, record_from=None):
    seeds = np.asarray(seeds, dtype=np.int64)
    n = len(seeds)
    W = max(int(seeds.max()).bit_length(), 1)
    nrows = W + T + 2
    C, nl = seed_planes(seeds, nrows)
    ALL = np.uint64(0xFFFFFFFFFFFFFFFF)
    first_s20 = np.full(n, -1, dtype=np.int64)
    first_comb = np.full(n, -1, dtype=np.int64)
    via_T28 = np.zeros(n, dtype=bool)
    rec = []
    for t in range(T):
        if t % 4 == 0:
            idx = prefixes_from_planes(C, L28, n)
            in_s = S20[idx & M20]
            in_t = np.isin(idx, Tarr)
            newc = (first_comb < 0) & (in_s | in_t)
            via_T28 |= newc & ~in_s
            first_comb[newc] = t
            first_s20[(first_s20 < 0) & in_s] = t
            if record_from is not None and t >= record_from:
                rec.append(idx)
        hi = min(W + t + 1, nrows - 1)          # rows 0..hi-1 updated; row hi is still zero
        drive = ALL if DRIVE[t % 4] else np.uint64(0)
        left = np.empty((hi, nl), dtype=np.uint64)
        left[0] = drive
        left[1:] = C[0:hi - 1]
        C[0:hi] = left ^ (C[0:hi] | C[1:hi + 1])
    return first_s20, first_comb, via_T28, (np.array(rec) if rec else None)


def min_period(seq):
    n = len(seq)
    for p in range(1, n // 2 + 1):
        if all(seq[k] == seq[k + p] for k in range(n - p)):
            return p
    return None


def main():
    t_start = time.time()
    results = dict(inputs={n: sha256(n) for n in INPUTS}, checks={}, controls={})
    fail = []

    # ---- load
    S20 = np.load(path("safe_L20.npy"))
    shape_ok = S20.shape == (1 << L20,) and S20.dtype == np.bool_ and int(S20.sum()) == 92271
    comb = json.load(open(path("combined_W16.json")))
    T28 = [int(u) for u in comb["T28"]]
    Tset = set(T28)
    Tarr = np.array(sorted(Tset), dtype=np.int64)
    entry = {W: json.load(open(path(f"entry_W{W}.json"))) for W in (8, 12, 14, 16, 18)}
    entry28 = {W: json.load(open(path(f"entry28_W{W}.json"))) for W in (16, 18)}

    # ---- check 1
    t0 = time.time()
    nxt = transition_table(L20)
    t_table = time.time() - t0
    t0 = time.time()
    c1 = check_S20_closure(S20, nxt=nxt)
    t_close = time.time() - t0
    t0 = time.time()
    gfp, rounds = greatest_fixed_point(nxt, L20)
    gfp_equal = bool(np.array_equal(gfp, S20))
    # every non-member with x_1 = 0 has an exterior leading out of S20 (one-step witness)
    nonmem = np.nonzero(~S20 & ((np.arange(1 << L20) & 1) == 0))[0]
    leads_out = np.zeros(len(nonmem), dtype=bool)
    for z in range(16):
        leads_out |= ~S20[nxt[z, nonmem]]
    c1.update(shape_dtype_count_ok=shape_ok, size=int(S20.sum()),
              expected_transitions=92271 * 16, gfp_size=int(gfp.sum()), gfp_kill_rounds=rounds,
              gfp_equal=gfp_equal, nonmembers_x1_zero=int(len(nonmem)),
              nonmembers_with_exit_witness=int(leads_out.sum()),
              all_nonmembers_have_exit=bool(leads_out.all()),
              prefix_6_member=bool(S20[6]),
              seconds=dict(table=round(t_table, 1), closure=round(t_close, 1), gfp=round(time.time() - t0, 1)))
    c1["pass"] = bool(c1["ok"] and shape_ok and c1["transitions"] == 92271 * 16 and gfp_equal
                      and c1["all_nonmembers_have_exit"])
    results["checks"]["1_S20"] = c1

    # ---- check 2
    c2 = check_T28(T28, S20)
    c2["pass"] = bool(c2["size_ok"] and c2["x1_ok"] and c2["closed_in_T28"])
    results["checks"]["2_T28"] = c2

    # ---- check 3
    rng = random.Random(20261002)
    members = np.nonzero(S20)[0]
    loc_bad, loc_n = 0, 0
    for _ in range(20000):
        u = int(members[rng.randrange(len(members))]) | (rng.randrange(256) << L20)
        z = rng.randrange(16)
        v28 = block_list(u, z, L28)
        v20 = block_list(u & M20, (u >> L20) & 15, L20)
        loc_n += 1
        if (v28 & M20) != v20 or not S20[v28 & M20]:
            loc_bad += 1
    for _ in range(5000):   # locality on arbitrary 28-states as well
        u = rng.randrange(1 << L28); z = rng.randrange(16)
        loc_n += 1
        if (block_list(u, z, L28) & M20) != block_list(u & M20, (u >> L20) & 15, L20):
            loc_bad += 1
    c3 = dict(reduction="After one block, cells 1..20 depend only on cells 1..24 (each update reads "
                        "x_(j-1), x_j, x_(j+1)), all inside the 28-window; so the 20-prefix of G28(p, z) "
                        "is G20(p mod 2^20, bits 20..23 of p), and lift(S20) is closed at window 28 "
                        "exactly when S20 is closed at window 20 (check 1).",
              locality_samples=loc_n, locality_failures=loc_bad,
              T28_images_in_union=c2["closed_in_union"], T28_images_in_T28=c2["closed_in_T28"],
              T28_overlap_with_liftS20=c2["overlap_with_liftS20"])
    c3["pass"] = bool(c1["pass"] and loc_bad == 0 and c2["closed_in_union"] and c2["x1_ok"])
    results["checks"]["3_union"] = c3

    # ---- check 4 (pure lists, width <= 12)
    t0 = time.time()
    per = []
    for R in range(1 << 12):
        r, _ = replay_seed(R, S20, Tset)
        per.append(r)
    s20_entry = [r["first_S20"] if r["first_S20"] is not None else -1 for r in per]
    uncert = [r["seed"] for r in per if r["first_certified"] is None]
    via_t = [r["seed"] for r in per if r["via"] == "T28"]
    st8, st12 = stats_like_census(8, s20_entry), stats_like_census(12, s20_entry)
    r2354, _ = replay_seed(2354, S20, Tset, stop_on_S20=False)
    r2125, _ = replay_seed(2125, S20, Tset, stop_on_S20=False)
    c4 = dict(seeds=1 << 12, uncertified=uncert, all_certified=not uncert,
              latest_certification=max(r["first_certified"] for r in per),
              certified_first_via_T28=via_t,
              S20_stats_W8=st8, S20_stats_W8_match=st8 == entry[8],
              S20_stats_W12=st12, S20_stats_W12_match=st12 == entry[12],
              seed_2354=r2354, seed_2125=r2125, seconds=round(time.time() - t0, 1))
    c4["pass"] = bool(not uncert and c4["S20_stats_W8_match"] and c4["S20_stats_W12_match"]
                      and r2354["first_S20"] is None and r2354["via"] == "T28"
                      and r2125["first_S20"] == 408 and r2125["via"] == "S20")
    results["checks"]["4_seeds_W12_pure_list"] = c4

    # ---- check 4b (bit-sliced, width <= 18)
    t0 = time.time()
    W = 18
    seeds = np.arange(1 << W, dtype=np.int64)
    TA = 1000
    fs, fc, vt, _ = sliced_run(seeds, TA, S20, Tarr)
    misses = np.nonzero(fs < 0)[0]
    fsB, fcB, vtB, rec = sliced_run(misses, T_HORIZON, S20, Tarr, record_from=2000)
    # phase B is an exact replay from t=0, so its entries replace phase A's for those seeds
    fs[misses], fc[misses], vt[misses] = fsB, fcB, vtB
    pure_vs_sliced = all((s20_entry[R] == fs[R]) and
                         ((per[R]["first_certified"] if per[R]["first_certified"] is not None else -1) == fc[R])
                         for R in range(1 << 12))
    stats = {w: stats_like_census(w, fs) for w in (14, 16, 18)}
    comb_stats = {}
    for w in (16, 18):
        e = fc[:1 << w]
        never = np.nonzero(e < 0)[0]
        comb_stats[w] = dict(W=w, T=T_HORIZON, seeds=1 << w, never_entered=int(len(never)),
                             latest_entry=int(e.max()), argmax=int(e.argmax()),
                             never_list=[int(s) for s in never[:20]])
    periods = {L: {} for L in (12, 20, 28)}
    for k in range(len(misses)):
        for L in periods:
            p = min_period((rec[:, k] & ((1 << L) - 1)).tolist())
            periods[L][p] = periods[L].get(p, 0) + 1
    late20 = sorted(set(int(x) for x in np.unique(rec & M20))) if rec is not None else []
    late_states = set(int(x) for x in np.unique(rec)) if rec is not None else set()
    misses_by_w = {w: int((misses < (1 << w)).sum()) for w in (14, 16, 18)}
    c4b = dict(seeds=1 << W, pure_list_agrees_on_W12=pure_vs_sliced,
               S20_stats={w: stats[w] for w in stats},
               S20_stats_match={w: stats[w] == entry[w] for w in stats},
               combined_stats={w: comb_stats[w] for w in comb_stats},
               combined_stats_match={w: comb_stats[w] == entry28[w] for w in comb_stats},
               S20_misses_by_width=misses_by_w,
               misses_certified_via_T28=int(vt[misses].sum()),
               miss_T28_entry_latest=int(fc[misses].max()) if len(misses) else None,
               late_block_period_histogram={f"L{L}": {str(k): v for k, v in sorted(h.items(), key=lambda kv: (kv[0] is None, kv[0] or 0))}
                                            for L, h in periods.items()},
               late_period_note="minimal period in blocks of the L-prefix over block times 2000..2996 "
                                "(None = no period <= 125 blocks)",
               late_20prefix_states_of_misses=late20,
               late_20prefixes_in_S20=sum(1 for x in late20 if S20[x]),
               late_28prefix_states_of_misses=len(late_states),
               late_states_subset_of_T28=late_states <= Tset,
               late_states_x1_zero=all(not (s & 1) for s in late_states),
               seconds=round(time.time() - t0, 1))
    c4b["pass"] = bool(pure_vs_sliced and all(c4b["S20_stats_match"].values())
                       and all(c4b["combined_stats_match"].values())
                       and comb_stats[16]["never_entered"] == 0 and comb_stats[18]["never_entered"] == 0)
    results["checks"]["4b_seeds_W18_sliced"] = c4b

    # ---- controls
    # (a) remove an S20 member that is the image of a different member
    victim = None
    for u in members.tolist():
        for z in range(16):
            v = block_list(u, z, L20)
            if v != u and S20[v]:
                victim, pred = v, (u, z)
                break
        if victim is not None:
            break
    bad = S20.copy(); bad[victim] = False
    ca = check_S20_closure(bad, early_exit=True)
    gfp_bad_equal = bool(np.array_equal(gfp, bad))
    results["controls"]["a_S20_bit_flip"] = dict(
        removed=victim, predecessor=list(pred), closure_rejects=not ca["ok"],
        closure_first_failure=ca["first_failure"], gfp_comparison_rejects=not gfp_bad_equal,
        rejected=bool(not ca["ok"] and not gfp_bad_equal))
    # (b) replace one T28 member with an x_1 = 1 state (size stays 44)
    badT = T28[1:] + [T28[0] | 1]
    cb = check_T28(badT, S20)
    results["controls"]["b_T28_x1_state"] = dict(
        inserted=T28[0] | 1, size=cb["size"], x1_check_rejects=not cb["x1_ok"],
        closure_check_rejects=not cb["closed_in_T28"], rejected=bool(not cb["x1_ok"]))
    # (c) claim seed 2354 enters S20 (at its T28 certification time, and at any time <= 3000)
    tclaim = r2354["first_certified"]
    cells = [(2354 >> i) & 1 for i in range(12)]
    for t in range(tclaim):
        cells = step_seed(cells, DRIVE[t % 4])
    p_claim = prefix_of(cells, L28)
    results["controls"]["c_claim_2354_in_S20"] = dict(
        claimed_time=tclaim, prefix28=p_claim, prefix20_in_S20=bool(S20[p_claim & M20]),
        ever_in_S20_by_3000=r2354["first_S20"] is not None,
        rejected=bool(not S20[p_claim & M20] and r2354["first_S20"] is None))
    for name, c in results["controls"].items():
        if not c["rejected"]:
            fail.append(f"control {name} not rejected")
    for name, c in results["checks"].items():
        if not c["pass"]:
            fail.append(f"check {name} failed")
    results["status"] = "pass" if not fail else "fail"
    results["failures"] = fail
    results["runtime_seconds"] = round(time.time() - t_start, 1)
    results["python"] = sys.version.split()[0]
    results["numpy"] = np.__version__
    with open(path("verification.json"), "w") as f:
        json.dump(results, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps({"status": results["status"], "failures": fail, "runtime_seconds": results["runtime_seconds"]}))
    return 0 if not fail else 1


if __name__ == "__main__":
    assert sys.byteorder == "little"
    sys.exit(main())
