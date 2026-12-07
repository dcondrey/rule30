"""Same derived frequency as the fixed follow-up probe, 512x the horizon.

Pre-registered before the run, and nothing below is fitted to the data:

  frequency   alpha = acos(-1/3)/(2*pi), the exact minimizer of the bilateral
              kernel's spatial decay modulus (rho = 1/sqrt(3)); derived in
              RESULTS-bilateral-frequency-current.md section 7 and checked
              exactly in Q(i*sqrt(2)). No scan, no fit, no second candidate.
  horizon     dyadic prefixes 2^12 .. 2^29 of the cached center column.
  blocks      32 disjoint blocks of 2^24, global phase retained.
  statistic   S_N = (1/N) * sum_(t<N) (2*c_t-1) * exp(-2*pi*i*alpha*t), and the
              normalized sqrt(N)*|S_N|, which is O(1) under cancellation and
              grows like sqrt(N) under a coherent line.
  kill        sqrt(N)*|S_N| stays bounded along the ladder, with block phases
              spread: no line above the 2^-29/2 noise scale, roughly 4.3e-5.
  positive    |S_N| flat at a positive value across three or more doublings AND
              the 32 block phases concentrating, resultant length far above the
              1/sqrt(32) = 0.177 expected of uniform phases.

Both outcomes are reportable; neither is a theorem about the infinite orbit.

Run: uv run --offline --no-project python experiments/rule30/optimal_frequency_horizon_probe.py
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

import fundamental_frequency_audit as baseline

HERE = Path(__file__).resolve().parent
PAYLOAD_OFFSET = 239
MAX_EXPONENT = 29
MIN_EXPONENT = 12
BLOCK_BITS = 1 << 24
CHUNK_BITS = 1 << 22
REGENERATED_BITS = 1 << 20
CONTROL_SEED = 30


def exact_phase(step, alpha):
    """frac(step*alpha) with no rounding: a float alpha is a dyadic rational.

    Accumulating the phase in floating point over half a billion steps would
    drift; the chunk's starting phase is therefore exact and only the offsets
    inside one chunk are floating point.
    """
    numerator, denominator = alpha.as_integer_ratio()
    return ((step * numerator) % denominator) / denominator


def regenerate_prefix(bits):
    """Re-derive the cached prefix from the singleton seed, packed 64 bits wide.

    Independent of the cache and of the helper's big-integer check: this one
    evolves the actual row with Rule 30 as left XOR (centre OR right).
    """
    words = (2 * REGENERATED_BITS + 128) // 64
    row = np.zeros(words, dtype=np.uint64)
    centre_word, centre_bit = words // 2, np.uint64(63)
    row[centre_word] = np.uint64(1) << centre_bit
    for t in range(REGENERATED_BITS):
        if ((row[centre_word] >> centre_bit) & np.uint64(1)) != np.uint64(bits[t]):
            raise AssertionError(f"cached bit {t} disagrees with regenerated evolution")
        left = (row << np.uint64(1)) | np.concatenate(([np.uint64(0)], row[:-1] >> np.uint64(63)))
        right = (row >> np.uint64(1)) | np.concatenate((row[1:] << np.uint64(63), [np.uint64(0)]))
        row = left ^ (row | right)
    return REGENERATED_BITS


def main():
    alpha = math.acos(-1 / 3) / (2 * math.pi)
    n_max = 1 << MAX_EXPONENT
    source = baseline.SOURCE
    rng = np.random.default_rng(CONTROL_SEED)
    digest = hashlib.sha256()

    running = 0j
    control_running = 0j
    oscillator_running = 0j
    prefix_records = []
    blocks = []
    block_sum = 0j
    ones = 0
    head_bits = None

    with source.open("rb") as handle:
        handle.seek(PAYLOAD_OFFSET)
        for position in range(0, n_max, CHUNK_BITS):
            raw = handle.read(CHUNK_BITS // 8)
            if len(raw) != CHUNK_BITS // 8:
                raise ValueError("cached payload ended before the pre-registered horizon")
            digest.update(raw)
            bits = np.unpackbits(np.frombuffer(raw, dtype=np.uint8), bitorder="big")
            if head_bits is None:
                head_bits = bits[:REGENERATED_BITS].copy()
            signs = (2 * bits.astype(np.int8) - 1).astype(np.float64)
            control = (2 * rng.integers(0, 2, CHUNK_BITS, dtype=np.int8) - 1).astype(np.float64)
            phase = 2 * np.pi * (exact_phase(position, alpha)
                                 + alpha * np.arange(CHUNK_BITS, dtype=np.float64))
            cosine, sine = np.cos(phase), np.sin(phase)
            oscillator = np.where(cosine >= 0, 1.0, -1.0)
            ones += int(bits.sum())

            if position == 0:
                # The sub-chunk rungs of the ladder, taken inside this chunk.
                for exponent in range(MIN_EXPONENT, int(math.log2(CHUNK_BITS))):
                    n = 1 << exponent
                    partial = complex(signs[:n] @ cosine[:n], -(signs[:n] @ sine[:n]))
                    prefix_records.append({"N": n, "coefficient": baseline.value(partial / n)})

            kernel = complex(signs @ cosine, -(signs @ sine))
            running += kernel
            block_sum += kernel
            control_running += complex(control @ cosine, -(control @ sine))
            oscillator_running += complex(oscillator @ cosine, -(oscillator @ sine))

            covered = position + CHUNK_BITS
            if covered % BLOCK_BITS == 0:
                blocks.append({"start": covered - BLOCK_BITS, "length": BLOCK_BITS,
                               "coefficient": baseline.value(block_sum / BLOCK_BITS)})
                block_sum = 0j
            if (covered & (covered - 1)) == 0 and covered.bit_length() - 1 >= MIN_EXPONENT:
                prefix_records.append({"N": covered, "coefficient": baseline.value(running / covered),
                                       "random_control": baseline.value(control_running / covered),
                                       "binary_oscillator_control": baseline.value(oscillator_running / covered)})

    baseline.independently_check_prefix(head_bits)
    regenerated = regenerate_prefix(head_bits)

    full = complex(prefix_records[-1]["coefficient"]["real"], prefix_records[-1]["coefficient"]["imag"])
    block_values = [complex(b["coefficient"]["real"], b["coefficient"]["imag"]) for b in blocks]
    if abs(sum(block_values) / len(block_values) - full) > 1e-12:
        raise AssertionError("block coefficients do not average to the full coefficient")
    oscillator_amplitude = prefix_records[-1]["binary_oscillator_control"]["amplitude"]
    if abs(oscillator_amplitude - 2 / math.pi) > 1e-4:
        raise AssertionError(f"binary oscillator control off its 2/pi value: {oscillator_amplitude}")

    resultant = abs(sum(z / abs(z) for z in block_values)) / len(block_values)
    normalized = [math.sqrt(r["N"]) * r["coefficient"]["amplitude"] for r in prefix_records]
    report = {
        "status": "PASS",
        "scope": "Finite diagnostic at one derived frequency; no line and no absence of a line is proved",
        "frequency_expression": "acos(-1/3)/(2*pi)",
        "frequency_approx": alpha,
        "selection": "Minimizer of the bilateral-kernel spatial decay modulus, derived before any probe; no fit",
        "preregistration": {
            "statistic": "S_N = mean_(t<N) (2*c_t-1)*exp(-2*pi*i*alpha*t); reported with sqrt(N)*|S_N|",
            "kill": "sqrt(N)*|S_N| bounded along the ladder with spread block phases",
            "positive": "|S_N| flat and positive over three or more doublings with concentrated block phases",
            "noise_scale_at_horizon": n_max ** -0.5,
        },
        "times": "0 through N-1; signs 2*c_t-1; global phase retained in disjoint blocks",
        "source": {
            "path": str(source.relative_to(HERE.parent.parent)),
            "origin": "Wolfram Data Repository, A Billion Bits of the Center Column of the Rule 30 Cellular Automaton",
            "payload_offset_bytes": PAYLOAD_OFFSET,
            "used_bits": n_max,
            "used_payload_sha256": digest.hexdigest(),
            "independent_packed_prefix_bits": 8192,
            "independent_scalar_prefix_bits": 257,
            "independent_row_evolution_prefix_bits": regenerated,
            "full_payload_independently_recomputed": False,
        },
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "helper_sha256": hashlib.sha256(Path(baseline.__file__).read_bytes()).hexdigest(),
        "numpy_version": np.__version__,
        "random_control_seed": CONTROL_SEED,
        "center_ones": ones,
        "records": prefix_records,
        "normalized_amplitudes": normalized,
        "disjoint_blocks": blocks,
        "block_phase_resultant_length": resultant,
        "block_phase_uniform_reference": len(block_values) ** -0.5,
        "block_phase_rayleigh_p": math.exp(-len(block_values) * resultant ** 2),
    }
    (HERE / "optimal-frequency-horizon-probe.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "last": prefix_records[-1],
                      "normalized_amplitudes": [round(v, 3) for v in normalized],
                      "block_phase_resultant_length": resultant,
                      "block_phase_rayleigh_p": report["block_phase_rayleigh_p"]}, indent=2))


if __name__ == "__main__":
    main()
