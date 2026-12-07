"""Calibrated finite Fourier diagnostics for the actual Rule 30 residual.

Run with: uv run --with numpy --with matplotlib this_file.py
Finite periodograms do not determine infinite spectral type. All data use
times 1,...,T, keeping the original residual definition and dyadic lengths.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from duhamel_edge_audit import scalar_rows


def seed_center(horizon: int) -> np.ndarray:
    """Exact expanding packed row: bit j represents position j-t at time t."""
    center = np.empty(horizon + 1, dtype=np.int8)
    row = 1
    for t in range(horizon + 1):
        center[t] = (row >> t) & 1
        row = (row << 2) ^ ((row << 1) | row)
    reference = scalar_rows(30, 128)
    assert list(center[:129]) == [int(0 in row) for row in reference]
    return center


def masses(spectrum: np.ndarray, length: int) -> np.ndarray:
    result = np.abs(spectrum) ** 2 / (len(spectrum) * length)
    assert abs(float(result.sum()) - 1) < 1e-12
    return result


def bins(mass: np.ndarray, count: int) -> np.ndarray:
    # Common irrational offset gives nested partitions and avoids the known
    # periodic control's atom at 1/2 lying on a bin boundary.
    start = int(np.ceil((np.sqrt(2) - 1) * len(mass)))
    return np.roll(mass, -start).reshape(count, len(mass) // count).sum(axis=1)


def plot_periodograms(a_fft, b_fft, n: int, path: Path) -> None:
    grid = len(a_fft)
    frequencies = np.arange(grid) / grid
    selected = frequencies <= 0.5
    cross = a_fft * np.conjugate(b_fft) / n
    fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
    for axis, values, label, color in (
        (axes[0], np.abs(a_fft) ** 2 / n, "Thue–Morse signs", "#285fbb"),
        (axes[1], np.abs(b_fft) ** 2 / n, "Actual residual signs", "#be4141"),
    ):
        axis.plot(frequencies[selected], values[selected], lw=0.45, color=color)
        axis.set_yscale("symlog", linthresh=1e-3)
        axis.set_ylabel("Periodogram density")
        axis.set_title(label, loc="left")
    axes[2].plot(frequencies[selected], cross.real[selected], lw=0.45, color="#713e97")
    axes[2].set_yscale("symlog", linthresh=1e-3)
    axes[2].set_ylabel("Signed cross density")
    axes[2].set_title("Real cross-spectrum: retain phase cancellation", loc="left")
    axes[2].set_xlabel("Frequency (cycles per time step); displayed half of full spectrum")
    fig.suptitle(f"Rule 30 residual, times 1…{n:,}\nFinite periodograms; no spectral-type inference")
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def plot_affinity(records: list[dict], counts: list[int], path: Path) -> None:
    colors = {"actual": "#be4141", "shifted_tm_5": "#285fbb",
              "periodic": "#207d50", "fair_random": "#8e5896"}
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    final = records[-1]
    for label, color in colors.items():
        axes[0].plot(counts, final["series"][label]["affinity"], "o-", label=label, color=color)
        axes[1].plot([r["T"] for r in records],
                     [r["series"][label]["affinity"][2] for r in records],
                     "o-", label=label, color=color)
    axes[0].set_xscale("log", base=2)
    axes[0].set_xlabel("Number of nested frequency bins")
    axes[0].set_title(f"Refine bins at T={final['T']:,}")
    axes[1].set_xscale("log", base=2)
    axes[1].set_xlabel("Sample length T")
    axes[1].set_title(f"Increase T at fixed {counts[2]} bins")
    for axis in axes:
        axis.set_ylim(0, 1.04)
        axis.set_ylabel("Binned spectral affinity with Thue–Morse")
        axis.grid(alpha=0.2)
    axes[0].legend(fontsize=9)
    fig.suptitle("Finite spectral overlap: calibration, not a test of limiting spectral type")
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-power", type=int, default=17)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("duhamel-spectral-probe"))
    args = parser.parse_args()
    if not 14 <= args.max_power <= 20:
        parser.error("max-power must be in [14,20]")
    args.output.mkdir(parents=True, exist_ok=True)
    largest = 1 << args.max_power
    center = seed_center(largest)
    tm = np.fromiter((1 - 2 * (t.bit_count() & 1) for t in range(1, largest + 6)),
                     dtype=np.int8, count=largest + 5)
    residual = tm[:largest] * (1 - 2 * center[1:])
    rng = np.random.default_rng(30)
    random_signs = 1 - 2 * rng.integers(0, 2, size=largest, dtype=np.int8)
    bin_counts = [16, 64, 256, 1024, 4096]
    lags = [1, 2, 3, 5, 8, 16, 32, 64]
    records = []
    for exponent in range(12, args.max_power + 1):
        n = 1 << exponent
        a = tm[:n]
        grid = 4 * n
        a_fft = np.fft.fft(a, n=grid)
        a_mass = masses(a_fft, n)
        a_bins = [bins(a_mass, count) for count in bin_counts]
        series = {
            "actual": residual[:n],
            "identical_tm": a,
            "shifted_tm_5": tm[5:n + 5],
            "periodic": 1 - 2 * (np.arange(1, n + 1) % 2),
            "fair_random": random_signs[:n],
        }
        record = {"T": n, "center_ones": int(center[1:n + 1].sum()), "series": {}}
        for label, b in series.items():
            b_fft = np.fft.fft(b, n=grid)
            b_mass = masses(b_fft, n)
            correlation = float(np.mean(a * b))
            cross_sum = (a_fft * np.conjugate(b_fft)).sum() / (grid * n)
            assert abs(cross_sum.real - correlation) < 1e-12
            assert abs(cross_sum.imag) < 1e-12
            affinity = [float(np.sqrt(aa * bins(b_mass, count)).sum())
                        for aa, count in zip(a_bins, bin_counts)]
            assert all(abs(correlation) - 1e-12 <= h <= 1 + 1e-12 for h in affinity)
            assert all(y <= x + 1e-12 for x, y in zip(affinity, affinity[1:]))
            if label == "identical_tm":
                assert all(abs(h - 1) < 1e-12 for h in affinity)
                assert correlation == 1
            if label == "actual":
                assert correlation == float(np.mean(1 - 2 * center[1:n + 1]))
                if n == 16384:
                    plot_periodograms(a_fft, b_fft, n, args.output / "periodograms-16384.png")
            record["series"][label] = {
                "sign_mean": float(np.mean(b)),
                "cross_mean_with_tm": correlation,
                "affinity": affinity,
                "lag_autocorrelations": {
                    str(h): float(np.sum(b[:-h] * b[h:], dtype=np.int64) / n) for h in lags
                },
            }
        records.append(record)
        print(json.dumps({"T": n, "actual_cross_mean": record["series"]["actual"]["cross_mean_with_tm"],
                          "actual_affinity": record["series"]["actual"]["affinity"]}), flush=True)
    report = {
        "status": "PASS",
        "scope": "Finite diagnostics only; no limiting spectral measure or mutual singularity proved",
        "times": "1 through T inclusive",
        "fft_grid": "4*T; zero padding",
        "frequency_bin_counts": bin_counts,
        "partition_offset": "sqrt(2)-1; common to every nested partition",
        "normalization": "mass_j=abs(FFT_j)^2/(grid*T); sum masses=1",
        "affinity": "sum_bins sqrt(mass_TM*mass_comparison); preserves magnitude, not relative phase",
        "seed": 30,
        "numpy_version": np.__version__,
        "records": records,
    }
    (args.output / "spectral-report.json").write_text(json.dumps(report, indent=2) + "\n")
    plot_affinity(records, bin_counts, args.output / "spectral-affinity.png")


if __name__ == "__main__":
    main()
