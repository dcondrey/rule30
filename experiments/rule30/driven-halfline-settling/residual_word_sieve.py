"""Exact-cone sieve over the 168 residual words 1^a 0^b of the reset-mask families.

Pre-registration, written and committed before the run (2026-10-01; post hoc with
respect to this directory's original SCOPE.md, declared there).

POPULATION.  r30-reset-mask-periodic-word-families reduces the single cyclic
one-run/zero-run family to the 168 words 1^a 0^b with 1 <= a <= 8 and
1 <= b <= 21, period p = a + b <= 29.  Section 14 of RESULTS.md already covered
seven: (a, 1) for a = 3..8, and (2, 6) = 00000011.  It closed exactly one,
(7, 1) = 01111111.  The three period-four necklaces are members, (1, 3) = 0001,
(2, 2) = 0011, (3, 1) = 0111, so this sieve is not a statement about period four,
which is closed off for independent recorded reasons: several attractors at 0001
and 0011, and no certificate below depth 524 at 0111.

CLOSURE CRITERION.  Section 2's per-word exclusion needs only that for every finite
R the trace restricted to Z(c) is EVENTUALLY PERIODIC, with any period, not
necessarily the drive period p.  The census bears out that the weaker hypothesis is
the right one: at 001 the Z-sequence has period_Z = 14, that is period 7p = 21 in t,
not p.  So fix a multiple P = k p and a rotation w.  The word is CLOSED at (w, P)
when for every zero residue r of w modulo P there is some t = r (mod P), t <= K - 2,
at which the exact cone's set of x_1(t) values over all infinite right rows is a
singleton {v_r}.  The shift lemma applies at period P because c is P-periodic, so
each residue is then pinned to v_r at every later t = r (mod P), for every row; Z is
eventually P-periodic for every finite seed; the phase lemma carries it to every
phase; and section 2 excludes the word.

Certifying one residue is not enough when there is more than one zero residue mod P.
cone_certificate.py's single_depth reports the first single-valued zero phase, which
coincides with this criterion only when b = 1 and k = 1.

ONLY ONE OUTCOME IS A STATEMENT ABOUT A WORD.
  CLOSED                 a (rotation, P, {residue: (depth, value)}) certificate,
                         checked against direct simulation before it is reported.
                         This excludes the word as an eventual centre column.
  NO_PERIODIC_P          stage 1: the empty seed's Z is not residue-constant at any
                         P = k p <= maxP within T1.
  NO_UNIFORM_CERT        stage 2: two finite seeds have different eventual values on
                         one residue, so no cone certificate exists at any depth.
  UNDECIDED_AT_K         the cone found nothing within horizon K - 2.
  INFEASIBLE_AT_K        the word needs a horizon past the ceiling.

THE FOUR NEGATIVE VERDICTS BOUND THE TECHNIQUE, NOT THE WORDS.  The cone proves a
UNIFORM statement, one value of x_1 across every infinite right row.  Section 2 needs
strictly less: that each finite R's trace is eventually periodic, with no period or
value shared between different R.  So a multi-attractor word can still be excluded by
section 2 while admitting no cone certificate at all, and NO_UNIFORM_CERT leaves the
word's status open rather than settling it.  The technique's reach is exactly the
uniform-response subfamily, which is why 01111111 closed.

UNDECIDED IS NOT SURVIVAL EITHER.  At 0111 every one of the 2^12 seeds of width <= 12
has a Z-trace eventually constant 0 and all 2^16 seeds of width <= 16 settle with
period 1, yet no single-depth certificate exists below depth 524.  No count of
negative verdicts may be reported as a count of surviving words.

STAGE 1 IS SOUND AS A FULL EXCLUSION despite testing one rotation.  By the phase
lemma an empty-seed non-settling run at one phase exhibits a finite non-settling seed
at every other phase, and a cone certificate at any rotation would force every finite
seed to settle at that phase.  So failing stage 1 at the 1^a 0^b rotation rules out a
certificate at every rotation.

KILL CONDITIONS.  Any disagreement with the recorded p <= 8 census; any CLOSED
verdict whose certificate fails direct simulation; failure of any stage-0 control.

CONTROLS (stage 0, all must reproduce).
  01111111 closes at depth 12 on rotation 11110111, value 0.
  00000011 is uncertified within horizon 26 (K = 28) at every rotation and P <= 24.
  Rule 90 at 11110111 certifies nothing.
  0111's empty seed is eventually constant 0 on its zero residue.
  001 is eventually periodic at P = 21 and not at P = 3, matching period_Z = 14.

CEILING.  reach() materialises 2^K booleans and their nonzero indices, so K is capped
near 28.  A certificate at period P needs horizon K - 2 >= P, so words of large
period, and small-period words needing a large multiple, are INFEASIBLE here.  That
is recorded per word rather than reported as a negative result.
"""
from __future__ import annotations
import argparse, json, time

