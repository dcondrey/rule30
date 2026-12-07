"""Character decomposition of the guarded-lift kept fraction (see SCOPE.md in this directory).

For every column q of every listed layer this computes the fibre mass nu_q on the four lifts, in the
column's own pair labels (x = 2a+b, z = x^2), and checks exactly:

  V1  every route permutation and local map is one of the 8 affine maps (a,b) -> (a+tb+e, b+c);
  V2  kept_q = (|nu_q| + <beta_q, s_q>)/2, beta_q = (sum nu (-1)^a, sum nu (-1)^(a+b)), s_q the guard's
      signed unit vector;
  V3  nu is carried along every cycle edge by the edge's permutation, so beta by rho(edge);
  V4  beta_q is fixed by rho of the column's own monodromy;
  V5  the column masses and kept masses equal cap18_survivor_mass.column_masses (imported, unchanged).

It writes per-column data (nu_q, accepted set, class) so verify.py can re-derive every layer number.
Reads only; imports cap18_survivor_mass.load/column_masses unchanged.

    uv run --no-project python group_extension_decomposition.py
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT))

from functools import lru_cache  # noqa: E402
import numpy as np  # noqa: E402

import cap18_survivor_mass  # noqa: E402
from cap18_survivor_mass import column_masses, load  # noqa: E402
from cap18_four_sheet_propagation import monodromy_class  # noqa: E402
from guarded_two_block_lift_statistics import compose, image  # noqa: E402
from cap18_entry_supply import inverse  # noqa: E402

cap18_survivor_mass.orbits = lru_cache(maxsize=None)(cap18_survivor_mass.orbits)

RUNS = {
    "index15": [("capacity18-guarded-base4.json", range(5, 16)), ("capacity18-guarded-19.json", range(16, 20))],
    "index5_control": [("capacity18-guarded-i05b4.json", range(0, 100))],
    "index27_control": [("capacity18-guarded-i27.json", range(0, 100))],
}


def pack(f):
    return sum(f(x) << (2*x) for x in range(4))


GROUP = {pack(lambda x, t=t, e=e, c=c: ((((x >> 1) ^ (t & x) ^ e) & 1) << 1) | ((x & 1) ^ c)): (t, e, c)
         for t in (0, 1) for e in (0, 1) for c in (0, 1)}
assert len(GROUP) == 8


def chi(x):
    a, b = x >> 1, x & 1
    return (1 - 2*a, 1 - 2*(a ^ b))


def rho(p):
    """2x2 matrix R with chi(p(x)) = R chi(x) for all x; asserted to exist and be a signed permutation."""
    c0, c1 = chi(image(p, 0)), chi(image(p, 1))
    # chi(0) = (1,1), chi(1) = (1,-1); R = [c0 c1] * inv([[1,1],[1,-1]]) = [c0 c1] * [[1,1],[1,-1]]/2
    r = [[(c0[i] + c1[i]) // 2, (c0[i] - c1[i]) // 2] for i in range(2)]
    for x in range(4):
        cx, cy = chi(x), chi(image(p, x))
        assert tuple(r[i][0]*cx[0] + r[i][1]*cx[1] for i in range(2)) == cy
    assert all(sorted(map(abs, row)) == [0, 1] for row in r) and {abs(r[0][0]), abs(r[1][0])} == {0, 1}
    return r


def apply(r, v):
    return tuple(r[i][0]*v[0] + r[i][1]*v[1] for i in range(2))


def beta(nu):
    return (sum(nu[x]*chi(x)[0] for x in range(4)), sum(nu[x]*chi(x)[1] for x in range(4)))


GUARD_SIGN = {frozenset({0, 1}): (1, 0), frozenset({2, 3}): (-1, 0), frozenset({0, 3}): (0, 1),
              frozenset({1, 2}): (0, -1)}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def analyse(layer, reference_columns):
    for p in {int(v) for v in layer["_perms"]}:
        assert p in GROUP, "V1: a route map is outside the affine dihedral group"
    columns, edges_checked = [], 0
    nus = []
    for i, _ in enumerate(layer["old"]):
        cycle = layer["cycles"][layer["cycle_of"][i]]
        transport = cycle["transport"][layer["position"][i]]
        weight = Fraction(1, layer["period"]*cycle["length"])
        start = [Fraction(0)]*4
        for pairs in cycle["phases"].values():
            for x, m in enumerate(cap18_survivor_mass.spread(pairs, cycle["monodromy"], weight)):
                start[x] += m
        nu = [Fraction(0)]*4
        for x in range(4):
            nu[image(transport, x)] = start[x]
        nus.append(nu)
    for ci, cycle in enumerate(layer["cycles"]):
        members = cycle["members"]
        for k, i in enumerate(members):
            j = members[(k+1) % len(members)]
            # transport[k+1] = perm(member k) o transport[k]; the closing edge is monodromy o transport[k]^-1
            after = cycle["transport"][k+1] if k+1 < len(members) else cycle["monodromy"]
            edge = compose(after, inverse(cycle["transport"][k]))
            assert edge in GROUP
            moved = [Fraction(0)]*4
            for x in range(4):
                moved[image(edge, x)] = nus[i][x]
            assert moved == nus[j], "V3: fibre mass not carried by the edge permutation"
            assert apply(rho(edge), beta(nus[i])) == beta(nus[j]), "V3: beta not carried by rho"
            edges_checked += 1
    for i, nu in enumerate(nus):
        cycle = layer["cycles"][layer["cycle_of"][i]]
        transport = cycle["transport"][layer["position"][i]]
        local_monodromy = compose(transport, compose(cycle["monodromy"], inverse(transport)))
        b = beta(nu)
        assert apply(rho(local_monodromy), b) == b, "V4: beta not fixed by the column monodromy"
        accepted = layer["accepted"][i]
        s = GUARD_SIGN[accepted]
        total, kept = sum(nu), sum(nu[x] for x in accepted)
        assert 2*kept == total + b[0]*s[0] + b[1]*s[1], "V2: kept != (total + <beta,s>)/2"
        ref = reference_columns[i]
        assert ref["total"] == total and ref["kept"] == kept, "V5: disagrees with column_masses"
        assert ref["class"] == monodromy_class(cycle["monodromy"])
        columns.append({"nu": [str(v) for v in nu], "accepted": sorted(accepted), "class": ref["class"]})
    return columns, edges_checked


def layer_summary(columns):
    mu = kept = s_mass = bias_inf = align = Fraction(0)
    zero_cols = 0
    for c in columns:
        nu = [Fraction(v) for v in c["nu"]]
        b = beta(nu)
        s = GUARD_SIGN[frozenset(c["accepted"])]
        t = sum(nu)
        mu += t
        kept += sum(nu[x] for x in c["accepted"])
        bias_inf += max(abs(b[0]), abs(b[1]))
        align += b[0]*s[0] + b[1]*s[1]
        s_mass += t if c["class"] in ("center", "rotation") else 0
        zero_cols += sum(nu[x] for x in c["accepted"]) == 0
    return {"mu_old": str(mu), "kept_mass": str(kept), "kept_fraction": str(kept/mu),
            "kept_fraction_float": float(kept/mu), "haar_prediction": "1/2",
            "deviation_from_half": float(kept/mu - Fraction(1, 2)),
            "s_n": float(s_mass/mu), "bias_budget_b_n": str(bias_inf/mu), "bias_budget_float": float(bias_inf/mu),
            "alignment_A_n": (str(align/bias_inf) if bias_inf else None),
            "alignment_float": (float(align/bias_inf) if bias_inf else None),
            "columns": len(columns), "columns_keeping_zero": zero_cols}


def main():
    started = time.monotonic()
    out = {"schema": "rule30.cap18-idx15-group-extension.v1", "families": {}, "inputs_sha256": {},
           "source_sha256": {n: sha(PARENT/n) for n in ("cap18_survivor_mass.py", "cap18_entry_supply.py",
                                                        "cap18_four_sheet_propagation.py",
                                                        "guarded_two_block_lift_statistics.py")}}
    out["source_sha256"][Path(__file__).name] = sha(Path(__file__))
    per_column = {}
    for family, runs in RUNS.items():
        rows = []
        per_column[family] = {}
        for name, depths in runs:
            manifest = json.loads((PARENT/name).read_text())
            out["inputs_sha256"][name] = sha(PARENT/name)
            config = manifest["config"]
            periods = [manifest["base"]["first_count"]]+[s["first_count"] for s in manifest["layers"]]
            for spec, old_period in zip(manifest["layers"], periods):
                if spec["depth"] not in depths:
                    continue
                t0 = time.monotonic()
                certified = {}
                for kind in ("routes", "cover", "entries"):
                    p = spec["files"][kind]["path"]
                    certified[p] = sha(PARENT/p)
                    out["inputs_sha256"][p] = certified[p]
                layer = load(PARENT, spec, old_period, config, certified)

                routes = np.fromfile(PARENT/spec["files"]["routes"]["path"], dtype="<u8").reshape(
                    -1, len(spec["files"]["routes"]["columns"]))
                layer["_perms"] = np.unique(np.concatenate([routes[:, 3], routes[:, 5]]))
                del routes
                reference, _ = column_masses(layer)
                columns, edges = analyse(layer, reference)
                summary = layer_summary(columns)
                summary.update({"layer": spec["depth"], "entry_type": layer["supply"], "edges_checked": edges,
                                "distinct_route_maps": len(layer["_perms"]), "seconds": round(time.monotonic()-t0, 1)})
                rows.append(summary)
                per_column[family][str(spec["depth"])] = columns
                print(f"{family} layer {spec['depth']:2d} {layer['supply']:10s} cols={len(columns):5d} "
                      f"k={summary['kept_fraction_float']:.4f} b={summary['bias_budget_float']:.4f} "
                      f"A={summary['alignment_float']} ({summary['seconds']}s)", flush=True)
                del layer
            rows.sort(key=lambda r: r["layer"])
        out["families"][family] = {"word": f"{config['prefix']}({config['body1']})^a{config['seam']}"
                                           f"({config['body2']})^b{config['suffix']}", "layers": rows}
    out["validation"] = {"V1_route_maps_in_dihedral_group": True, "V2_kept_equals_half_total_plus_pairing": True,
                         "V3_edge_transport": True, "V4_beta_fixed_by_column_monodromy": True,
                         "V5_matches_cap18_survivor_mass_column_masses": True}
    out["seconds"] = round(time.monotonic()-started, 1)
    (HERE/"per-column.json").write_text(json.dumps(per_column, separators=(",", ":"))+"\n")
    out["per_column_sha256"] = sha(HERE/"per-column.json")
    (HERE/"group-extension-decomposition.json").write_text(json.dumps(out, indent=1)+"\n")


if __name__ == "__main__":
    main()
