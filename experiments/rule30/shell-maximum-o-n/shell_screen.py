"""Shell-maximum screens for the Rule 30 centre column, with controls.

Pre-registered in RESULTS-shell-maximum-o-n.md section 0. Computes, for each
dyadic shell k, the exact integers

    M_k  = max_{0<=u<=2^k} |S_k(u)|,  S_k(u) = sum_{r<u} x_{2^k+r},
    u*   = first u attaining M_k,
    D_k  = S_k(2^k),
    I_k  = sum_{u=1}^{2^k} S_k(u)^2,

streaming each shell in chunks from a packed MSB-first bit source. Every
source is compared bit-for-bit with the others on their overlap before any
number is reported.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
from center_column import center_column  # noqa: E402
from p2_dyadic_shell_probe import integrated_prefix_energy  # noqa: E402

WDR = REPO / "experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
WDR_OFFSET = 239
WDR_BITS = 10**9
BAND = REPO / "experiments/attack-series/frontier_attack/a25_checkerboard_growth_extended/cache/band30_T33554432.bin"
BAND_ROWS = 1 << 25
WITNESS = "11011100110001011001001110101"
CHUNK = 1 << 24
K_MIN, K_MAX = 10, 28


def wdr_packed() -> np.ndarray:
    raw = np.memmap(WDR, dtype=np.uint8, mode="r")
    return raw[WDR_OFFSET : WDR_OFFSET + WDR_BITS // 8]


def band_bits() -> np.ndarray:
    rows = np.fromfile(BAND, dtype="<u4", count=BAND_ROWS)
    if rows.size != BAND_ROWS:
        raise SystemExit(f"band cache has {rows.size} rows, need {BAND_ROWS}")
    return ((rows >> 15) & 1).astype(np.uint8)


def shell_stats(signed_chunks) -> dict:
    """Exact running statistics over an iterable of int8 +-1 chunks."""
    base = 0
    best, best_u, energy, n = 0, 0, 0, 0
    for chunk in signed_chunks:
        run = np.cumsum(chunk, dtype=np.int64) + base
        absrun = np.abs(run)
        i = int(np.argmax(absrun))
        if int(absrun[i]) > best:
            best, best_u = int(absrun[i]), n + i + 1
        energy += int(np.dot(run, run))
        base = int(run[-1])
        n += chunk.size
    return {"length": n, "M": best, "u_star": best_u, "D": base, "I": energy}


def packed_shell_chunks(packed: np.ndarray, start: int, length: int):
    if start % 8 or length % 8:
        raise ValueError("shell must be byte aligned")
    for off in range(0, length, CHUNK):
        step = min(CHUNK, length - off)
        bits = np.unpackbits(packed[(start + off) // 8 : (start + off + step) // 8])
        yield bits.astype(np.int8) * 2 - 1


def array_shell_chunks(signed: np.ndarray, start: int, length: int):
    for off in range(0, length, CHUNK):
        yield signed[start + off : start + min(off + CHUNK, length)]


def sanity_against_reference() -> None:
    """The streaming kernel must agree with the archive's pure-Python energy."""
    rng = np.random.default_rng(12345)
    for length in (8, 64, 1000, 4096):
        values = rng.choice(np.array([-1, 1], dtype=np.int8), size=length)
        got = shell_stats([values[: length // 3], values[length // 3 :]])
        run = np.cumsum(values.astype(np.int64))
        assert got["I"] == integrated_prefix_energy(values.tolist())
        assert got["M"] == int(np.abs(np.concatenate(([0], run))).max())
        assert got["D"] == int(run[-1])
        assert abs(int(run[got["u_star"] - 1])) == got["M"]


def crosscheck(sim_path: pathlib.Path | None) -> dict:
    packed = wdr_packed()
    head = "".join(map(str, np.unpackbits(packed[:4])[:29]))
    if head != WITNESS:
        raise SystemExit("WDR prefix does not match the witness; wrong offset")
    wdr_head = np.unpackbits(packed[: BAND_ROWS // 8])
    band = band_bits()
    ref = np.frombuffer(center_column(1 << 16), dtype=np.uint8)
    out = {
        "wdr_vs_band_bits": int(BAND_ROWS),
        "wdr_vs_band_mismatches": int(np.count_nonzero(wdr_head != band)),
        "wdr_vs_center_column_py_bits": 1 << 16,
        "wdr_vs_center_column_py_mismatches": int(np.count_nonzero(wdr_head[: 1 << 16] != ref)),
        "wdr_used_sha256": hashlib.sha256(np.asarray(packed[: (1 << 29) // 8]).tobytes()).hexdigest(),
    }
    if sim_path is not None:
        sim = np.unpackbits(np.fromfile(sim_path, dtype=np.uint8))
        out["wdr_vs_center_sim_bits"] = int(sim.size)
        out["wdr_vs_center_sim_mismatches"] = int(np.count_nonzero(wdr_head[: sim.size] != sim))
    if any(v for key, v in out.items() if key.endswith("mismatches")):
        raise SystemExit(f"sources disagree: {out}")
    return out


def brownian_absmax_cdf(x: float) -> float:
    """P(sup_{[0,1]} |W| <= x), standard alternating theta series."""
    if x <= 0:
        return 0.0
    total = 0.0
    for n in range(200):
        m = 2 * n + 1
        total += (-1) ** n / m * math.exp(-(m * m) * math.pi**2 / (8 * x * x))
    return min(1.0, max(0.0, 4 / math.pi * total))


def ks_one_sample(sample: list[float], cdf) -> tuple[float, float]:
    xs = sorted(sample)
    n = len(xs)
    d = max(max((i + 1) / n - cdf(x), cdf(x) - i / n) for i, x in enumerate(xs))
    # Kolmogorov asymptotic tail with the Stephens small-n correction.
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * d
    p = 2 * sum((-1) ** (j - 1) * math.exp(-2 * j * j * lam * lam) for j in range(1, 101))
    return d, min(1.0, max(0.0, p))


BOUNDS = {
    "H1": lambda n: 1.0 * math.sqrt(n),
    "H2": lambda n: 2.0 * math.sqrt(n),
    "H3": lambda n: 3.0 * math.sqrt(n),
    "H4": lambda n: math.sqrt(2 * n * math.log(math.log(n))),
    "H5": lambda n: n**0.75,
}


def screens(rows: list[dict]) -> dict:
    """Kill verdicts. Partial rows can kill but are never counted as support."""
    verdict = {}
    for name, bound in BOUNDS.items():
        kills = [r["k"] for r in rows if r["M"] > bound(1 << r["k"])]
        verdict[name] = {"killed": bool(kills), "killing_k": kills}
    kills = [r["k"] for r in rows if not r["partial"] and r["I"] > (1 << r["k"]) ** 2.5]
    verdict["H6"] = {"killed": bool(kills), "killing_k": kills}
    return verdict


def annotate(stats: dict, k: int, partial: bool = False) -> dict:
    n = 1 << k
    return {
        "k": k,
        "partial": partial,
        **stats,
        "M_over_N": stats["M"] / n,
        "M_over_sqrtN": stats["M"] / math.sqrt(n),
        "u_star_over_N": stats["u_star"] / n,
        "I_over_N2": stats["I"] / n**2,
    }


def centre_rows() -> list[dict]:
    packed = wdr_packed()
    rows = [annotate(shell_stats(packed_shell_chunks(packed, 1 << k, 1 << k)), k) for k in range(K_MIN, K_MAX + 1)]
    tail = WDR_BITS - (1 << 29)
    tail -= tail % 8
    rows.append(annotate(shell_stats(packed_shell_chunks(packed, 1 << 29, tail)), 29, partial=True))
    return rows


def rule90_centre(steps: int) -> np.ndarray:
    off = steps + 2
    row = 1 << off
    out = np.zeros(steps, dtype=np.uint8)
    for t in range(steps):
        out[t] = (row >> off) & 1
        row = (row << 1) ^ (row >> 1)
    return out


def control_rows(kmax: int) -> dict:
    total = 1 << (kmax + 1)
    rng = np.random.default_rng(0)
    signed = {
        "all_zero_fixed_point": -np.ones(total, dtype=np.int8),
        "rule90_single_seed": rule90_centre(1 << 13).astype(np.int8) * 2 - 1,
        "iid_fair_seed0": rng.choice(np.array([-1, 1], dtype=np.int8), size=total),
    }
    saw = np.empty(total, dtype=np.int8)
    biased = np.empty(total, dtype=np.int8)
    saw[:2] = (1, 1)
    biased[:2] = (1, 1)
    rng_b = np.random.default_rng(1)
    for k in range(1, kmax + 1):
        n = 1 << k
        saw[n : n + n // 2], saw[n + n // 2 : 2 * n] = 1, -1
        biased[n : 2 * n] = np.where(rng_b.random(n) < 0.5 + 1.0 / max(k, 3), 1, -1)
    signed["shell_balanced_sawtooth"] = saw
    signed["biased_half_plus_1_over_k"] = biased

    out = {}
    for name, x in signed.items():
        top = min(kmax, int(math.log2(x.size)) - 1)
        rows = [annotate(shell_stats(array_shell_chunks(x, 1 << k, 1 << k)), k) for k in range(K_MIN, top + 1)]
        out[name] = {"rows": rows, "screens": screens(rows)}
    r90 = signed["rule90_single_seed"]
    out["rule90_single_seed"]["centre_ones_at_t_ge_1"] = int(np.count_nonzero(r90[1:] == 1))
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sim", type=pathlib.Path, help="packed output of center_sim.c")
    parser.add_argument("--control-kmax", type=int, default=24)
    parser.add_argument("--out", type=pathlib.Path, default=HERE / "shell-screen.json")
    args = parser.parse_args()

    sanity_against_reference()
    report = {"crosscheck": crosscheck(args.sim)}
    rows = centre_rows()
    full = [r for r in rows if not r["partial"]]
    for r in full:
        if not (r["M"] ** 3 <= 8 * r["I"] <= 8 * r["length"] * r["M"] ** 2):
            raise SystemExit(f"energy inequalities fail on shell {r['k']}")
    report["centre"] = rows
    report["centre_screens"] = screens(rows)
    d, p = ks_one_sample([r["M_over_sqrtN"] for r in full], brownian_absmax_cdf)
    report["H7_ks"] = {"n": len(full), "D": d, "p": p, "killed": p < 0.01}
    report["controls"] = control_rows(args.control_kmax)
    args.out.write_text(json.dumps(report, indent=1) + "\n")

    print(json.dumps(report["crosscheck"], indent=1))
    print(" k  partial          M      u*/N           D                I      M/N   M/sqrtN   I/N^2")
    for r in rows:
        print(f"{r['k']:2d} {str(r['partial']):>8} {r['M']:10d} {r['u_star_over_N']:9.4f} {r['D']:11d} "
              f"{r['I']:16d} {r['M_over_N']:.2e} {r['M_over_sqrtN']:8.4f} {r['I_over_N2']:7.4f}")
    print("centre screens:", json.dumps(report["centre_screens"]))
    print("H7:", json.dumps(report["H7_ks"]))
    for name, c in report["controls"].items():
        last = c["rows"][-1]
        print(f"control {name}: k<= {last['k']} M/N={last['M_over_N']:.4f} "
              f"killed={[h for h, v in c['screens'].items() if v['killed']]}"
              + (f" ones_t>=1={c['centre_ones_at_t_ge_1']}" if "centre_ones_at_t_ge_1" in c else ""))


if __name__ == "__main__":
    main()
