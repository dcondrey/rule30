"""Finite coherent-frequency search; no asymptotic spectral claim.

Run: uv run --offline --no-project python experiments/rule30/fundamental_frequency_audit.py
Optional plot: add --plot in an environment with matplotlib.
Candidates and sample sizes are fixed below, before inspecting results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "overnight-arms/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
N_MAX = 1 << 20
DISCOVERY_N = 1 << 18
# Convention: constants interpreted as cycles/update, modulo integer aliases.
# No rescaling, reciprocal search, frequency fitting, or candidate replacement.
CANDIDATES = {
    "quarter": 1 / 4,
    "third": 1 / 3,
    "half": 1 / 2,
    "pi": math.pi % 1,
    "e": math.e % 1,
    "golden_ratio": ((1 + math.sqrt(5)) / 2) % 1,
    "sqrt2": math.sqrt(2) % 1,
    "fine_structure": 0.0072973525643,
}


def independently_check_prefix(bits):
    row = 1
    for t in range(8192):
        assert int(bits[t]) == ((row >> t) & 1)
        row = (row << 2) ^ ((row << 1) | row)
    occupied = {0}
    for t in range(257):
        assert int(bits[t]) == int(0 in occupied)
        occupied = {
            i for i in range(-t - 1, t + 2)
            if (30 >> (4 * int(i - 1 in occupied)
                       + 2 * int(i in occupied) + int(i + 1 in occupied))) & 1
        }


def extraction_identity_checks():
    """Check the full nonlinear identity at four exact complex multipliers."""
    cases = 0
    for lam in (1, -1, 1j, -1j):
        weights = [0, 1]
        for _ in range(10):
            weights.append((lam - 1) * weights[-1] - weights[-2])
        for word in range(512):
            x = {i - 2: (word >> i) & 1 for i in range(9)}
            current = successor = potential = 0
            for j in range(1, 9):
                left, mid, right = (x.get(j + offset, 0) for offset in (-1, 0, 1))
                successor += weights[j] * ((30 >> (4 * left + 2 * mid + right)) & 1)
                potential += weights[j] * mid
                correction = mid * right + 2 * left * mid + 2 * left * right - 2 * left * mid * right
                current += weights[j] * correction
            assert successor - lam * potential + current == x[0]
            cases += 1
        if lam == 1:
            assert weights == [0, 1, 0, -1] * 3
        if lam == -1:
            assert weights == [0] + [(-1) ** (j - 1) * j for j in range(1, 12)]
    return cases


def coefficient(signs, alpha, start=0):
    if alpha in (0, 0.25, 0.5):
        quarter_steps = int(4 * alpha)
        phases = np.array([1, -1j, -1, 1j])
        indices = (quarter_steps * np.arange(start, start + len(signs))) % 4
        return complex(np.mean(signs * phases[indices]))
    t = np.arange(start, start + len(signs), dtype=np.float64)
    return complex(np.mean(signs * np.exp(-2j * np.pi * np.remainder(t * alpha, 1))))


def value(z):
    return {"real": z.real, "imag": z.imag, "amplitude": abs(z)}


def maximum_grid_line(signs):
    n = len(signs)
    ft = np.fft.rfft(signs)
    energy = abs(ft[0]) ** 2 + abs(ft[-1]) ** 2 + 2 * np.sum(abs(ft[1:-1]) ** 2)
    assert abs(float(energy) / (n * n) - 1) < 1e-12
    index = 1 + int(np.argmax(abs(ft[1:])))
    return {"bin": index, "frequency": index / n, "amplitude": float(abs(ft[index]) / n)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    with SOURCE.open("rb") as handle:
        header = handle.read(239)
        packed = handle.read(N_MAX // 8)
    assert len(packed) == N_MAX // 8
    bits = np.unpackbits(np.frombuffer(packed, dtype=np.uint8), bitorder="big")
    independently_check_prefix(bits)
    signs = 2 * bits.astype(np.int8) - 1
    rng = np.random.default_rng(30)
    random_control = 2 * rng.integers(0, 2, N_MAX, dtype=np.int8) - 1
    t = np.arange(N_MAX, dtype=np.float64)
    oscillator = np.where(np.cos(2 * np.pi * np.remainder(t * CANDIDATES["golden_ratio"], 1)) >= 0, 1, -1)
    thue_morse = np.fromiter((1 - 2 * (j.bit_count() & 1) for j in range(N_MAX)), dtype=np.int8)
    rows = []
    for exponent in range(12, 21):
        n = 1 << exponent
        rows.append({
            "N": n,
            "center_ones": int(bits[:n].sum()),
            "dc": float(signs[:n].mean()),
            "fixed": {name: value(coefficient(signs[:n], alpha)) for name, alpha in CANDIDATES.items()},
            "random_fixed": {name: value(coefficient(random_control[:n], alpha)) for name, alpha in CANDIDATES.items()},
            "strongest_nonzero_fft_bin": maximum_grid_line(signs[:n]),
            "random_strongest_nonzero_fft_bin": maximum_grid_line(random_control[:n]),
            "golden_oscillator_amplitude": abs(coefficient(oscillator[:n], CANDIDATES["golden_ratio"])),
            "thue_morse_third_amplitude": abs(coefficient(thue_morse[:n], 1 / 3)),
            "thue_morse_third_exact_amplitude": (math.sqrt(3) / 2) ** exponent,
        })
        assert abs(rows[-1]["thue_morse_third_amplitude"] - rows[-1]["thue_morse_third_exact_amplitude"]) < 1e-9
    # Select five separated peaks using discovery data only; freeze their exact
    # bin frequencies before inspecting three subsequent disjoint blocks.
    spectrum = abs(np.fft.rfft(signs[:DISCOVERY_N]))
    chosen = []
    for k in np.argsort(spectrum[1:])[::-1] + 1:
        if all(abs(int(k) - old) > 4 for old in chosen):
            chosen.append(int(k))
        if len(chosen) == 5:
            break
    holdout = []
    for k in chosen:
        alpha = k / DISCOVERY_N
        blocks = [value(coefficient(signs[start:start + DISCOVERY_N], alpha, start))
                  for start in range(0, N_MAX, DISCOVERY_N)]
        assert abs(blocks[0]["amplitude"] - float(spectrum[k]) / DISCOVERY_N) < 1e-10
        holdout.append({"bin": k, "frequency": alpha, "blocks": blocks})
    # Finite calibration: a coherent irrational square wave has O(1) amplitude.
    assert abs(rows[-1]["golden_oscillator_amplitude"] - 2 / math.pi) < 1e-4
    assert coefficient(np.array([1, -1] * 128), 0) == 0
    assert abs(abs(coefficient(np.array([1, -1] * 128), 0.5)) - 1) < 1e-12
    result = {
        "status": "PASS",
        "scope": "Finite diagnostics at fixed candidate frequencies; no limiting frequency or absence theorem",
        "times": "0 through N-1 inclusive; signed bits 2*c_t-1",
        "definition": "C_N(alpha)=sum_t(2*c_t-1)*exp(-2*pi*i*alpha*t)/N",
        "source": {"path": str(SOURCE.relative_to(HERE.parent.parent)), "payload_offset_bytes": len(header),
                   "used_payload_sha256": hashlib.sha256(packed).hexdigest(),
                   "used_bits": N_MAX, "independent_packed_prefix_bits": 8192,
                   "independent_scalar_prefix_bits": 257, "full_payload_independently_recomputed": False},
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "candidate_recipe": "Constants as cycles/update modulo 1; fixed before computation, no rescaling or fitting",
        "fine_structure_source": "https://physics.nist.gov/cuu/pdf/all.pdf (2022 CODATA)",
        "fine_structure_standard_uncertainty": 1.1e-12,
        "fine_structure_amplitude_error_bound_one_standard_uncertainty": math.pi * (N_MAX - 1) * 1.1e-12,
        "candidates": CANDIDATES,
        "numpy_version": np.__version__, "random_control_seed": 30,
        "exact_extraction_identity_cases": extraction_identity_checks(),
        "records": rows, "discovery_block_length": DISCOVERY_N, "frozen_peak_holdout": holdout,
    }
    output = HERE / "fundamental-frequency-audit.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    if args.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(12, 6))
        sizes = [row["N"] for row in rows]
        for name in CANDIDATES:
            amplitudes = [row["fixed"][name]["amplitude"] for row in rows]
            axes[0].loglog(sizes, [a if a > 0 else np.nan for a in amplitudes], ".-", label=name)
        axes[0].loglog(sizes, [n ** -0.5 for n in sizes], "k--", label="1/sqrt(N): reference scale")
        axes[0].loglog(sizes, [row["golden_oscillator_amplitude"] for row in rows], "k-", label="golden-frequency oscillator control")
        axes[0].loglog(sizes, [row["thue_morse_third_amplitude"] for row in rows], "k:", label="Thue-Morse at 1/3: decaying peak")
        axes[0].set_xlabel("Prefix length N")
        axes[0].set_ylabel("Normalized coherent amplitude |C_N|")
        axes[0].set_title("Fixed frequencies in the Rule 30 center")
        axes[0].legend(fontsize=7, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.19))
        for peak in holdout:
            axes[1].plot(range(4), [b["amplitude"] for b in peak["blocks"]], "o-", label=f"{peak['frequency']:.6f}")
        axes[1].set_xticks(range(4), ["discovery", "next block", "third block", "fourth block"])
        axes[1].set_ylabel("Coherent amplitude at frozen discovery frequency")
        axes[1].set_title("Five discovery peaks: disjoint blocks of 262,144 bits")
        axes[1].legend(title="Cycles/update", fontsize=8)
        for axis in axes:
            axis.grid(alpha=0.2)
        fig.suptitle("Finite frequency search; no claim about the infinite trace")
        fig.text(0.02, 0.015, "At N=4096, the 1/2 coefficient is exactly zero (omitted on log axis).", fontsize=7)
        fig.tight_layout(rect=(0, 0.035, 1, 1))
        fig.savefig(HERE / "fundamental-frequency-audit.png", dpi=170)
        plt.close(fig)
    print(json.dumps({"status": result["status"], "last": rows[-1], "holdout": holdout}, indent=2))


if __name__ == "__main__":
    main()
