"""Relay-buffer theorem check: every E^m(z) settles, for all m, for every z below 2^W.

State (j, v) means the row is E^j(v), E(v) = 50 + 128 v (prepend P = 0100110).
Absorbed process: v even -> G v;  v odd -> 90 + 128 (G v XOR q(v)) and j -> j - 1.
F(z) = number of absorbed faults before v enters lift(S20) or some C_m.
Claim: m >= F(z)  =>  N(E^m z) = 0; m < F(z) is finitely many seeds, simulated to entry.
Also: independent locality check of the identity on all y < 2^12 (cells 1..11 of G(E y) depend
on y bits 0..7 only; cells >= 12 equal G(y) cells >= 5 because the drive reaches 4 inner cells).
"""
import json, sys
from multiprocessing import Pool
from dev_lib import G, certified, orbit


def q(y):
    if y % 16 == 9:
        return 5
    if y % 32 == 17:
        return 7
    if y % 16 == 15 and y & 48:
        return 4
    return 6


def E(y):
    return 50 + 128 * y


def absorbed(z, kmax=6000):
    v, F, faults = z, 0, []
    for k in range(kmax):
        if certified(v) is not None:
            return F, k, faults
        if v & 1:
            v = 90 + 128 * (G(v) ^ q(v))
            F += 1
            faults.append(k)
        else:
            v = G(v)
    return None, None, faults


def N(y):
    rows, k, c = orbit(y)
    return None if k is None else sum(r & 1 for r in rows), k


def work(rng):
    lo, hi, direct_m = rng
    agg = dict(fail_abs=[], fail_below=[], fail_check=[], Fh={}, joint={}, argmaxF=[], maxF=-1,
               max_abs_entry=0, max_entry_below=0, F_gt_Nz=0, F_lt_Nz=0)
    for z in range(lo, hi):
        F, k, faults = absorbed(z)
        if F is None:
            agg["fail_abs"].append(z)
            continue
        Nz = N(z)[0]
        below = [N(E_m(z, m)) for m in range(F)]
        check = [N(E_m(z, m))[0] for m in range(F, F + direct_m)]
        if any(n is None for n, _ in below):
            agg["fail_below"].append(z)
        if any(c != 0 for c in check):
            agg["fail_check"].append(z)
        agg["Fh"][F] = agg["Fh"].get(F, 0) + 1
        key = f"{Nz},{F}"
        agg["joint"][key] = agg["joint"].get(key, 0) + 1
        if F > agg["maxF"]:
            agg["maxF"], agg["argmaxF"] = F, [z]
        elif F == agg["maxF"]:
            agg["argmaxF"].append(z)
        agg["max_abs_entry"] = max(agg["max_abs_entry"], k)
        agg["max_entry_below"] = max([agg["max_entry_below"]] + [kk for _, kk in below])
        agg["F_gt_Nz"] += F > Nz
        agg["F_lt_Nz"] += F < Nz
    return agg


def E_m(z, m):
    for _ in range(m):
        z = E(z)
    return z


def identity_check(B=12):
    bad = 0
    for y in range(1 << B):
        rhs = E(G(y)) if y % 2 == 0 else 90 + 128 * (G(y) ^ q(y))
        bad += G(E(y)) != rhs
    return bad


if __name__ == "__main__":
    W = int(sys.argv[1])
    dm = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    chunks = [(a, min(a + 2048, 1 << W), dm) for a in range(0, 1 << W, 2048)]
    T = dict(fail_abs=[], fail_below=[], fail_check=[], Fh={}, joint={}, argmaxF=[], maxF=-1,
             max_abs_entry=0, max_entry_below=0, F_gt_Nz=0, F_lt_Nz=0)
    with Pool(3) as p:
        for a in p.imap_unordered(work, chunks):
            for key in ("fail_abs", "fail_below", "fail_check"):
                T[key].extend(a[key])
            for key in ("Fh", "joint"):
                for kk, v in a[key].items():
                    T[key][kk] = T[key].get(kk, 0) + v
            if a["maxF"] > T["maxF"]:
                T["maxF"], T["argmaxF"] = a["maxF"], list(a["argmaxF"])
            elif a["maxF"] == T["maxF"]:
                T["argmaxF"].extend(a["argmaxF"])
            for key in ("max_abs_entry", "max_entry_below"):
                T[key] = max(T[key], a[key])
            T["F_gt_Nz"] += a["F_gt_Nz"]
            T["F_lt_Nz"] += a["F_lt_Nz"]
    out = dict(W=W, identity_failures_y_lt_4096=identity_check(),
               n_absorbed_not_entering=len(T["fail_abs"]), absorbed_not_entering=sorted(T["fail_abs"])[:20],
               below_not_entering=sorted(T["fail_below"])[:20], direct_check_m_F_to_F_plus=dm,
               direct_check_failures=sorted(T["fail_check"])[:20], F_hist=dict(sorted(T["Fh"].items())),
               maxF=T["maxF"], argmaxF=sorted(T["argmaxF"])[:10], max_absorbed_entry=T["max_abs_entry"],
               max_entry_below=T["max_entry_below"],
               joint_Nz_F=dict(sorted(T["joint"].items(), key=lambda t: -t[1])[:40]),
               F_gt_Nz=T["F_gt_Nz"], F_lt_Nz=T["F_lt_Nz"])
    print(json.dumps(out, indent=1))
    with open(f"dev_relay_buffer_W{W}.json", "w") as f:
        json.dump(out, f, indent=1)
