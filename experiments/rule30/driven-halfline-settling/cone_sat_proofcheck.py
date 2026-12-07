"""Replay the refutation proofs behind the cone-SAT certificates.

Past depth 26 no enumeration can confirm a certificate, and simulation covers only the
seeds tried, so the universality of a cone-SAT closure rests on CaDiCaL's UNSAT. This
script converts that into a checked object the way this tree already does for
r30-m2p-cycle-length-unsat: write the DIMACS and the DRUP proof, then replay the proof
by reverse unit propagation with p1-period2-invariant/verify_drup.py, which is in-tree
(drat-trim is not installed here).

A proof is checked per (word, residue): the formula is the cone to the certified depth
with the refuted value asserted, and the replay must confirm the empty clause is
derivable. Proofs grow quickly with depth, so --max-lines skips any whose proof is
larger than the pure-Python checker can replay in reasonable time; those are reported as
skipped rather than passed, and the per-word verdict says how many residues were
actually replayed.

Kill condition: any proof the checker rejects.
"""
from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "p1-period2-invariant"))
from verify_drup import check_proof, parse_dimacs  # noqa: E402

from cone_sat import ConeFormula


def write_dimacs(path, cf, assumption):
    n = cf.pool.top
    cls = cf.clauses + [[assumption]]
    with open(path, "w") as f:
        f.write(f"p cnf {n} {len(cls)}\n")
        for c in cls:
            f.write(" ".join(map(str, c)) + " 0\n")
    return n, len(cls)


def check_one(word, t, value, outdir, max_lines):
    """Refute x_1(t) = 1 - value on the cone to depth t, then replay the proof."""
    w = tuple(int(c) for c in word)
    cf = ConeFormula(w, t, 30)
    assumption = cf._lit(cf.v(1, t), 1 - value)
    # The target must be a UNIT CLAUSE, not an assumption: under assumptions CaDiCaL's
    # proof ends in a clause carrying the negated assumption rather than the empty
    # clause, and it would not correspond to the DIMACS written below.
    from pysat.solvers import Cadical153
    with Cadical153(bootstrap_with=cf.clauses + [[assumption]],
                    with_proof=True) as s:
        sat = s.solve()
        proof = s.get_proof() or []
    if sat:
        return {"ok": False, "reason": "formula is satisfiable, not a certificate"}
    if len(proof) > max_lines:
        return {"skipped": True, "proof_lines": len(proof), "max_lines": max_lines}
    cnf = Path(outdir) / f"cone-{word}-t{t}.cnf"
    prf = Path(outdir) / f"cone-{word}-t{t}.drup"
    nvars, nclauses = write_dimacs(cnf, cf, assumption)
    prf.write_text("\n".join(proof) + "\n")
    t0 = time.time()
    res = check_proof(parse_dimacs(cnf), proof)
    return {"ok": bool(res) if not isinstance(res, dict) else res.get("ok", bool(res)),
            "checker_result": res if isinstance(res, (str, bool, int)) else str(res),
            "variables": nvars, "clauses": nclauses, "proof_lines": len(proof),
            "seconds": round(time.time() - t0, 1),
            "cnf": str(cnf.name), "proof": str(prf.name)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", default="cone-sat-stage-b.json")
    ap.add_argument("--outdir", default="generated/cone-sat-proofs")
    ap.add_argument("--max-lines", type=int, default=20000)
    ap.add_argument("--max-words", type=int, default=6)
    ap.add_argument("--json", default="cone-sat-proofcheck.json")
    a = ap.parse_args()
    Path(a.outdir).mkdir(parents=True, exist_ok=True)
    sweep = json.load(open(a.sweep))["stage_b"]
    closed = {k: v for k, v in sweep.items() if v["verdict"] == "CLOSED"}
    order = sorted(closed, key=lambda k: closed[k]["depth"])[:a.max_words]

    out, kills = {}, []
    for word in order:
        v = closed[word]
        rot, certs = v["rotation"], v["certificate"]
        per = {}
        for r, (t, val) in sorted(((int(k), tuple(x)) for k, x in certs.items())):
            res = check_one(rot, t, val, a.outdir, a.max_lines)
            per[str(r)] = res
            if res.get("ok") is False and not res.get("skipped"):
                kills.append((word, r))
        checked = sum(1 for x in per.values() if x.get("ok"))
        skipped = sum(1 for x in per.values() if x.get("skipped"))
        out[word] = {"rotation": rot, "depth": v["depth"], "residues": len(certs),
                     "replayed": checked, "skipped": skipped, "detail": per}
        print(f"  {word:10} depth {v['depth']:3} residues {len(certs):2} "
              f"replayed {checked:2} skipped {skipped:2}", flush=True)

    res = {"sweep": a.sweep, "max_lines": a.max_lines, "words": out,
           "kills": kills, "pass": not kills,
           "note": ("Replay confirms the refutation, so the certificate is universal "
                    "over every infinite right row, not only over simulated seeds. A "
                    "skipped residue is unreplayed, not unproved: its UNSAT stands on "
                    "the solver alone.")}
    json.dump(res, open(a.json, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "words"}, indent=1))
    if kills:
        raise SystemExit("PROOF CHECK FAILED")


if __name__ == "__main__":
    main()
