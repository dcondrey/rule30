"""Refutation sweep: reproduce the deep closures, then push the horizon-limited words.

Pre-registration lives in cone_sat.py's docstring and is not restated here. Stages:

  A  REPRODUCE. The twelve closures of section 15 that rest on one exact cone
     implementation, certified depth 27 to 32, are recertified by refutation. Each must
     come back at exactly the depth and value recorded in
     generated/sieve_night_state.json. Any disagreement is a kill and stops the run.
     The empty-seed residue values the queries use are recomputed here by simulation,
     not read from the peer's certificates, so the two computations stay independent.
     This stage is also the timing probe for stage B's depth band.

  B  EXTEND. The words left undecided by the enumeration sweep whose seed lower bound
     sits at or below its horizon are pushed to --Tmax by refutation. A closure needs
     every zero residue mod P certified. New closures are verified by direct simulation
     before being reported, and each UNSAT is re-solved with proof logging so the
     DRUP line count is on record.

Only a CLOSED verdict is a statement about a word; everything else bounds the depths
run. 0111 and 1^6 0^7 are expected to stay open (recorded bounds 524 and 12942).
"""
from __future__ import annotations
import argparse, json, time

from halfline import step
from residual_word_sieve import zero_trace, periodic_at, least_period
from cone_sat import certify, ConeFormula
from verify_night_closures import closures, simulate_check


def rotations(w):
    p = len(w)
    return [tuple(w[(i + r) % p] for i in range(p)) for r in range(p)]


def empty_values(w, P, T):
    return periodic_at(zero_trace(tuple(w), 30, 0, 2, T), P)


def stage_a(state, T_extra, T_empty, log):
    """Recertify by refutation the closures the enumeration reached only once."""
    cl = closures(state)
    deep = {k: v for k, v in cl.items() if v["depth"] > 26}
    out, kills = {}, []
    for word in sorted(deep, key=lambda w: (deep[w]["a"], deep[w]["b"])):
        c = deep[word]
        rot = tuple(int(x) for x in c["rotation"])
        P = c["P"]
        ev = empty_values(rot, P, T_empty)
        if ev is None:
            out[word] = {"verdict": "EMPTY_NOT_RESIDUE_CONSTANT", "P": P}
            log(f"  {word:10} empty seed not residue-constant at P={P}, T={T_empty}")
            continue
        t0 = time.time()
        got, _ = certify(rot, P, c["depth"] + T_extra, ev)
        secs = round(time.time() - t0, 1)
        theirs = {int(k): tuple(v) for k, v in c["certificates"].items()}
        mine = {r: (tuple(v) if v else None) for r, v in got.items()}
        same = (set(mine) == set(theirs)
                and all(mine[r] is not None and mine[r] == theirs[r] for r in theirs))
        rec = {"P": P, "rotation": c["rotation"], "cone_depth": c["depth"],
               "sat_depth": None if not all(mine.values())
               else max(t for t, _ in mine.values()),
               "agree": bool(same), "seconds": secs,
               "mismatches": {str(r): {"sat": mine.get(r), "cone": theirs[r]}
                              for r in theirs if mine.get(r) != theirs[r]}}
        rec["verdict"] = "AGREES" if same else "KILL_DISAGREEMENT"
        if not same:
            kills.append(word)
        out[word] = rec
        log(f"  {word:10} P={P:3} cone depth {c['depth']:3} sat depth "
            f"{rec['sat_depth']} {rec['verdict']} [{secs}s]")
    return {"n": len(deep), "detail": out, "kills": kills}


def undecided_targets(state, horizon):
    """Words the enumeration left undecided with a seed bound at or below horizon."""
    closed = set(state["closed_words"])
    probes = state.get("seed_probes") or {}
    out = []
    seen = set()
    for e in state["cone_runs"]:
        a, b = e["a"], e["b"]
        key = f"1^{a}0^{b}"
        if key in seen:
            continue
        rot0 = "1" * a + "0" * b
        if rot0 in closed or "".join(e["rotation"]) in closed:
            continue
        seen.add(key)
        pr = probes.get(key) or probes.get(rot0) or {}
        lb = pr.get("lower_bound_depth") if isinstance(pr, dict) else None
        out.append({"a": a, "b": b, "p": a + b, "key": key,
                    "lower_bound": lb,
                    "eligible": lb is None or lb <= horizon})
    return out


