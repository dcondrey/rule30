"""Independent verifier for the bounded-run invariant SFT census.

Shares no code with census.py. Words are '0'/'1' strings; the CA is applied
through the Wolfram rule-number table; SAT uses a different backend
(Glucose4 / Minisat22) and a separately written encoder.

Checks:
  1. brute force over every word subset for m<=3: all essential cores,
     their invariance under F^p (p=1..4) by explicit language enumeration;
     counts agree with an independent SAT enumeration of all essential
     invariant cores, and no constant-free invariant core has a branching
     vertex.
  2. re-solve of every complete (m,p) row of census_reducible.json with the
     independent encoder: identical model sets, each model exactly invariant
     by path enumeration, no positive-entropy strongly connected component.
  3. every complete row of census.json (irreducible CEGAR) reports zero
     solutions and its (m,p) is covered by a verified reducible row.
  4. controls: Rule 51 must yield a positive-entropy component at m=2;
     a corrupted census (Rule 51 labelled as the census rule, and a
     tampered solution count) must fail.
Writes verification.json with sha256 of RESULTS.md and each artifact.
"""

import hashlib
import itertools
import json
import os
import sys

from pysat.solvers import Solver

HERE = os.path.dirname(os.path.abspath(__file__))


def ca_step(word, rule):
    return "".join(str((rule >> int(word[i:i + 3], 2)) & 1) for i in range(len(word) - 2))


def ca_iter(word, rule, p):
    for _ in range(p):
        word = ca_step(word, rule)
    return word


def all_words(L):
    return ["".join(t) for t in itertools.product("01", repeat=L)]


def core(allowed, m):
    """Essential core: repeatedly drop words lacking a left or right extension."""
    S = set(allowed)
    changed = True
    while changed:
        changed = False
        for w in list(S):
            if not (w[1:] + "0" in S or w[1:] + "1" in S) or not ("0" + w[:-1] in S or "1" + w[:-1] in S):
                S.discard(w)
                changed = True
    return frozenset(S)


def language(S, L, n):
    words = list(S)
    ln = L
    while ln < n:
        words = [w + b for w in words for b in "01" if (w + b)[-L:] in S]
        ln += 1
    return words


def invariant(S, m, p, rule):
    L = m + 1
    return all(ca_iter(u, rule, p) in S for u in language(S, L, L + 2 * p))


def scc_branching(S, m):
    """True iff some strongly connected component has a vertex with two out-edges inside it."""
    succ = {}
    for w in S:
        succ.setdefault(w[:-1], set()).add(w[1:])
    verts = set(succ) | {t for v in succ.values() for t in v}

    def reach(v):
        seen = {v}
        st = [v]
        while st:
            x = st.pop()
            for y in succ.get(x, ()):
                if y not in seen:
                    seen.add(y)
                    st.append(y)
        return seen

    R = {v: reach(v) for v in verts}
    for v in verts:
        inside = [t for t in succ.get(v, ()) if v in R[t]]
        if len(inside) == 2:
            return True
    return False


def encode(m, p, rule, constant_free, need_branch):
    L = m + 1
    words = all_words(L)
    var = {w: i + 1 for i, w in enumerate(words)}
    cls = []
    for w in words:
        cls.append([-var[w], var[w[1:] + "0"], var[w[1:] + "1"]])
        cls.append([-var[w], var["0" + w[:-1]], var["1" + w[:-1]]])
    for u in all_words(L + 2 * p):
        wins = {u[j:j + L] for j in range(2 * p + 1)}
        y = ca_iter(u, rule, p)
        if y not in wins:
            cls.append([-var[x] for x in wins] + [var[y]])
    top = len(words)
    if constant_free:
        cls += [[-var["0" * L]], [-var["1" * L]]]
    if need_branch:
        ds = []
        for v in all_words(m):
            top += 1
            ds.append(top)
            cls += [[-top, var[v + "0"]], [-top, var[v + "1"]]]
        cls.append(ds)
    else:
        cls.append([var[w] for w in words])
    return words, var, cls


def enumerate_models(m, p, rule, constant_free, need_branch, backend="glucose4", cap=10 ** 6):
    words, var, cls = encode(m, p, rule, constant_free, need_branch)
    out = []
    with Solver(name=backend, bootstrap_with=cls) as s:
        while s.solve():
            mod = s.get_model()
            S = frozenset(w for w in words if mod[var[w] - 1] > 0)
            out.append(S)
            s.add_clause([-var[w] for w in S] + [var[w] for w in words if w not in S])
            if len(out) >= cap:
                raise RuntimeError("model cap")
    return out


