"""Fixed follow-up at the analytically optimal bilateral-kernel frequency.

Uses the previously inspected prefix only; no frequency fitting or larger scan.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

import fundamental_frequency_audit as baseline


def main():
    alpha = math.acos(-1 / 3) / (2 * math.pi)
    n_max = 1 << 20
    with baseline.SOURCE.open("rb") as handle:
        handle.seek(239)
        payload = handle.read(n_max // 8)
    assert len(payload) == n_max // 8
    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8), bitorder="big")
    baseline.independently_check_prefix(bits)
    signs = 2 * bits.astype(np.int8) - 1
    t = np.arange(n_max, dtype=np.float64)
    oscillator = np.where(np.cos(2 * np.pi * np.remainder(t * alpha, 1)) >= 0, 1, -1)
    records = []
    for exponent in range(12, 21):
        n = 1 << exponent
        records.append({"N": n,
                        "coefficient": baseline.value(baseline.coefficient(signs[:n], alpha)),
                        "binary_oscillator_control": baseline.value(baseline.coefficient(oscillator[:n], alpha))})
    blocks = []
    width = 1 << 18
    for start in range(0, n_max, width):
        blocks.append({"start": start, "length": width,
                       "coefficient": baseline.value(baseline.coefficient(signs[start:start + width], alpha, start))})
    block_average = sum(complex(b["coefficient"]["real"], b["coefficient"]["imag"]) for b in blocks) / 4
    assert abs(block_average - baseline.coefficient(signs, alpha)) < 1e-12
    assert abs(records[-1]["binary_oscillator_control"]["amplitude"] - 2 / math.pi) < 1e-4
    report = {
        "status": "PASS",
        "frequency_expression": "acos(-1/3)/(2*pi)",
        "selection": "Derived by minimizing bilateral-kernel spatial decay factor, before this probe; no fit",
        "frequency_approx": alpha,
        "scope": "Finite diagnostic; no claim of a persistent line or its absence",
        "times": "0 through N-1; signs 2*c_t-1; global phase retained in disjoint blocks",
        "source": {"path": str(baseline.SOURCE.relative_to(Path(__file__).resolve().parents[2])),
                   "payload_offset_bytes": 239, "used_bits": n_max,
                   "used_payload_sha256": hashlib.sha256(payload).hexdigest(),
                   "independent_packed_prefix_bits": 8192, "independent_scalar_prefix_bits": 257,
                   "full_payload_independently_recomputed": False},
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "helper_sha256": hashlib.sha256(Path(baseline.__file__).read_bytes()).hexdigest(),
        "records": records, "disjoint_blocks": blocks,
    }
    Path(__file__).with_name("optimal-frequency-probe.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "frequency": alpha,
                      "last": records[-1], "blocks": blocks}, indent=2))


if __name__ == "__main__":
    main()