def stage_b(state, targets, Tmax, T_empty, maxP, reps, log):
    out = {}
    for tg in targets:
        key = tg["key"]
        a, b, p = tg["a"], tg["b"], tg["p"]
        w0 = tuple([1] * a + [0] * b)
        P, ev = least_period(zero_trace(w0, 30, 0, 2, T_empty), p, maxP)
        if P is None:
            out[key] = {"verdict": "NO_PERIODIC_P", "maxP": maxP}
            log(f"  {key:10} no residue-constant P <= {maxP}")
            continue
        rec = {"p": p, "P": P, "verdict": None}
        for rot in rotations(w0):
            evr = empty_values(rot, P, T_empty)
            if evr is None:
                continue
            t0 = time.time()
            got, proofs = certify(rot, P, Tmax, evr, proof=False)
            secs = round(time.time() - t0, 1)
            if all(v is not None for v in got.values()):
                cert = {r: tuple(v) for r, v in got.items()}
                depth = max(t for t, _ in cert.values())
                sim = simulate_check("".join(map(str, rot)), P, cert, 10, reps)
                _, pf = certify(rot, P, depth, evr, proof=True)
                rec.update(verdict="CLOSED" if sim["ok"] else "KILL_SIMULATION",
                           rotation="".join(map(str, rot)), depth=depth,
                           certificate={str(k): list(v) for k, v in cert.items()},
                           simulation=sim, seconds=secs,
                           proof={str(k): v for k, v in pf.items()})
                log(f"  {key:10} P={P:3} CLOSED depth {depth} "
                    f"sim_ok={sim['ok']} [{secs}s]")
                break
            rec["seconds"] = secs
        if rec["verdict"] is None:
            rec["verdict"] = "UNDECIDED_TO_TMAX"
            rec["Tmax"] = Tmax
            log(f"  {key:10} P={P:3} undecided to T={Tmax} [{rec.get('seconds')}s]")
        out[key] = rec
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="generated/sieve_night_state.json")
    ap.add_argument("--stage", default="a", choices=["a", "b", "ab"])
    ap.add_argument("--Tmax", type=int, default=48)
    ap.add_argument("--T-extra", type=int, default=4)
    ap.add_argument("--T-empty", type=int, default=8192)
    ap.add_argument("--maxP", type=int, default=32)
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--horizon", type=int, default=32)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--words", default="",
                    help="comma-separated 1^a0^b keys to restrict stage B to")
    ap.add_argument("--json", default="cone-sat-sweep.json")
    a = ap.parse_args()
    t0 = time.time()

    def log(m):
        print(m, flush=True)

    state = json.load(open(a.state))
    res = {"params": vars(a)}

    if a.stage in ("a", "ab"):
        log("stage A: recertify the twelve deep closures by refutation")
        res["stage_a"] = stage_a(state, a.T_extra, a.T_empty, log)
        if res["stage_a"]["kills"]:
            res["aborted"] = f"stage A kills: {res['stage_a']['kills']}"
            json.dump(res, open(a.json, "w"), indent=1)
            log("ABORT: " + res["aborted"])
            return

    if a.stage in ("b", "ab"):
        tg = [t for t in undecided_targets(state, a.horizon) if t["eligible"]]
        if a.words:
            want = {w.strip() for w in a.words.split(",") if w.strip()}
            tg = [t for t in tg if t["key"] in want]
            missing = want - {t["key"] for t in tg}
            assert not missing, f"unknown or already-closed words: {sorted(missing)}"
        if a.limit:
            tg = tg[:a.limit]
        log(f"stage B: {len(tg)} eligible undecided words to T={a.Tmax}")
        res["stage_b"] = stage_b(state, tg, a.Tmax, a.T_empty, a.maxP, a.reps, log)
        c = [k for k, v in res["stage_b"].items() if v["verdict"] == "CLOSED"]
        res["closed"] = c
        log(f"stage B closed {len(c)}: {c}")

    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(a.json, "w"), indent=1)
    log(f"wrote {a.json} [{res['seconds']}s]")


if __name__ == "__main__":
    main()