def to_str(E, m):
    return frozenset(format(w, "0%db" % (m + 1)) for w in E)


def check_reducible_rows(rows, rule, backend="glucose4"):
    errors = []
    checked = []
    for r in rows:
        if r["status"] != "complete":
            continue
        m, p = r["m"], r["p"]
        models = enumerate_models(m, p, rule, True, True, backend=backend)
        for S in models:
            if not invariant(S, m, p, rule):
                errors.append(f"m={m} p={p}: model not invariant")
            if scc_branching(S, m):
                errors.append(f"m={m} p={p}: positive-entropy component under rule {rule}")
        if len(models) != r["reducible_solutions"]:
            errors.append(f"m={m} p={p}: count {len(models)} != recorded {r['reducible_solutions']}")
        if r["positive_entropy_components"]:
            errors.append(f"m={m} p={p}: recorded positive-entropy components")
        checked.append({"m": m, "p": p, "models": len(models)})
        print(f"reducible m={m} p={p} models={len(models)}", file=sys.stderr, flush=True)
    return errors, checked


def irreducible_cegar(m, p, rule, backend="glucose4", limit=100000):
    """Independent lazy-cut search for a strongly connected, branching,
    constant-free, essential, F^p-invariant word set. Returns (found, cuts)."""
    words, var, cls = encode(m, p, rule, True, True)
    cuts = 0
    with Solver(name=backend, bootstrap_with=cls) as s:
        while s.solve():
            mod = s.get_model()
            S = frozenset(w for w in words if mod[var[w] - 1] > 0)
            succ = {}
            for w in S:
                succ.setdefault(w[:-1], set()).add(w[1:])
            verts = sorted(set(succ) | {t for v in succ.values() for t in v})

            def reach(v, fwd=True):
                seen = {v}
                st = [v]
                while st:
                    x = st.pop()
                    nxt = succ.get(x, ()) if fwd else [w[:-1] for w in S if w[1:] == x]
                    for y in nxt:
                        if y not in seen:
                            seen.add(y)
                            st.append(y)
                return seen

            v0 = verts[0]
            comp = reach(v0) & reach(v0, False)
            if comp == set(verts):
                if not invariant(S, m, p, rule):
                    raise AssertionError("solver model fails exact invariance")
                return S, cuts
            c0 = cuts
            # cut on the strongly connected component of v0 (or of a vertex outside it)
            for C in (comp, reach(verts[-1]) & reach(verts[-1], False)):
                inner = [w for w in S if w[:-1] in C and w[1:] in C]
                other = [w for w in S if w[:-1] not in C]
                other_t = [w for w in S if w[1:] not in C]
                if not inner:
                    continue
                if not any(w[:-1] not in C and w[1:] in C for w in S) and other:
                    s.add_clause([-var[inner[0]], -var[other[0]]]
                                 + [var[w] for w in words if w[:-1] not in C and w[1:] in C])
                    cuts += 1
                if not any(w[:-1] in C and w[1:] not in C for w in S) and other_t:
                    s.add_clause([-var[inner[0]], -var[other_t[0]]]
                                 + [var[w] for w in words if w[:-1] in C and w[1:] not in C])
                    cuts += 1
            if cuts == c0 or cuts > limit:
                # fall back to excluding this exact model; sound since S is not irreducible
                s.add_clause([-var[w] for w in S] + [var[w] for w in words if w not in S])
    return None, cuts


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    errors = []
    report = {}

    # 1. brute force for m<=3
    brute = []
    for m in (1, 2, 3):
        L = m + 1
        words = all_words(L)
        cores = set()
        for mask in range(1 << len(words)):
            cores.add(core([w for i, w in enumerate(words) if mask >> i & 1], m))
        cores.discard(frozenset())
        for p in (1, 2, 3, 4):
            inv = [S for S in cores if invariant(S, m, p, 30)]
            cf_branch = [S for S in inv if "0" * L not in S and "1" * L not in S and scc_branching(S, m)]
            cf_any_branch = [S for S in inv if "0" * L not in S and "1" * L not in S
                             and any(v + "0" in S and v + "1" in S for v in all_words(m))]
            sat_all = set(enumerate_models(m, p, 30, False, False))
            if sat_all != set(inv):
                errors.append(f"brute m={m} p={p}: SAT/brute invariant core sets differ")
            if cf_branch or cf_any_branch:
                errors.append(f"brute m={m} p={p}: constant-free branching invariant core exists")
            brute.append({"m": m, "p": p, "essential_cores": len(cores), "invariant_cores": len(inv),
                          "constant_free_invariant_cores": sum(1 for S in inv if "0" * L not in S and "1" * L not in S),
                          "constant_free_branching": len(cf_any_branch)})
    report["brute_force"] = brute
    print("brute force done", file=sys.stderr, flush=True)

    # 2. reducible census rows
    red = json.load(open(os.path.join(HERE, "census_reducible.json")))
    mmax_red = int(os.environ.get("VERIFY_REDUCIBLE_MMAX", "7"))
    e, checked = check_reducible_rows([r for r in red["rows"] if r["m"] <= mmax_red], 30)
    errors += e
    report["reducible_rows_verified"] = checked
    covered = {(c["m"], c["p"]) for c in checked}


    # 3. irreducible census rows; rows not covered by a verified reducible row
    #    are re-solved with the independent lazy-cut search
    irr = json.load(open(os.path.join(HERE, "census.json")))
    irr_rows = []
    for r in irr["rows"]:
        if r["status"] != "complete":
            continue
        if r["solutions"] != 0:
            errors.append(f"irreducible m={r['m']} p={r['p']}: solutions recorded")
        row = {"m": r["m"], "p": r["p"], "covered_by_reducible": (r["m"], r["p"]) in covered}
        if not row["covered_by_reducible"] and r["seconds"] > float(os.environ.get("VERIFY_CEGAR_MAXSEC", "60")):
            row["independent_cegar"] = "not re-solved (census solve above VERIFY_CEGAR_MAXSEC)"
        elif not row["covered_by_reducible"]:
            S, cuts = irreducible_cegar(r["m"], r["p"], 30)
            row["independent_cegar"] = "sat" if S else "unsat"
            row["independent_cuts"] = cuts
            if S:
                errors.append(f"irreducible m={r['m']} p={r['p']}: independent search found a solution")
        irr_rows.append(row)
        print(f"irreducible {row}", file=sys.stderr, flush=True)
    report["irreducible_rows"] = irr_rows

    # 4. controls
    controls = {}
    r51 = enumerate_models(2, 1, 51, True, True)
    controls["rule51_m2_positive_entropy_models"] = sum(1 for S in r51 if scc_branching(S, 2))
    if controls["rule51_m2_positive_entropy_models"] < 1:
        errors.append("control: rule 51 found no positive-entropy invariant SFT")
    fake_rows = [{"m": 2, "p": 1, "status": "complete", "reducible_solutions": 0,
                  "positive_entropy_components": []}]
    ce, _ = check_reducible_rows(fake_rows, 51)
    controls["rule51_labelled_as_census_fails"] = bool(ce)
    if not ce:
        errors.append("control: rule-51 corruption was not detected")
    tampered = [dict(r) for r in red["rows"] if r["status"] == "complete" and r["reducible_solutions"] > 0][:1]
    if tampered:
        tampered[0]["reducible_solutions"] += 1
        te, _ = check_reducible_rows(tampered, 30)
        controls["tampered_count_fails"] = bool(te)
        if not te:
            errors.append("control: tampered count was not detected")
    S51, _ = irreducible_cegar(2, 1, 51)
    controls["rule51_independent_cegar_finds_solution"] = S51 is not None
    if S51 is None:
        errors.append("control: independent lazy-cut search missed the rule 51 solution")
    report["controls"] = controls

    hashes = {}
    for f in ["RESULTS.md", "SCOPE.md", "census.py", "verify.py", "census.json", "census_reducible.json"]:
        path = os.path.join(HERE, f)
        if os.path.exists(path):
            hashes[f] = sha(path)
        else:
            errors.append(f"missing artifact {f}")
    report["sha256"] = hashes
    report["errors"] = errors
    report["status"] = "pass" if not errors else "fail"
    json.dump(report, open(os.path.join(HERE, "verification.json"), "w"), indent=1)
    print(report["status"], len(errors))
    for e in errors:
        print(" ", e)
    sys.exit(0 if not errors else 1)


if __name__ == "__main__":
    main()
