"""Independent re-check of group-extension-decomposition.json from its saved per-column data.

Does not import the analysis script or any lift loader. Re-derives, from per-column.json alone:
  - every layer's mu, kept mass, kept fraction, bias budget b_n and alignment A_n;
  - the pairing identity 2*kept = total + <beta, s> on every column, with beta and s computed from bits;
  - mass carried between consecutive layers (kept mass of layer d = mu of layer d+1);
and cross-checks index 15 against independently computed committed artifacts:
  - cap18-survivor-mass.json mass_by_depth (lifetime census, exact) for depths 4..16;
  - cap18-mass-census-23.json mu_19 (grid census, exact);
  - cap18-self-sufficient-share.json kept fractions and s_n (6 decimals) for the index 5 and 27 controls.
Also re-proves the representation facts over the 8 affine maps by enumeration.

Corruption controls (must fail): a copy with one column's accepted line swapped, and one with one fibre mass
changed, are re-run through the same checks.

    uv run --no-project python verify.py
"""
from __future__ import annotations

import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
HALF = Fraction(1, 2)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bits(x):
    return x >> 1, x & 1  # pair label x = 2a + b; z adds 1 to a


def affine(t, e, c):
    return lambda x: ((bits(x)[0] ^ (t & bits(x)[1]) ^ e) << 1) | (bits(x)[1] ^ c)


def representation_facts():
    """rho(g) for the 8 maps from the closed form; fixed-space dimension per conjugacy class."""
    facts = {}
    for t in (0, 1):
        for e in (0, 1):
            for c in (0, 1):
                g = affine(t, e, c)
                assert sorted(g(x) for x in range(4)) == [0, 1, 2, 3], "not a bijection"
                s1, s2 = (-1)**e, (-1)**(e+c)
                # chi1(gx) = s1 * (chi1 if t=0 else chi2)(x); chi2(gx) = s2 * (chi2 if t=0 else chi1)(x)
                r = [[s1, 0], [0, s2]] if t == 0 else [[0, s1], [s2, 0]]
                for x in range(4):
                    a, b = bits(x)
                    ga, gb = bits(g(x))
                    v = ((-1)**a, (-1)**(a ^ b))
                    assert (r[0][0]*v[0]+r[0][1]*v[1], r[1][0]*v[0]+r[1][1]*v[1]) == ((-1)**ga, (-1)**(ga ^ gb))
                order = next(k for k in (1, 2, 4) if all(_power(g, k)(x) == x for x in range(4)))
                fixed_pts = sum(g(x) == x for x in range(4))
                cls = ("identity" if order == 1 else "rotation" if order == 4 else
                       "center" if (t, e, c) == (0, 1, 0) else
                       "fixing_reflection" if fixed_pts == 2 else "free_reflection")
                # dim of {v : r v = v}
                m = [[r[0][0]-1, r[0][1]], [r[1][0], r[1][1]-1]]
                rank = 0 if all(v == 0 for row in m for v in row) else (2 if m[0][0]*m[1][1]-m[0][1]*m[1][0] else 1)
                facts.setdefault(cls, set()).add(2-rank)
    assert facts == {"identity": {2}, "center": {0}, "rotation": {0}, "fixing_reflection": {1},
                     "free_reflection": {1}}, facts
    return {k: sorted(v)[0] for k, v in facts.items()}


def _power(g, k):
    def h(x):
        for _ in range(k):
            x = g(x)
        return x
    return h


def recompute(per_column):
    out = {}
    for family, layers in per_column.items():
        rows = {}
        for depth, columns in layers.items():
            mu = kept = bias = align = s_mass = Fraction(0)
            for c in columns:
                nu = [Fraction(v) for v in c["nu"]]
                acc = c["accepted"]
                assert len(acc) == 2 and sorted(acc) in ([0, 1], [2, 3], [0, 3], [1, 2]), "not a guard line"
                assert all(v >= 0 for v in nu)
                beta = (sum(nu[x]*(-1)**bits(x)[0] for x in range(4)),
                        sum(nu[x]*(-1)**(bits(x)[0] ^ bits(x)[1]) for x in range(4)))
                # guard sign: the character equal to +1 on the accepted line
                s = next(sv for sv in ((1, 0), (-1, 0), (0, 1), (0, -1))
                         if all(sv[0]*(-1)**bits(x)[0] + sv[1]*(-1)**(bits(x)[0] ^ bits(x)[1]) == 1 for x in acc))
                k = sum(nu[x] for x in acc)
                assert 2*k == sum(nu) + beta[0]*s[0] + beta[1]*s[1], "pairing identity"
                mu += sum(nu)
                kept += k
                bias += max(abs(beta[0]), abs(beta[1]))
                align += beta[0]*s[0] + beta[1]*s[1]
                if c["class"] in ("center", "rotation"):
                    assert beta == (0, 0), "z/rotation column with nonzero bias"
                    s_mass += sum(nu)
                if c["class"] in ("fixing_reflection", "free_reflection"):
                    assert beta[0] == 0 or beta[1] == 0 or abs(beta[0]) == abs(beta[1]), "reflection bias off its axis"
            rows[int(depth)] = {"mu": mu, "kept": kept, "k": kept/mu, "b": bias/mu,
                                "A": (align/bias if bias else None), "s": s_mass/mu}
        ds = sorted(rows)
        for d in ds:
            if d+1 in rows:
                assert rows[d]["kept"] == rows[d+1]["mu"], f"{family}: mass not carried {d}->{d+1}"
        out[family] = rows
    return out


