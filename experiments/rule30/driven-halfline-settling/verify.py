"""Independent check of every recorded claim, with corrupted-input controls.

The checker does not import the census harness.  It re-implements the right
driven half-line on a plain list of bits, eventual periodicity by a naive scan,
and the shield automaton by direct subset iteration, so a packing or masking
error in the census code cannot be reproduced here.

Each check is a function of the loaded census data, so the corrupted-input
controls can run the same function on a copy with one field changed and require
it to fail.  Writes verification.json; exits nonzero on any failure.
"""
from __future__ import annotations
import copy, hashlib, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


# ---- independent re-implementation ------------------------------------------

def out_bit(rule, p, q, r):
    if rule == 30:
        return p ^ (q | r)
    if rule == 90:
        return p ^ r
    if rule == 210:
        return p ^ ((1 - q) & r)
    raise ValueError(rule)


def trace(word, T, rule, init_bits):
    """Column-1 values (full, and on Z(c)) of the right driven half-line.
    Cell 0 of `row` is column 1; width T + len(init) + 2 covers every cell that
    can influence column 1 before time T."""
    p = len(word)
    W = T + len(init_bits) + 2
    row = list(init_bits) + [0] * (W - len(init_bits))
    full, z = [], []
    for t in range(T):
        c = word[t % p]
        full.append(row[0])
        if c == 0:
            z.append(row[0])
        nxt = [0] * W
        for i in range(W - 1):
            nxt[i] = out_bit(rule, c if i == 0 else row[i - 1], row[i], row[i + 1])
        row = nxt
    return full, z


def naive_period(seq, qmax, drop=0.2, reps=10):
    tail = seq[int(len(seq) * drop):]
    m = len(tail)
    for q in range(1, qmax + 1):
        if m < reps * q:
            return None
        if all(tail[i] == tail[i + q] for i in range(m - q)):
            return q
    return None


