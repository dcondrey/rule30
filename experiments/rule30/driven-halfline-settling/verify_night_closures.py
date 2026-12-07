"""Independent verification of the 22 closures in generated/sieve_night_state.json.

The closures were produced by run_night_sieve.py's memory-optimised cone engine.
This script checks them two ways, neither of which reuses that engine.

1. DIRECT SIMULATION, for all 22.  Each certificate is a map from zero residue r
   modulo the closing period P to (depth, value).  Plain Rule 30 driven half-line
   simulation from exhaustive seeds of width 10, plus wide and structured seeds,
   must give x_1(t) = v_r at every zero time t >= depth with t = r (mod P), for
   many periods past the depth.  This is a necessary condition and a genuine kill
   test: it is how a wrong residue, a wrong value or an off-by-one in the shift
   lemma would show up.  It is not by itself a proof of universality, because it
   quantifies over the seeds tried rather than over every infinite right row.

2. CONE RE-DERIVATION, for the subset whose certified depth is at most 26.  The
   exact cone of cone_certificate.py is run from scratch at K = depth + 2 (capped
   at 28, the ceiling for the unoptimised reach(), which materialises 2^K booleans
   and their nonzero index array).  Agreement here is the universality check: the
   cone quantifies over every infinite right row within its horizon.  Words whose
   depth exceeds 26 cannot be re-derived at this ceiling and are reported as
   simulation-checked only, not as independently proved.

A disagreement in either check is a kill, reported as such rather than reconciled.
"""
from __future__ import annotations
import argparse, json, time

from halfline import step
from residual_word_sieve import cone_at_period

K_CEILING = 28
WIDE_SEEDS = [(1 << 17) - 1, 0b101010101010101, (1 << 20) | 1, 0b1101101101101101101]


def closures(state):
    """Minimal-depth closing run per closed word, from the state artifact."""
    best: dict[str, dict] = {}
    for e in state["cone_runs"]:
        if not e.get("closed"):
            continue
        certs = {int(k): tuple(v) for k, v in e["closing_certificates"].items()}
        depth = max(t for t, _ in certs.values())
        word = f"1^{e['a']}0^{e['b']}"
        if word not in best or depth < best[word]["depth"]:
            best[word] = {"a": e["a"], "b": e["b"], "p": e["a"] + e["b"],
                          "rotation": e["rotation"], "P": e["closing_period"],
                          "K": e["K"], "depth": depth, "certificates": certs}
    return best


def simulate_check(rot, P, certs, wbits, reps):
    """x_1(t) = v_r at every zero time t >= depth, t = r (mod P), for many seeds."""
    ww = tuple(int(c) for c in rot)
    p = len(ww)
    depth = max(t for t, _ in certs.values())
    T = depth + reps * P + 2
    mask = (1 << (T + max(wbits, 21) + 2)) - 1
    for R in list(range(1 << wbits)) + WIDE_SEEDS:
        S = R
        for t in range(T):
            if t >= depth and ww[t % p] == 0:
                c = certs.get(t % P)
                if c is not None and (S & 1) != c[1]:
                    return {"ok": False, "seed": R, "t": t, "residue": t % P,
                            "expected": c[1], "got": S & 1}
            S = step(S, ww[t % p], rule := 30, mask)
    return {"ok": True, "seeds": (1 << wbits) + len(WIDE_SEEDS), "T": T, "reps": reps}


def cone_check(rot, P, certs):
    """Re-derive the certificate with the unoptimised exact cone, if it fits."""
    depth = max(t for t, _ in certs.values())
    K = depth + 2
    if K > K_CEILING:
        return {"reachable": False, "needed_K": K, "ceiling": K_CEILING}
    ww = tuple(int(c) for c in rot)
    got = cone_at_period(ww, P, K, 30)
    mine = {r: (tuple(v) if v else None) for r, v in got.items()}
    theirs = dict(certs)
    all_certified = all(v is not None for v in mine.values())
    same_values = all(mine.get(r) is not None and mine[r][1] == v[1]
                      for r, v in theirs.items())
    return {"reachable": True, "K": K, "all_residues_certified": all_certified,
            "values_agree": same_values,
            "depth_mine": None if not all_certified
            else max(t for t, _ in mine.values()),
            "mismatches": {str(r): {"mine": mine.get(r), "theirs": v}
                           for r, v in theirs.items()
                           if mine.get(r) is None or mine[r][1] != v[1]}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="generated/sieve_night_state.json")
    ap.add_argument("--wbits", type=int, default=10)
    ap.add_argument("--reps", type=int, default=30)
    ap.add_argument("--json", default="verify-night-closures.json")
    a = ap.parse_args()
    t0 = time.time()
    state = json.load(open(a.state))
    cl = closures(state)
    print(f"{len(cl)} closed words in {a.state}; artifact lists "
          f"{len(state['closed_words'])}", flush=True)

    out, kills = {}, []
    for word in sorted(cl, key=lambda w: (cl[w]["a"], cl[w]["b"])):
        c = cl[word]
        sim = simulate_check(c["rotation"], c["P"], c["certificates"],
                             a.wbits, a.reps)
        cone = cone_check(c["rotation"], c["P"], c["certificates"])
        values = sorted({v for _, v in c["certificates"].values()})
        rec = {**{k: c[k] for k in ("a", "b", "p", "P", "rotation", "K", "depth")},
               "certified_values": values, "simulation": sim, "cone": cone}
        if not sim["ok"]:
            rec["verdict"] = "KILL_SIMULATION"
        elif cone["reachable"] and not (cone["all_residues_certified"]
                                        and cone["values_agree"]):
            rec["verdict"] = "KILL_CONE_DISAGREEMENT"
        elif cone["reachable"]:
            rec["verdict"] = "CONFIRMED_BY_CONE_AND_SIMULATION"
        else:
            rec["verdict"] = "SIMULATION_ONLY_BEYOND_CEILING"
        if rec["verdict"].startswith("KILL"):
            kills.append(word)
        out[word] = rec
        print(f"  {word:12} p={c['p']:3} P={c['P']:3} depth={c['depth']:3} "
              f"vals={values} rot={c['rotation'][:24]:24} {rec['verdict']}",
              flush=True)

    conf = [w for w, r in out.items()
            if r["verdict"] == "CONFIRMED_BY_CONE_AND_SIMULATION"]
    simonly = [w for w, r in out.items()
               if r["verdict"] == "SIMULATION_ONLY_BEYOND_CEILING"]
    res = {"state": a.state, "n_closed": len(cl), "detail": out,
           "confirmed_by_cone_and_simulation": conf,
           "simulation_only_beyond_ceiling": simonly,
           "kills": kills, "K_ceiling": K_CEILING,
           "note": ("Simulation is a necessary condition over the seeds tried; the "
                    "cone re-derivation is the universality check over every "
                    "infinite right row within its horizon.  A word in "
                    "simulation_only_beyond_ceiling is not independently proved "
                    "here, only left unrefuted."),
           "seconds": round(time.time() - t0, 1)}
    json.dump(res, open(a.json, "w"), indent=1)
    print(f"\nconfirmed by cone+simulation: {len(conf)}"
          f"\nsimulation only (depth > {K_CEILING - 2}): {len(simonly)}"
          f"\nkills: {kills}"
          f"\nwrote {a.json} [{res['seconds']}s]", flush=True)


if __name__ == "__main__":
    main()