from halfline import step
from cone_certificate import reach

MIN_SAMPLES = 8          # per-residue samples required before calling it constant


def words(amax: int = 8, bmax: int = 21):
    """The residual family, as (a, b, rotation 1^a 0^b)."""
    return [(a, b, tuple([1] * a + [0] * b))
            for a in range(1, amax + 1) for b in range(1, bmax + 1)]


def rotations(w):
    p = len(w)
    return [tuple(w[(i + r) % p] for i in range(p)) for r in range(p)]


def zero_trace(ww, rule, R, wbits, T, frac=0.75):
    """(t, x_1(t)) at every zero time of the drive with t >= frac*T."""
    p = len(ww)
    mask = (1 << (T + wbits + 2)) - 1
    S = R
    late = int(T * frac)
    out = []
    for t in range(T):
        if t >= late and ww[t % p] == 0:
            out.append((t, S & 1))
        S = step(S, ww[t % p], rule, mask)
    return out


def periodic_at(trace, P):
    """Per-residue value mod P, or None if some residue is not single-valued or
    is too thinly sampled to tell."""
    groups: dict[int, set[int]] = {}
    for t, v in trace:
        groups.setdefault(t % P, set()).add(v)
    counts: dict[int, int] = {}
    for t, _ in trace:
        counts[t % P] = counts.get(t % P, 0) + 1
    if not groups or any(len(v) > 1 for v in groups.values()):
        return None
    if any(counts[r] < MIN_SAMPLES for r in groups):
        return None
    return {r: next(iter(v)) for r, v in groups.items()}