def check(per_column, summary):
    rows = recompute(per_column)
    for family, fam in summary["families"].items():
        for r in fam["layers"]:
            mine = rows[family][r["layer"]]
            assert str(mine["k"]) == r["kept_fraction"] and str(mine["b"]) == r["bias_budget_b_n"]
            assert str(mine["mu"]) == r["mu_old"]
    committed = json.loads((PARENT/"cap18-survivor-mass.json").read_text())["mass_by_depth"]
    idx = rows["index15"]
    for d, r in idx.items():
        n = d-1
        if str(n) in committed:
            assert r["mu"] == Fraction(committed[str(n)]), f"index15 mu_{n} differs from lifetime census"
        if str(d) in committed:
            assert r["kept"] == Fraction(committed[str(d)]), f"index15 mu_{d} differs from lifetime census"
    grid = json.loads((PARENT/"cap18-mass-census-23.json").read_text())["predictions"]["P1_P2_kept_fraction_band"]
    assert idx[19]["kept"] == Fraction(grid["19"]["mu"]) and idx[19]["k"] == Fraction(grid["19"]["kept_fraction_exact"])
    share = {f["manifest"]: f for f in json.loads((PARENT/"cap18-self-sufficient-share.json").read_text())["families"]}
    for family, manifest in (("index5_control", "capacity18-guarded-i05b4.json"),
                             ("index27_control", "capacity18-guarded-i27.json"),
                             ("index15", "capacity18-guarded-19.json")):
        for d, r in rows[family].items():
            if str(d) in share[manifest]["kept_fraction"]:
                assert abs(float(r["k"]) - share[manifest]["kept_fraction"][str(d)]) < 1e-6, f"{family} k_{d}"
            if str(d-1) in share[manifest]["s_n"]:
                assert abs(float(r["s"]) - share[manifest]["s_n"][str(d-1)]) < 1e-6, f"{family} s_{d-1}"
    # control conclusions: the empty layer has k = 0, which forces b = 1 and A = -1
    for family, empty in (("index5_control", 23), ("index27_control", 16)):
        r = rows[family][empty]
        assert r["k"] == 0 and r["b"] == 1 and r["A"] == -1, f"{family} empty-layer signature"
        assert max(rows[family]) == empty
    for d, r in idx.items():
        assert r["k"] > 0 and r["b"] < 1, f"index15 layer {d}: b_n reaches 1"
        assert abs(r["k"]-HALF) <= r["b"]/2
    return rows


def main():
    per_column = json.loads((HERE/"per-column.json").read_text())
    summary = json.loads((HERE/"group-extension-decomposition.json").read_text())
    assert summary["per_column_sha256"] == sha(HERE/"per-column.json")
    facts = representation_facts()
    rows = check(per_column, summary)

    controls = {}
    bad = copy.deepcopy(per_column)
    col = bad["index15"]["16"][0]
    col["accepted"] = {(0, 1): [2, 3], (2, 3): [0, 1], (0, 3): [1, 2], (1, 2): [0, 3]}[tuple(col["accepted"])]
    bad_nu = copy.deepcopy(per_column)
    first = bad_nu["index15"]["16"][0]
    j = next(i for i, v in enumerate(first["nu"]) if Fraction(v) > 0)
    first["nu"][j] = str(Fraction(first["nu"][j])*2)
    for name, data in (("swapped_guard_line", bad), ("doubled_fibre_mass", bad_nu)):
        try:
            check(data, summary)
            controls[name] = "PASSED (control failed to detect corruption)"
        except AssertionError as exc:
            controls[name] = f"rejected: {exc}"
    assert all(v.startswith("rejected") for v in controls.values()), controls

    files = ["RESULTS.md", "SCOPE.md", "group-extension-decomposition.json", "per-column.json",
             "group_extension_decomposition.py", "verify.py"]
    result = {
        "status": "pass",
        "representation_fixed_space_dimension_by_class": facts,
        "index15_layers": {str(d): {"k": str(r["k"]), "b_n": str(r["b"]), "A_n": str(r["A"]), "s_n": float(r["s"])}
                           for d, r in sorted(rows["index15"].items())},
        "index15_max_bias_budget": float(max(r["b"] for r in rows["index15"].values())),
        "controls_empty_layer": {f: {"layer": max(rows[f]), "k": "0", "b_n": "1", "A_n": "-1"}
                                 for f in ("index5_control", "index27_control")},
        "corruption_controls": controls,
        "sha256": {f: sha(HERE/f) for f in files if (HERE/f).exists()},
        "committed_cross_check_sha256": {f: sha(PARENT/f) for f in (
            "cap18-survivor-mass.json", "cap18-mass-census-23.json", "cap18-self-sufficient-share.json")},
    }
    (HERE/"verification.json").write_text(json.dumps(result, indent=1)+"\n")
    print(json.dumps({k: result[k] for k in ("status", "index15_max_bias_budget", "corruption_controls")}, indent=1))


if __name__ == "__main__":
    main()