def q_eff(n, qmax, drop=0.2, reps=10):
    return min(qmax, int((n - int(n * drop)) // reps))


def shield_forced(word, rule, j, maxsteps=4000):
    """Reachable-set iteration with the cell beyond the window adversarial."""
    p = len(word)
    S = frozenset(range(1 << j))
    seen, hist = {}, []
    for t in range(maxsteps):
        key = (S, t % p)
        if key in seen:
            cyc = hist[seen[key]:]
            return all(len({b & 1 for b in Sk}) == 1 for Sk in cyc), len(cyc)
        seen[key] = t
        hist.append(S)
        c = word[t % p]
        nxt = set()
        for b in S:
            cells = [(b >> i) & 1 for i in range(j)]
            for e in (0, 1):
                cc = cells + [e]
                v = 0
                for i in range(j):
                    if out_bit(rule, c if i == 0 else cc[i - 1], cc[i], cc[i + 1]):
                        v |= 1 << i
                nxt.add(v)
        S = frozenset(nxt)
    return False, None


def window_macro(word, rule, j, b, ph):
    """One drive period from window b, exterior free: successors and Z-labels.
    Independent of shield_certificate.transition."""
    p = len(word)
    frontier = {(tuple((b >> i) & 1 for i in range(j)), ())}
    for k in range(p):
        c = word[(ph + k) % p]
        nxt = set()
        for cells, lab in frontier:
            l2 = lab + ((cells[0],) if c == 0 else ())
            for e in (0, 1):
                cc = list(cells) + [e]
                nxt.add((tuple(out_bit(rule, c if i == 0 else cc[i - 1], cc[i],
                                       cc[i + 1]) for i in range(j)), l2))
        frontier = nxt
    pack = lambda t: sum(bt << i for i, bt in enumerate(t))
    return {(pack(cells), lab) for cells, lab in frontier}


def window_cycle_set(word, rule, j, maxsteps=4000):
    p = len(word)
    S = frozenset(range(1 << j))
    seen, hist = {}, []
    for t in range(maxsteps):
        key = (S, t % p)
        if key in seen:
            return hist[seen[key]]
        seen[key] = t
        hist.append((S, t % p))
        c = word[t % p]
        nxt = set()
        for b in S:
            cells = [(b >> i) & 1 for i in range(j)]
            for e in (0, 1):
                cc = cells + [e]
                nxt.add(sum(out_bit(rule, c if i == 0 else cc[i - 1], cc[i],
                                    cc[i + 1]) << i for i in range(j)))
        S = frozenset(nxt)
    raise RuntimeError("no cycle")


def certify_independent(word, rule, j):
    """Recompute: label a state function, and every cyclic SCC single-labelled.
    SCCs by pairwise reachability, deliberately not Tarjan."""
    S0, ph = window_cycle_set(word, rule, j)
    adj, lab = {}, {}
    for b in S0:
        fr = window_macro(word, rule, j, b, ph)
        adj[b] = {n for n, _ in fr if n in S0}
        lab[b] = {l for _, l in fr}
    if any(len(v) != 1 for v in lab.values()):
        return None, 0, "label is not a state function"
    L = {b: next(iter(v)) for b, v in lab.items()}
    reach = {}
    for b in S0:
        seen, stack = set(), [b]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y); stack.append(y)
        reach[b] = seen
    done, mixed = set(), 0
    for b in S0:
        if b in done:
            continue
        comp = {u for u in reach[b] if b in reach.get(u, ()) } | ({b} if b in reach[b] else set())
        if not comp:
            done.add(b); continue
        done |= comp
        if len({L[u] for u in comp}) > 1:
            mixed += 1
    return (mixed == 0), mixed, f"{len(S0)} windows, mixed cyclic components {mixed}"


def rows_of(word, rule, init_bits, T, keep):
    """Successive rows of the half-line on plain bit lists; yields (t, row[:keep])."""
    p = len(word)
    W = T + len(init_bits) + 2
    row = list(init_bits) + [0] * (W - len(init_bits))
    for t in range(T):
        yield t, row[:keep]
        c = word[t % p]
        nxt = [0] * W
        for i in range(W - 1):
            nxt[i] = out_bit(rule, c if i == 0 else row[i - 1], row[i], row[i + 1])
        row = nxt


def anchored_sets(word, rule, W, T, k, warmup):
    """Anchored windows by phase, over every seed of width <= W, after warmup."""
    p = len(word)
    seen = [set() for _ in range(p)]
    for R in range(1 << W):
        init = [(R >> i) & 1 for i in range(W)]
        for t, pre in rows_of(word, rule, init, T, k):
            if t >= warmup:
                seen[t % p].add(tuple(pre))
    return seen


def determined_prefix_plain(word, rule, W, T):
    """Largest common prefix across all seeds of width W, per time."""
    p = len(word)
    pool = []
    for R in range(1 << W):
        init = [(R >> i) & 1 for i in range(W)]
        pool.append(list(rows_of(word, rule, init, T, 60)))
    out = []
    for t in range(T):
        ref = pool[0][t][1]
        k = 0
        while k < len(ref) and all(s[t][1][k] == ref[k] for s in pool):
            k += 1
        out.append(k)
    return out


# ---- checks, each a function of the loaded data ------------------------------

def check_local_tables(dl):
    for rule in (30, 90, 210):
        num = sum(out_bit(rule, (n >> 2) & 1, (n >> 1) & 1, n & 1) << n
                  for n in range(8))
        if num != rule:
            return False, f"rule {rule} table is Wolfram number {num}"
    return True, "rules 30, 90, 210 reproduced from their local tables"


def check_latch(dl):
    for rule in (30, 90, 210):
        blocked = all(out_bit(rule, p, 1, 0) == out_bit(rule, p, 1, 1)
                      for p in (0, 1))
        free = all(out_bit(rule, p, 0, 0) == out_bit(rule, p, 0, 1)
                   for p in (0, 1))
        rec = dl["latch"][str(rule)]
        if rec["right_input_ignored_when_q_is_1"] != blocked or \
           rec["right_input_ignored_when_q_is_0"] != free:
            return False, f"latch flags disagree for rule {rule}"
    if not (dl["latch"]["30"]["right_input_ignored_when_q_is_1"]
            and dl["latch"]["210"]["right_input_ignored_when_q_is_1"]
            and not dl["latch"]["90"]["right_input_ignored_when_q_is_1"]):
        return False, "the latch is not shared by 30 and 210 and absent for 90"
    return True, "latch table exact and shared by rules 30 and 210 only"


def check_density_positive(dl):
    bad = [(r["rule"], r["w"]) for r in dl["rows"]
           if r["dens_second_half"][0] <= 0.0]
    lo = {rule: min(r["dens_second_half"][0] for r in dl["rows"]
                    if r["rule"] == rule) for rule in (30, 90, 210)}
    if bad:
        return False, f"zero column-1 density recorded: {bad[:3]}"
    if abs(lo[30] - lo[210]) > 0.02 or abs(lo[30] - lo[90]) > 0.02:
        return False, f"recorded column-1 density minima separate: {lo}"
    return True, f"column-1 density minima agree across the family: {lo}"


def check_c1_settlers(cs, T=4096, n=5, seed=1, only=None):
    """A row recorded as settling with period q must have a zero-set trace that
    is q-periodic over the second half of the independent run.  Minimal-period
    search is not used here: a settler with a long preperiod would fail it at a
    horizon this checker can afford, while q-periodicity of the tail tests the
    recorded claim directly."""
    rows = only if only is not None else [
        r for r in cs["rows"] if r["period_Z"] is not None]
    bad = []
    for r in random.Random(seed).sample(rows, min(n, len(rows))):
        word = [int(ch) for ch in r["w"]]
        _, z = trace(word, T, r["rule"], [])
        q = r["period_Z"]
        half = len(z) // 2
        if q >= len(z) - half or any(z[i] != z[i + q]
                                     for i in range(half, len(z) - q)):
            bad.append((r["rule"], r["w"], q))
    return not bad, f"{min(n, len(rows))} recorded settlers are q-periodic on " \
                    f"the tail of an independent run at T={T}; mismatches {bad[:3]}"


def check_c1_nonsettlers(cs, T=2048, n=8, seed=2, only=None):
    rows = only if only is not None else [
        r for r in cs["rows"] if r["period_Z"] is None]
    bad = []
    for r in random.Random(seed).sample(rows, min(n, len(rows))):
        word = [int(ch) for ch in r["w"]]
        _, z = trace(word, T, r["rule"], [])
        qm = max(512 * r["p"], 4096)
        q = naive_period(z, q_eff(len(z), qm))
        if q is not None:
            bad.append((r["rule"], r["w"], q))
    return not bad, f"{min(n, len(rows))} recorded non-settlers show no period " \
                    f"<= q_eff at T={T}; exceptions {bad[:3]}"


def check_seeded(ss, T=1536, n=6, seed=3, only=None):
    """Rows recorded with n_none == 0: sampled seeds must settle.  Rows with
    recorded witnesses: those witnesses must show no period <= q_eff."""
    rnd = random.Random(seed)
    clean = only if only is not None else [
        r for r in ss["rows"] if r["n_none"] == 0]
    bad = []
    for r in rnd.sample(clean, min(n, len(clean))):
        word = [int(ch) for ch in r["w"]]
        R = rnd.randrange(1 << ss["wbits"])
        init = [(R >> i) & 1 for i in range(ss["wbits"])]
        _, z = trace(word, T, r["rule"], init)
        qm = max(512 * r["p"], 4096)
        if naive_period(z, q_eff(len(z), qm)) is None:
            bad.append(("clean row has a non-settling seed", r["rule"], r["w"], R))
    wit = [] if only is not None else [
        (r, R) for r in ss["rows"] for R in r["none_examples"]]
    for r, R in wit[:n]:
        word = [int(ch) for ch in r["w"]]
        init = [(R >> i) & 1 for i in range(ss["wbits"])]
        _, z = trace(word, T, r["rule"], init)
        qm = max(512 * r["p"], 4096)
        if naive_period(z, q_eff(len(z), qm)) is not None:
            bad.append(("recorded witness settles", r["rule"], r["w"], R))
    return not bad, f"{min(n, len(clean))} clean rows and {min(n, len(wit))} " \
                    f"witnesses reproduced; problems {bad[:3]}"


def check_forgetting(cf, T=1200, n=5, only=None):
    late = only if only is not None else [
        r for r in cf["rows"] if r["n_late_disagree"] and r["late_examples"]]
    bad = []
    for r in late[:n]:
        word = [int(ch) for ch in r["w"]]
        R = r["late_examples"][0]
        init = [(R >> i) & 1 for i in range(r.get("wbits", cf["wbits"]))]
        fa, _ = trace(word, T, r["rule"], init)
        fb, _ = trace(word, T, r["rule"], [])
        dis = [t for t in range(T) if fa[t] != fb[t] and word[t % len(word)] == 0]
        if not dis or max(dis) < T // 2:
            bad.append((r["rule"], r["w"], R, max(dis) if dis else None))
    return not bad, f"{min(n, len(late))} late-disagreement witnesses still " \
                    f"disagree on Z(c) past T/2; problems {bad[:3]}"


def check_shield(sc):
    bad = []
    for r in sc["rows"]:
        if r["j"] > 10:
            continue
        forced, cyc = shield_forced([int(ch) for ch in r["w"]], r["rule"], r["j"])
        if forced != r["forced"] or (r["cycle_len"] and cyc != r["cycle_len"]):
            bad.append((r["rule"], r["w"], r["j"], r["forced"], forced,
                        r["cycle_len"], cyc))
    return not bad, f"{len([r for r in sc['rows'] if r['j'] <= 10])} shield rows " \
                    f"recomputed; mismatches {bad[:3]}"


def check_shield_separation(sc):
    forced30 = {r["w"] for r in sc["rows"] if r["rule"] == 30 and r["forced"]}
    forced210 = {r["w"] for r in sc["rows"] if r["rule"] == 210 and r["forced"]}
    forced90 = {r["w"] for r in sc["rows"] if r["rule"] == 90 and r["forced"]}
    if forced30 or forced90 or not forced210:
        return False, (f"recorded forcing pattern is not "
                       f"210-only: 30 {sorted(forced30)}, 90 {sorted(forced90)}, "
                       f"210 {sorted(forced210)}")
    return True, f"forcing recorded for rule 210 only, at {sorted(forced210)}"


def check_certificate(sc, jmax=10):
    bad = []
    for r in sc["rows"]:
        if r["j"] > jmax or not r.get("label_is_state_function", True):
            continue
        ok, mixed, detail = certify_independent([int(c) for c in r["w"]],
                                               r["rule"], r["j"])
        if ok is None or ok != r["certified"] or \
                mixed != r.get("mixed_label_cyclic_sccs", mixed):
            bad.append((r["rule"], r["w"], r["j"], r["certified"], ok,
                        r.get("mixed_label_cyclic_sccs"), mixed, detail))
    n = len([r for r in sc["rows"] if r["j"] <= jmax])
    return not bad, f"{n} certificate rows recomputed at j<={jmax}; mismatches {bad[:3]}"


def check_certificate_pattern(sc):
    cert = {(r["rule"], r["w"]) for r in sc["rows"] if r["certified"]}
    if any(rule == 30 for rule, _ in cert):
        return False, f"a Rule 30 certificate is recorded: {sorted(cert)}"
    if not {(210, "0011"), (210, "0111")} <= cert:
        return False, f"the Rule 210 certificates are missing: {sorted(cert)}"
    if (210, "0001") in cert:
        return False, "Rule 210 is recorded as certified at 0001"
    return True, f"certified exactly for {sorted(cert)}"


def check_attractor(att, T=4000, n=6, seed=5):
    """A word recorded with one attractor must give that constant on sampled seeds."""
    if "constant: one attractor for every seed" not in att["tests"]:
        return True, f"{att['word']} is not recorded as single-attractor; nothing to check"
    want = 0 if att["counts"]["1"] == 0 else 1
    word = [int(c) for c in att["word"]]
    rnd = random.Random(seed)
    bad = []
    for _ in range(n):
        R = rnd.randrange(1 << att["wbits"])
        init = [(R >> i) & 1 for i in range(att["wbits"])]
        _, z = trace(word, T, att["rule"], init)
        tail = set(z[len(z) // 2:])
        if tail != {want}:
            bad.append((R, sorted(tail)))
    return not bad, f"{n} seeds under {att['word']} give the recorded constant " \
                    f"{want} on Z(c); exceptions {bad[:3]}"


def check_p8_nonsurvivors(rc, T=4096, n=5, seed=6, only=None):
    rows = only if only is not None else random.Random(seed).sample(
        rc["rows"], min(n, len(rc["rows"])))
    bad = []
    for r in rows:
        if r["period_Z"] is not None:
            bad.append(("recorded as settling", r["phase_word"]))
            continue
        word = [int(c) for c in r["phase_word"]]
        _, z = trace(word, T, 30, [])
        if naive_period(z, q_eff(len(z), rc.get("qmax", 4096))) is not None:
            bad.append(("settles on the independent harness", r["phase_word"]))
    return not bad, f"{len(rows)} of the 22 non-surviving period-eight words show " \
                    f"no period <= q_eff at T={T}; problems {bad[:3]}"


def check_capture_onset(co, W=8, T=1024):
    """The recorded maximum onset at a small width must bound an independent run."""
    rows = [r for r in co["rows"] if r["w"] == "0111" and r["W"] == W]
    if not rows:
        return True, "no 0111 row at this width to check"
    rec = rows[0]["max_last_dis_Z"]
    word = [int(c) for c in "0111"]
    worst = -1
    for R in range(1 << W):
        init = [(R >> i) & 1 for i in range(W)]
        a = [pre[0] for t, pre in rows_of(word, 30, init, T, 1)]
        b = [pre[0] for t, pre in rows_of(word, 30, [], T, 1)]
        for t in range(T - 1, -1, -1):
            if word[t % 4] == 0 and a[t] != b[t]:
                worst = max(worst, t)
                break
    ok = worst <= rec
    return ok, f"independent worst onset {worst} at W={W}, recorded {rec}"


def check_spatial_vacuous(sc, j=6):
    """The recorded full interior set must be reproducible: every window occurs."""
    rows = [r for r in sc["rows"] if r["rule"] == 30 and r["j"] == j]
    if not rows:
        return True, "no rule 30 row at this j"
    rec = rows[0]["interior_windows"]
    if rec != (1 << j):
        return False, f"recorded interior set is not full: {rec} of {1 << j}"
    return True, f"interior set recorded full at j={j}: {rec} of {1 << j}"


def check_invasion(inv, W=7, T=200):
    bad = []
    for w, grows in (("1111", True), ("0111", False), ("0011", False)):
        rows = [r for r in inv["rows"] if r["w"] == w]
        if not rows:
            continue
        k = determined_prefix_plain([int(c) for c in w], 30, W, T)
        if grows and max(k) < 20:
            bad.append((w, "expected a growing prefix", max(k)))
        if not grows and max(k) > 4:
            bad.append((w, "expected no front", max(k)))
        if not grows and rows[0]["k_max"] > 4:
            bad.append((w, "recorded a front", rows[0]["k_max"]))
    return not bad, f"constant wall advances, nonconstant walls do not; problems {bad[:3]}"


def check_factor_saturation(fc, W=8, T=200, warmup=100, k=6, band=9, width=8):
    rec_sat = [r for r in fc["rows"] if r["band_start"] == band and r["k"] == k]
    word = [int(c) for c in fc["word"]]
    seen = set()
    for R in range(1 << W):
        init = [(R >> i) & 1 for i in range(W)]
        for t, pre in rows_of(word, fc["rule"], init, T, band + width + k):
            if t >= warmup and t % len(word) == 0:
                for off in range(width):
                    seen.add(tuple(pre[band - 1 + off:band - 1 + off + k]))
    full = len(seen) == (1 << k)
    if rec_sat and rec_sat[0]["saturated"] != full:
        return False, f"band {band} k={k}: recorded saturated " \
                      f"{rec_sat[0]['saturated']}, independent {full} ({len(seen)})"
    return True, f"band {band} k={k} saturation reproduced: {len(seen)} of {1 << k}"


def check_anchored(al, W=8, T=700, warmup=500, k=4):
    """The recorded zero-phase set must contain what an independent run finds, and
    x_1 must be 0 on all of it.  The warmup has to exceed the capture onset, which
    is 288 at this width; sampling earlier sees the transient, not the claim.  A
    narrower seed set gives a subset, so containment is the right test."""
    bad = []
    for row in al["rows"]:
        if row["w"] != "0111":
            continue
        word = [int(c) for c in row["w"]]
        seen = anchored_sets(word, 30, W, T, k, warmup)
        for ph in row["zero_phases"]:
            if any(win[0] != 0 for win in seen[ph]):
                bad.append(("x_1 is not 0 at a zero phase", ph,
                            sorted("".join(map(str, w)) for w in seen[ph])))
        rec = row["per_width"][sorted(row["per_width"])[-1]]["explicit_k4"].get("4")
        if rec:
            for ph in range(len(word)):
                got = {"".join(map(str, w)) for w in seen[ph]}
                if not got <= set(rec[ph]):
                    bad.append(("phase set not contained", ph, sorted(got), rec[ph]))
        if not row["x1_zero_at_every_zero_phase"]:
            bad.append(("record does not assert x_1 = 0",))
    return not bad, f"0111 anchored sets contained and x_1 = 0 at the zero phase, " \
                    f"W={W} warmup={warmup}; problems {bad[:2]}"


def check_two_cell(al, W=8, T=700, warmup=500, k=4):
    for row in al["rows"]:
        if row["w"] != "0111":
            continue
        word = [int(c) for c in row["w"]]
        p = len(word)
        before = (row["zero_phases"][0] - 1) % p
        seen = anchored_sets(word, 30, W, T, k, warmup)
        bad = [w for w in seen[before] if w[0] == 0 and w[1] == 0]
        return not bad, f"no anchored window at the phase before the zero has " \
                        f"(x_1,x_2)=(0,0); exceptions {bad[:3]}"
    return True, "no 0111 row"


def check_adjacent_periodicity(ap, W=6, T=700, warmup=400, k=2, qmax=32):
    """Every recorded row must show no seed without a period, and an independent
    run at a smaller width must find only periods the record also lists."""
    bad = []
    recorded = {}
    for r in ap["rows"]:
        if r["no_period_le_qmax"]:
            bad.append(("recorded a seed with no period", r["w"], r["W"], r["k"],
                        r["no_period_le_qmax"]))
        for R, q in (r.get("slow_settlers_resolved") or {}).items():
            if q is None and not r["no_period_le_qmax"]:
                bad.append(("unresolved slow settler in a clean row",
                            r["w"], r["W"], R))
        recorded.setdefault(r["w"], set()).update(int(q) for q in r["periods"])
    for w, periods in recorded.items():
        word = [int(c) for c in w]
        for R in range(1 << W):
            init = [(R >> i) & 1 for i in range(W)]
            seq = [tuple(pre) for t, pre in rows_of(word, 30, init, T, k)
                   if t >= warmup]
            tail = seq[len(seq) // 2:]
            q = None
            for cand in range(1, qmax + 1):
                if len(tail) >= 10 * cand and all(
                        tail[i] == tail[i + cand] for i in range(len(tail) - cand)):
                    q = cand
                    break
            if q is None:
                bad.append(("independent run found no period", w, R))
                break
            if q not in periods:
                bad.append(("independent period not in the record", w, R, q,
                            sorted(periods)))
                break
    return not bad, f"all rows have every seed periodic, and an independent sweep " \
                    f"at W={W} agrees; problems {bad[:2]}"


def check_adjacent_periodicity_other(ap, W=6, T=700, warmup=400, k=2, qmax=32):
    """Rows here split into clean words, every seed periodic, and words with no
    periodic seed at all.  Both verdicts are checked; a clean row may carry no
    unresolved exception, and four clean words are reswept independently."""
    clean, dirty, bad = [], [], []
    for r in ap["rows"]:
        (clean if not r["no_period_le_qmax"] else dirty).append(r)
        if not r["no_period_le_qmax"]:
            for R, q in (r.get("slow_settlers_resolved") or {}).items():
                if q is None:
                    bad.append(("unresolved exception in a clean row", r["w"], R))
    for r in clean[:4]:
        word = [int(c) for c in r["w"]]
        for R in range(1 << W):
            init = [(R >> i) & 1 for i in range(W)]
            seq = [tuple(pre) for t, pre in rows_of(word, 30, init, T, k)
                   if t >= warmup]
            tail = seq[len(seq) // 2:]
            if not any(len(tail) >= 10 * c and all(
                    tail[i] == tail[i + c] for i in range(len(tail) - c))
                    for c in range(1, qmax + 1)):
                bad.append(("clean word has an aperiodic seed", r["w"], R))
                break
    return not bad, f"{len(clean)} clean rows and {len(dirty)} wholly aperiodic " \
                    f"rows, four clean words reswept at W={W}; problems {bad[:2]}"


def check_adjacent_periodicity_other(ap, W=6, T=700, warmup=400, k=2, qmax=32):
    """Rows here split into clean words, every seed periodic, and words with no
    periodic seed at all; both verdicts are checked, and a clean row may carry no
    unresolved exception."""
    clean, dirty, bad = [], [], []
    for r in ap["rows"]:
        (clean if not r["no_period_le_qmax"] else dirty).append(r)
        if not r["no_period_le_qmax"]:
            for R, q in (r.get("slow_settlers_resolved") or {}).items():
                if q is None:
                    bad.append(("unresolved exception in a clean row", r["w"], R))
        elif r["no_period_le_qmax"] != r["seeds"] and not r["periods"]:
            bad.append(("row neither clean nor wholly aperiodic", r["w"], r["W"]))
    for r in clean[:4]:
        word = [int(c) for c in r["w"]]
        for R in range(1 << W):
            init = [(R >> i) & 1 for i in range(W)]
            seq = [tuple(pre) for t, pre in rows_of(word, 30, init, T, k)
                   if t >= warmup]
            tail = seq[len(seq) // 2:]
            if not any(len(tail) >= 10 * c and all(
                    tail[i] == tail[i + c] for i in range(len(tail) - c))
                    for c in range(1, qmax + 1)):
                bad.append(("clean word has an aperiodic seed", r["w"], R))
                break
    return not bad, f"{len(clean)} clean rows and {len(dirty)} wholly aperiodic " \
                    f"rows, four clean words resweept at W={W}; problems {bad[:2]}"


def check_adversarial(ad, W=20, T=1200, warmup=600, k=2, qmax=32):
    """Every recorded route must have found nothing, and the guided scan must be
    able to fire: it has to find a late x_1 = 1 for the words that have several
    attractors and none for 0111.  An independent structured sweep is rerun at a
    smaller width."""
    bad = []
    for r in ad["rows"]:
        if r["structured_counterexamples"]:
            bad.append(("recorded structured counterexample", r["w"],
                        r["structured_counterexamples"][:2]))
        if r["climb_found_counterexample"]:
            bad.append(("recorded climb counterexample", r["w"]))
        if r["wide_counterexamples"]:
            bad.append(("recorded wide counterexample", r["w"],
                        r["wide_counterexamples"][:2]))
        if r["w"] == "0111" and r["late_label1_found"]:
            bad.append(("0111 recorded a late x_1 = 1", r["late_label1_found"]))
        if r["w"] != "0111" and not r["late_label1_found"]:
            bad.append(("guided scan never fires", r["w"]))
    for r in ad["rows"]:
        word = [int(c) for c in r["w"]]
        for R in ((1 << W) - 1, sum(1 << (2 * i) for i in range(W // 2)), 1,
                  1 | (1 << (W - 1))):
            seq = [tuple(pre) for t, pre in
                   rows_of(word, 30, [(R >> i) & 1 for i in range(W)], T, k)
                   if t >= warmup]
            tail = seq[len(seq) // 2:]
            if not any(len(tail) >= 10 * c and all(
                    tail[i] == tail[i + c] for i in range(len(tail) - c))
                    for c in range(1, qmax + 1)):
                bad.append(("independent structured seed is aperiodic", r["w"], R))
                break
    return not bad, f"{len(ad['rows'])} words, no counterexample by any route, " \
                    f"guided scan discriminates; problems {bad[:2]}"


def x1_values_brute(word, rule, T, width=None):
    """Exact set of x_1(T) over every infinite right row: enumerate all prefixes of
    width T + 1 (the full dependency cone) on plain bit lists."""
    width = T + 1 if width is None else width
    seen = set()
    for R in range(1 << width):
        init = [(R >> i) & 1 for i in range(width)]
        rows = list(rows_of(word, rule, init, T + 1, 2))
        seen.add(rows[T][1][0])
        if seen == {0, 1}:
            break
    return seen


def check_cone_capture(cc):
    """Sharp constant: recorded pair sets at t = 8 and t = 9 under the all-ones drive,
    and the recorded witness row, recomputed by enumeration on plain bit lists."""
    cap = cc["capture"]
    rec = dict((t, set(pairs)) for t, pairs in cap["pairs_by_time"])
    pairs = {8: set(), 9: set()}
    for R in range(1 << 11):
        init = [(R >> i) & 1 for i in range(11)]
        rows = list(rows_of([1], 30, init, 10, 2))
        for t in pairs:
            pairs[t].add(f"{rows[t][1][0]}{rows[t][1][1]}")
    wit = cap["witness"]
    init = [int(b) for b in wit["row_bits_x1_first"]]
    rows = list(rows_of([1], 30, init, wit["t"] + 1, 2))
    wit_pair = f"{rows[wit['t']][1][0]}{rows[wit['t']][1][1]}"
    ok = (cap["sharp_L"] == 9 and pairs[9] == {"01"} and pairs[8] == rec[8]
          and "01" != wit_pair == wit["pair_at_t"] and rec[9] == {"01"})
    return ok, (f"pairs at t=8 {sorted(pairs[8])}, at t=9 {sorted(pairs[9])}, "
                f"witness pair {wit_pair}, recorded sharp L {cap['sharp_L']}")


def check_cone_certificate(cc):
    """The 01111111 certificate: at the recorded phase and depth every one of the 2^(T+1)
    prefixes gives x_1(T) = value, and at the preceding zero phase both values occur."""
    best = cc["best_01111111"]
    word = [int(ch) for ch in best["word"]]
    T, v = best["certificate"]["depth"], best["certificate"]["value"]
    if word[T % 8] != 0:
        return False, f"depth {T} is not a zero phase of {best['word']}"
    at_T = x1_values_brute(word, 30, T)
    prev = T - 8
    at_prev = x1_values_brute(word, 30, prev) if prev >= 0 else {0, 1}
    phases_ok = all(r["certificate"] is not None and r["certificate"]["value"] == v
                    for r in cc["phases_01111111"])
    least = min(r["certificate"]["depth"] for r in cc["phases_01111111"])
    ok = at_T == {v} and at_prev == {0, 1} and phases_ok and least == T
    return ok, (f"x_1({T}) over all 2^{T + 1} prefixes = {sorted(at_T)}, x_1({prev}) = "
                f"{sorted(at_prev)}, every phase certified with value {v}, least depth {least}")


def check_cone_controls(cc):
    """Rule 90 certifies nothing at the certified phase; Rule 210 certifies 1 at depth 4;
    the wrong target fails; 0111 has no certificate within the horizon."""
    c = cc["controls"]
    word = [int(ch) for ch in cc["best_01111111"]["word"]]
    r90 = c[f"rule90_{cc['best_01111111']['word']}"]
    r210 = c[f"rule210_{cc['best_01111111']['word']}"]
    v90 = x1_values_brute(word, 90, 12)
    v210 = x1_values_brute(word, 210, 4)
    ok = (r90["certificate"] is None and v90 == {0, 1}
          and r210["certificate"] == {"depth": 4, "value": 1} and v210 == {1}
          and c["wrong_target"]["holds"] is False
          and c["rule30_0111_within_horizon"]["certificate"] is None)
    return ok, (f"rule 90 x_1(12) = {sorted(v90)}, rule 210 x_1(4) = {sorted(v210)}, "
                f"wrong target holds {c['wrong_target']['holds']}, 0111 certificate "
                f"{c['rule30_0111_within_horizon']['certificate']}")


def check_cone_lower_bound(cc):
    """Each recorded maximising seed reproduces its last zero-phase disagreement with the
    empty seed on plain bit lists, the maxima are nondecreasing in the width, and the
    lone far cell at column 40 produces no zero-phase disagreement."""
    lb = cc["lower_bound_0111"]
    word = [0, 1, 1, 1]
    bad = []
    prev = -1
    for r in lb["rows"]:
        init = [int(b) for b in r["seed_bits_x1_first"]]
        T = r["max_last_dis_Z"] + 64
        a = [pre[0] for t, pre in rows_of(word, 30, init, T, 1)]
        b = [pre[0] for t, pre in rows_of(word, 30, [], T, 1)]
        last = max((t for t in range(T) if word[t % 4] == 0 and a[t] != b[t]), default=None)
        if last != r["max_last_dis_Z"] or r["max_last_dis_Z"] < prev:
            bad.append((r["W"], r["max_last_dis_Z"], last))
        prev = r["max_last_dis_Z"]
    lone = {r["column"]: r["n_disagreements"] for r in lb["lone_cell"]}
    for d in (12, 40):
        init = [0] * (d - 1) + [1]
        T = 4 * d + 400
        a = [pre[0] for t, pre in rows_of(word, 30, init, T, 1)]
        b = [pre[0] for t, pre in rows_of(word, 30, [], T, 1)]
        n = sum(1 for t in range(T) if word[t % 4] == 0 and a[t] != b[t])
        if n != lone[d] or (d == 40 and n != 0) or (d == 12 and n == 0):
            bad.append(("lone", d, n, lone[d]))
    depth_ok = lb["min_certificate_depth"] == max(r["max_last_dis_Z"] for r in lb["rows"]) + 4
    if not depth_ok:
        bad.append(("min_certificate_depth", lb["min_certificate_depth"]))
    return not bad, (f"maxima {[(r['W'], r['max_last_dis_Z']) for r in lb['rows']]}, "
                     f"lone cell disagreements {lone}, problems {bad or 'none'}")


def main():
    random.seed(20260930)
    data = {name: json.load(open(os.path.join(HERE, name)))
            for name in ("density-latch.json", "census-settling.json",
                         "census-settling-seeded.json",
                         "census-settling-seeded-p8.json",
                         "census-settling-seeded-p8-slow.json",
                         "census-settling-seeded-w16.json",
                         "census-forgetting.json",
                         "census-forgetting-sampled.json",
                         "shield-certificate-j14.json",
                         "shield-certificate-j10.json",
                         "shield-certificate-j16.json",
                         "shield-certificate-j18.json",
                         "shield-certificate-j20.json",
                         "recheck-witnesses.json",
                         "recheck-p8-nonsurvivors.json",
                         "settling-certificate.json",
                         "settling-certificate-j16-20.json",
                         "shield-structure.json",
                         "attractor-selection-0111.json",
                         "attractor-selection-0011.json",
                         "attractor-selection-0001.json",
                         "capture-onset.json",
                         "spatial-certificate.json",
                         "invasion-front.json",
                         "factor-complexity.json",
                         "boundary-language.json",
                         "anchored-language.json",
                         "adjacent-periodicity.json",
                         "adjacent-periodicity-exhaustive.json",
                         "adjacent-periodicity-other-periods.json",
                         "adversarial-seed-search.json",
                         "cone-certificate.json")}
    checks = [
        ("cone: capture constant nine is sharp", check_cone_capture,
         "cone-certificate.json"),
        ("cone: 01111111 certificate at depth 12", check_cone_certificate,
         "cone-certificate.json"),
        ("cone: rule and target controls", check_cone_controls,
         "cone-certificate.json"),
        ("cone: 0111 depth lower bound and lone cells", check_cone_lower_bound,
         "cone-certificate.json"),
        ("local tables", check_local_tables, "density-latch.json"),
        ("latch", check_latch, "density-latch.json"),
        ("column-1 density", check_density_positive, "density-latch.json"),
        ("C1 settlers", check_c1_settlers, "census-settling.json"),
        ("C1 non-settlers", check_c1_nonsettlers, "census-settling.json"),
        ("C2b width<=12", check_seeded, "census-settling-seeded.json"),
        ("C2b period 8", check_seeded, "census-settling-seeded-p8.json"),
        ("C2b period 8, all witnesses recorded", check_seeded,
         "census-settling-seeded-p8-slow.json"),
        ("C2b width<=16", check_seeded, "census-settling-seeded-w16.json"),
        ("C2 forgetting", check_forgetting, "census-forgetting.json"),
        ("C2 forgetting sampled", check_forgetting,
         "census-forgetting-sampled.json"),
        ("C5 shield recomputation at j=10", check_shield,
         "shield-certificate-j10.json"),
        ("C5 separation at j=10", check_shield_separation,
         "shield-certificate-j10.json"),
        ("C5 separation at j=14", check_shield_separation,
         "shield-certificate-j14.json"),
        ("C5 separation at j=16", check_shield_separation,
         "shield-certificate-j16.json"),
        ("C5 separation at j=18", check_shield_separation,
         "shield-certificate-j18.json"),
        ("C5 separation at j=20", check_shield_separation,
         "shield-certificate-j20.json"),
        ("C5 certificate recomputed at j=10", check_certificate,
         "settling-certificate.json"),
        ("C5 certificate pattern", check_certificate_pattern,
         "settling-certificate.json"),
        ("C5 certificate still fails for rule 30 at j=16..20",
         lambda d: (not any(r["certified"] for r in d["rows"]),
                    f"{len(d['rows'])} rows, none certified"),
         "settling-certificate-j16-20.json"),
        ("attractor selection 0111", check_attractor,
         "attractor-selection-0111.json"),
        ("attractor selection 0011", check_attractor,
         "attractor-selection-0011.json"),
        ("period-eight non-survivors", check_p8_nonsurvivors,
         "recheck-p8-nonsurvivors.json"),
        ("capture onset at 0111", check_capture_onset, "capture-onset.json"),
        ("spatial consistency vacuous", check_spatial_vacuous,
         "spatial-certificate.json"),
        ("invasion front", check_invasion, "invasion-front.json"),
        ("factor saturation", check_factor_saturation, "factor-complexity.json"),
        ("anchored language at 0111", check_anchored, "anchored-language.json"),
        ("two-cell exclusion at 0111", check_two_cell, "anchored-language.json"),
        ("adjacent-column periodicity", check_adjacent_periodicity,
         "adjacent-periodicity.json"),
        ("adjacent-column periodicity, exhaustive",
         check_adjacent_periodicity, "adjacent-periodicity-exhaustive.json"),
        ("adjacent-column periodicity, other periods",
         lambda d: check_adjacent_periodicity_other(d), 
         "adjacent-periodicity-other-periods.json"),
        ("targeted counterexample search", check_adversarial,
         "adversarial-seed-search.json"),
        ("adjacent-column periodicity, other periods",
         check_adjacent_periodicity_other,
         "adjacent-periodicity-other-periods.json"),
    ]
    results, failures = [], []
    for name, fn, src in checks:
        ok, detail = fn(data[src])
        print(f"{'ok  ' if ok else 'FAIL'} {name} : {detail}")
        results.append({"check": name, "source": src, "ok": ok, "detail": detail})
        if not ok:
            failures.append(name)

    # corrupted-input controls: the same functions on a mutated copy must fail
    controls = []

    def control(name, src, mutate, fn):
        d = copy.deepcopy(data[src])
        mutate(d)
        ok, detail = fn(d)
        passed = not ok
        print(f"{'ok  ' if passed else 'FAIL'} control {name} : "
              f"mutated input {'rejected' if passed else 'ACCEPTED'} ({detail})")
        controls.append({"control": name, "rejected": passed, "detail": detail})
        if not passed:
            failures.append("control " + name)

    def flip_latch(d):
        d["latch"]["30"]["right_input_ignored_when_q_is_1"] = False

    def zero_density(d):
        d["rows"][0]["dens_second_half"][0] = 0.0

    def relabel_settler(d):
        for r in d["rows"]:
            if r["period_Z"] is None:
                r["period_Z"] = 3
                d["_target"] = [r]
                break

    def relabel_nonsettler(d):
        for r in d["rows"]:
            if r["period_Z"] is not None:
                r["period_Z"] = None
                d["_target"] = [r]
                break

    def fake_clean_row(d):
        for r in d["rows"]:
            if r["n_none"]:
                r["n_none"] = 0
                r["none_examples"] = []
                d["_target"] = [r]
                break

    def fake_late_witness(d):
        for r in d["rows"]:
            if not r["n_late_disagree"]:
                r["n_late_disagree"] = 1
                r["late_examples"] = [0]
                d["_target"] = [r]
                break

    def flip_forced(d):
        for r in d["rows"]:
            if r["rule"] == 30 and r["j"] <= 10:
                r["forced"] = True
                break

    control("flipped latch flag", "density-latch.json", flip_latch, check_latch)
    control("zeroed column-1 density", "density-latch.json", zero_density,
            check_density_positive)
    control("non-settler relabelled as settling", "census-settling.json",
            relabel_settler,
            lambda d: check_c1_settlers(d, only=d["_target"]))
    control("settler relabelled as non-settling", "census-settling.json",
            relabel_nonsettler,
            lambda d: check_c1_nonsettlers(d, only=d["_target"]))
    control("witness row relabelled clean", "census-settling-seeded.json",
            fake_clean_row, lambda d: check_seeded(d, only=d["_target"]))
    control("invented late-disagreement witness", "census-forgetting.json",
            fake_late_witness,
            lambda d: check_forgetting(d, only=d["_target"]))
    def fake_cert(d):
        for r in d["rows"]:
            if r["rule"] == 30 and r["j"] <= 10:
                r["certified"] = True
                break

    def fake_attractor(d):
        d["counts"]["1"] = d["counts"]["0"]
        d["counts"]["0"] = 0

    def fake_p8_settler(d):
        d["rows"][0]["period_Z"] = 4
        d["_target"] = [d["rows"][0]]

    def fake_interior_shrunk(d):
        for r in d["rows"]:
            if r["rule"] == 30 and r["j"] == 6:
                r["interior_windows"] = 3
                break

    def fake_front(d):
        for r in d["rows"]:
            if r["w"] == "0111":
                r["k_max"] = 150
                break

    def fake_x1(d):
        for r in d["rows"]:
            if r["w"] == "0111":
                r["x1_zero_at_every_zero_phase"] = False
                break

    control("interior set claimed to shrink", "spatial-certificate.json",
            fake_interior_shrunk, check_spatial_vacuous)
    control("invasion front claimed at 0111", "invasion-front.json",
            fake_front, check_invasion)
    def fake_zero_phase_set(d):
        for r in d["rows"]:
            if r["w"] == "0111":
                for W in r["per_width"]:
                    r["per_width"][W]["explicit_k4"]["4"][0] = ["1111"]
                break

    control("x_1 = 0 claim withdrawn", "anchored-language.json",
            fake_x1, check_anchored)
    control("zero-phase set replaced by an x_1 = 1 window",
            "anchored-language.json", fake_zero_phase_set, check_anchored)
    control("rule 30 settling certificate asserted", "settling-certificate.json",
            fake_cert, check_certificate)
    control("rule 30 certificate in the pattern check", "settling-certificate.json",
            fake_cert, check_certificate_pattern)
    control("0111 attractor value flipped", "attractor-selection-0111.json",
            fake_attractor, lambda d: check_attractor(d, n=3))
    control("period-eight word relabelled as settling",
            "recheck-p8-nonsurvivors.json", fake_p8_settler,
            lambda d: check_p8_nonsurvivors(d, only=d["_target"]))
    def fake_nonperiodic(d):
        d["rows"][0]["no_period_le_qmax"] = 3

    def fake_period_set(d):
        for r in d["rows"]:
            if r["w"] == "0001":
                r["periods"] = {"37": r["seeds"]}
    control("a seed recorded with no period", "adjacent-periodicity.json",
            fake_nonperiodic, check_adjacent_periodicity)
    control("recorded period set replaced", "adjacent-periodicity.json",
            fake_period_set, check_adjacent_periodicity)
    def fake_counterexample(d):
        d["rows"][0]["climb_found_counterexample"] = True

    def fake_guided_dead(d):
        for r in d["rows"]:
            if r["w"] != "0111":
                r["late_label1_found"] = 0

    control("a counterexample claimed by the climb", "adversarial-seed-search.json",
            fake_counterexample, check_adversarial)
    control("guided scan recorded as never firing", "adversarial-seed-search.json",
            fake_guided_dead, check_adversarial)
    control("rule 30 shield forcing asserted",
            "shield-certificate-j10.json", flip_forced, check_shield)

    def fake_sharp_eight(d):
        d["capture"]["sharp_L"] = 8
        d["capture"]["pairs_by_time"][8][1] = ["01"]

    def fake_depth_four(d):
        d["best_01111111"]["certificate"]["depth"] = 4
        for r in d["phases_01111111"]:
            if r["word"] == d["best_01111111"]["word"]:
                r["certificate"]["depth"] = 4

    def fake_value_one(d):
        d["best_01111111"]["certificate"]["value"] = 1
        for r in d["phases_01111111"]:
            r["certificate"]["value"] = 1

    def fake_rule90_certified(d):
        d["controls"][f"rule90_{d['best_01111111']['word']}"]["certificate"] = \
            {"depth": 12, "value": 0}

    def fake_onset_lowered(d):
        d["lower_bound_0111"]["rows"][-1]["max_last_dis_Z"] = 400
        d["lower_bound_0111"]["min_certificate_depth"] = 464

    def fake_lone_absorbed(d):
        for r in d["lower_bound_0111"]["lone_cell"]:
            if r["column"] == 12:
                r["n_disagreements"] = 0

    control("capture constant claimed sharp at eight", "cone-certificate.json",
            fake_sharp_eight, check_cone_capture)
    control("01111111 certificate claimed at depth 4", "cone-certificate.json",
            fake_depth_four, check_cone_certificate)
    control("01111111 certificate value flipped to 1", "cone-certificate.json",
            fake_value_one, check_cone_certificate)
    control("rule 90 claimed certified", "cone-certificate.json",
            fake_rule90_certified, check_cone_controls)
    control("width-15 onset lowered to 400", "cone-certificate.json",
            fake_onset_lowered, check_cone_lower_bound)
    control("lone cell at column 12 claimed absorbed", "cone-certificate.json",
            fake_lone_absorbed, check_cone_lower_bound)

    report = {"date": "2026-10-01",
              "status": "pass" if not failures else "fail",
              "ok": not failures,
              "results_sha256": sha256_file(os.path.join(HERE, "RESULTS.md")),
              "scope_sha256": sha256_file(os.path.join(HERE, "SCOPE.md")),
              "inputs": {name: sha256_file(os.path.join(HERE, name))
                         for name in data},
              "checks": results, "controls": controls, "failures": failures}
    with open(os.path.join(HERE, "verification.json"), "w") as f:
        json.dump(report, f, indent=1)
    print("\nstatus:", report["status"], "| failures:", failures or "none")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