def least_period(trace, p, maxP):
    """Least P = k p <= maxP on which the trace is residue-constant."""
    for k in range(1, maxP // p + 1):
        got = periodic_at(trace, k * p)
        if got is not None:
            return k * p, got
    return None, None


def last_zero_disagreement(ww, rule, R, wbits, T):
    """Last zero-phase time at which RHP(R,c) and RHP(empty,c) differ in column 1."""
    p = len(ww)
    mask = (1 << (T + wbits + 2)) - 1
    A, B = R, 0
    last = None
    for t in range(T):
        d = A ^ B
        if d == 0:
            break
        if (d & 1) and ww[t % p] == 0:
            last = t
        if (d & -d).bit_length() > (T - t) + 1:
            break
        c = ww[t % p]
        A = step(A, c, rule, mask)
        B = step(B, c, rule, mask)
    return last


_REACH: dict[tuple, list] = {}


def reach_cached(ww, K, rule):
    """reach() is identical for every P at a fixed (rotation, K, rule)."""
    key = (ww, K, rule)
    if key not in _REACH:
        _REACH.clear()                       # one entry; the arrays are large
        _REACH[key] = reach(ww, K, rule)
    return _REACH[key]


def cone_at_period(ww, P, K, rule=30):
    """Least single-valued time on each zero residue mod P, within horizon K-2."""
    p = len(ww)
    rows = reach_cached(ww, K, rule)
    res = sorted({t % P for t in range(P) if ww[t % p] == 0})
    out = {r: None for r in res}
    for row in rows:
        r = row["t"] % P
        if r in out and out[r] is None and len(row["x1"]) == 1:
            out[r] = (row["t"], row["x1"][0])
    return out


def verify_certificate(ww, P, cert, rule, wbits, reps, extra_seeds):
    """Directly simulate seeds and check x_1(t) = v_r at every t = r (mod P)."""
    p = len(ww)
    depth = max(t for t, _ in cert.values())
    T = depth + reps * P + 2
    mask = (1 << (T + wbits + 2)) - 1
    seeds = list(range(1 << wbits)) + list(extra_seeds)
    for R in seeds:
        S = R
        for t in range(T):
            if t >= depth and ww[t % p] == 0:
                c = cert.get(t % P)
                if c is not None and (S & 1) != c[1]:
                    return {"ok": False, "seed": R, "t": t, "residue": t % P}
            S = step(S, ww[t % p], rule, mask)
    return {"ok": True, "seeds": len(seeds), "T": T, "reps": reps}


def stage0(maxP, log):
    """The recorded controls.  Any failure aborts the run."""
    out, chk = {}, {}
    w = (1, 1, 1, 1, 0, 1, 1, 1)                        # rotation 11110111
    c = cone_at_period(w, 8, 24, 30)
    out["01111111_at_11110111"] = {str(k): v for k, v in c.items()}
    chk["01111111_depth12_value0"] = c.get(4) == (12, 0)

    w2 = (1, 1, 0, 0, 0, 0, 0, 0)                       # 00000011 as 1^2 0^6
    closed = {}
    for rot in rotations(w2):
        for P in (8, 16, 24):
            cr = cone_at_period(rot, P, 28, 30)
            if cr and all(v is not None for v in cr.values()):
                closed["".join(map(str, rot)) + f"@P{P}"] = \
                    {str(k): v for k, v in cr.items()}
    out["00000011_closed"] = closed
    chk["00000011_uncertified_K28"] = not closed

    c90 = cone_at_period(w, 8, 24, 90)
    out["rule90_at_11110111"] = {str(k): v for k, v in c90.items()}
    chk["rule90_nothing"] = all(v is None for v in c90.values())

    tr = zero_trace((1, 1, 1, 0), 30, 0, 2, 4096)
    P4, v4 = least_period(tr, 4, maxP)
    out["0111_empty"] = {"P": P4, "values": None if v4 is None
                         else {str(k): v for k, v in v4.items()}}
    chk["0111_empty_constant_zero"] = P4 == 4 and set(v4.values()) == {0}

    tr3 = zero_trace((1, 0, 0), 30, 0, 2, 8192)
    P3, v3 = least_period(tr3, 3, maxP)
    out["001_empty"] = {"P": P3, "n_residues": None if v3 is None else len(v3)}
    chk["001_periodic_at_21_not_3"] = P3 == 21

    out["checks"], out["pass"] = chk, all(chk.values())
    log(f"stage 0: pass={out['pass']} {chk}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--amax", type=int, default=8)
    ap.add_argument("--bmax", type=int, default=21)
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("--T1", type=int, default=8192)
    ap.add_argument("--T2", type=int, default=2048)
    ap.add_argument("--wbits2", type=int, default=10)
    ap.add_argument("--maxP", type=int, default=24,
                    help="largest drive-period multiple a certificate may use")
    ap.add_argument("--Ks", default="20,24,26,28")
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--json", default="residual-word-sieve.json")
    a = ap.parse_args()
    Ks = sorted(int(x) for x in a.Ks.split(","))
    t0 = time.time()

    def log(msg):
        print(msg, flush=True)

    out = {"params": vars(a), "stage0": stage0(a.maxP, log)}
    if not out["stage0"]["pass"]:
        out["aborted"] = "stage 0 controls failed"
        json.dump(out, open(a.json, "w"), indent=1)
        log("ABORT: controls failed, no sieve run")
        return

    fam = words(a.amax, a.bmax)
    log(f"population {len(fam)} words, periods "
        f"{min(x+y for x,y,_ in fam)}..{max(x+y for x,y,_ in fam)}")

    # Stage 1: the empty seed's Z must be eventually periodic at some P = k p <= maxP.
    s1, surv1 = {}, []
    for (aa, bb, w) in fam:
        key = f"1^{aa}0^{bb}"
        p = aa + bb
        tr = zero_trace(w, a.rule, 0, 2, a.T1)
        P, vals = least_period(tr, p, a.maxP)
        s1[key] = {"a": aa, "b": bb, "p": p, "P": P,
                   "n_residues": None if vals is None else len(vals),
                   "values": None if vals is None
                   else {str(k): v for k, v in sorted(vals.items())}}
        if P is not None:
            surv1.append((aa, bb, w, P))
    out["stage1"] = {"horizon": a.T1, "maxP": a.maxP, "n_pass": len(surv1),
                     "pass": [f"1^{x}0^{y}" for x, y, _, _ in surv1], "detail": s1}
    log(f"stage 1: {len(surv1)} of {len(fam)} words have the empty seed's Z "
        f"eventually periodic at some P <= {a.maxP} (T={a.T1})")

    # Stage 2: exhaustive small seeds.  A residue two seeds disagree on eventually
    # can never be certified; the last zero-phase disagreement bounds the depth.
    s2, surv2 = {}, []
    for (aa, bb, w, P) in surv1:
        key = f"1^{aa}0^{bb}"
        emp = periodic_at(zero_trace(w, a.rule, 0, 2, a.T2), P)
        if emp is None:
            s2[key] = {"note": f"empty seed not residue-constant at P={P}, T={a.T2}"}
            log(f"stage 2 {key}: empty seed needs a longer run at T={a.T2}, skipped")
            continue
        multi, D, worst = {}, 0, None
        for R in range(1 << a.wbits2):
            g = periodic_at(zero_trace(w, a.rule, R, a.wbits2, a.T2), P)
            if g is None:
                multi.setdefault("nonperiodic", []).append(R)
            else:
                for r, v in g.items():
                    if v != emp.get(r):
                        multi.setdefault(str(r), []).append(R)
            d = last_zero_disagreement(w, a.rule, R, a.wbits2, a.T2)
            if d is not None and d > D:
                D, worst = d, R
        s2[key] = {"P": P, "multi": {k: v[:4] for k, v in multi.items()},
                   "n_multi": len(multi), "lower_bound_depth": D,
                   "worst_seed": worst, "wbits": a.wbits2, "T": a.T2}
        if multi:
            log(f"stage 2 {key}: NO_UNIFORM_CERT, seeds disagree on {len(multi)} "
                f"residue class(es); word status left open")
        else:
            surv2.append((aa, bb, w, P, D))
            log(f"stage 2 {key}: single attractor at P={P}, "
                f"no certificate at depth <= {D}")
    out["stage2"] = {"detail": s2, "n_pass": len(surv2)}

    # Stage 3: the exact cone at escalating K, over every rotation.
    s3 = {}
    for (aa, bb, w, P, D) in surv2:
        key = f"1^{aa}0^{bb}"
        need = max(D, P)
        feasible = [K for K in Ks if K - 2 > need]
        rec = {"p": aa + bb, "P": P, "lower_bound_depth": D,
               "need_horizon_above": need, "feasible_K": feasible, "verdict": None}
        if not feasible:
            rec["verdict"] = "INFEASIBLE_AT_K"
            rec["reason"] = f"needs horizon > {need}, ceiling {max(Ks) - 2}"
            log(f"stage 3 {key}: INFEASIBLE, needs horizon > {need}")
            s3[key] = rec
            continue
        for K in feasible:
            for rot in rotations(w):
                cr = cone_at_period(rot, P, K, a.rule)
                if cr and all(v is not None for v in cr.values()):
                    rec.update(verdict="CLOSED", K=K,
                               rotation="".join(map(str, rot)),
                               certificate={str(k): list(v) for k, v in cr.items()},
                               depth=max(t for t, _ in cr.values()))
                    break
            if rec["verdict"]:
                break
        if rec["verdict"] == "CLOSED":
            v = verify_certificate(
                tuple(int(x) for x in rec["rotation"]), P,
                {int(k): tuple(val) for k, val in rec["certificate"].items()},
                a.rule, min(a.wbits2, 12), a.reps,
                [(1 << 17) - 1, 0b101010101010101])
            rec["simulation_check"] = v
            if not v["ok"]:
                rec["verdict"] = "KILL_SIMULATION_MISMATCH"
            log(f"stage 3 {key}: {rec['verdict']} depth {rec.get('depth')} "
                f"P={P} rotation {rec['rotation']} sim_ok={v['ok']}")
        else:
            rec.update(verdict="UNDECIDED_AT_K", K=max(feasible))
            log(f"stage 3 {key}: UNDECIDED at K={rec['K']} "
                f"(horizon {rec['K'] - 2}); not evidence of survival")
        s3[key] = rec
    out["stage3"] = s3

    by = lambda v: [k for k, r in s3.items() if r["verdict"] == v]
    no_periodic = [k for k, r in s1.items() if r["P"] is None]
    no_uniform = [k for k, r in s2.items() if r.get("n_multi")]
    verdicts = {
        "CLOSED": by("CLOSED"),
        "NO_PERIODIC_P": no_periodic,
        "NO_UNIFORM_CERT": no_uniform,
        "UNDECIDED_AT_K": by("UNDECIDED_AT_K"),
        "INFEASIBLE_AT_K": by("INFEASIBLE_AT_K"),
        "KILL_SIMULATION_MISMATCH": by("KILL_SIMULATION_MISMATCH"),
    }
    out["summary"] = {
        "population": len(fam),
        "covered_by_section_14": [f"1^{x}0^1" for x in range(3, 9)] + ["1^20^6"],
        "counts": {k: len(v) for k, v in verdicts.items()},
        "verdicts": verdicts,
        "accounted": sum(len(v) for v in verdicts.values()),
        "note": ("Only CLOSED is a statement about a word.  The other verdicts bound "
                 "this technique at this maxP and K: the cone proves a uniform "
                 "statement over all infinite right rows, while section 2 needs only "
                 "per-seed eventual periodicity, so a word with several attractors "
                 "can still be excluded by section 2 with no cone certificate.  See "
                 "the 0111 precedent in the module docstring."),
        "seconds": round(time.time() - t0, 1),
    }
    json.dump(out, open(a.json, "w"), indent=1)
    log(f"wrote {a.json} [{out['summary']['seconds']}s] "
        f"closed={out['summary']['closed']}")


if __name__ == "__main__":
    main()
