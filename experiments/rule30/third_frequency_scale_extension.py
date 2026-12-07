"""The F_k = S(4^k) scale ladder, k = 0..14, in exact Eisenstein arithmetic.

The [scale audit](third_frequency_scale_audit.py) stops at k = 10 because it
reads only the first 2^20 cached bits. 4^14 = 2^28 is inside the same cached
payload, so four further scales are available with no new simulation and no new
frequency: the ladder, its defects D_k = F_(k+1) - 3*F_k, and the exact energy
identity are the audit's own quantities, extended.

Everything is integer. S(N) = n_0 + n_1*omega + n_2*omega^2 with n_r the signed
count of the residue class, and omega^2 = -1 - omega, so S(N) is the exact pair
(n_0 - n_2, n_1 - n_2); no floating point enters a reported certificate.

k <= 10 is checked against the stored audit record rather than recomputed and
trusted: a disagreement there means this extension, not the ladder, is wrong.

Run: uv run --offline --no-project python experiments/rule30/third_frequency_scale_extension.py
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

import fundamental_frequency_audit as baseline

HERE = Path(__file__).resolve().parent
STORED = HERE / "third-frequency-scale-audit.json"
PAYLOAD_OFFSET = 239
MAX_K = 14
CHUNK_BITS = 1 << 22


def norm_squared(u):
    a, b = u
    return a * a - a * b + b * b


def twice_real_conjugate_product(z, u):
    """2*Re(z*conjugate(u)) for z,u in Z[omega]; conjugate(omega)=omega^2."""
    a, b = z
    c, d = u
    return 2 * a * c + 2 * b * d - a * d - b * c


def approximations(pair, denominator=1):
    a, b = pair
    value = complex(a, 0) + b * complex(-0.5, -math.sqrt(3) / 2)
    return {"eisenstein_pair": list(pair), "norm_squared": norm_squared(pair),
            "denominator": denominator, "real_approx": value.real / denominator,
            "imag_approx": value.imag / denominator,
            "amplitude_approx": abs(value) / denominator}


def residue_sums(signs, start):
    """Signed sums of the three residue classes of an aligned run of signs."""
    totals = [0, 0, 0]
    for offset in range(3):
        totals[(start + offset) % 3] = int(signs[offset::3].sum())
    return totals


def main():
    n_max = 4 ** MAX_K
    scales = {4 ** k: k for k in range(MAX_K + 1)}
    digest = hashlib.sha256()
    totals = [0, 0, 0]
    ladder = {}
    head_bits = None

    with baseline.SOURCE.open("rb") as handle:
        handle.seek(PAYLOAD_OFFSET)
        for position in range(0, n_max, CHUNK_BITS):
            raw = handle.read(CHUNK_BITS // 8)
            if len(raw) != CHUNK_BITS // 8:
                raise ValueError("cached payload ended before 4^14")
            digest.update(raw)
            bits = np.unpackbits(np.frombuffer(raw, dtype=np.uint8), bitorder="big")
            if head_bits is None:
                head_bits = bits[:8192].copy()
            signs = 1 - 2 * bits.astype(np.int64)
            if position == 0:
                # 4^0 .. 4^10 all land inside the first chunk.
                for n, k in sorted(scales.items()):
                    if n > CHUNK_BITS:
                        break
                    prefix = residue_sums(signs[:n], 0)
                    ladder[k] = (prefix[0] - prefix[2], prefix[1] - prefix[2])
            chunk = residue_sums(signs, position % 3)
            totals = [totals[r] + chunk[r] for r in range(3)]
            covered = position + CHUNK_BITS
            if covered in scales and covered > CHUNK_BITS:
                ladder[scales[covered]] = (totals[0] - totals[2], totals[1] - totals[2])

    baseline.independently_check_prefix(head_bits)

    stored = json.loads(STORED.read_text())
    with baseline.SOURCE.open("rb") as handle:
        handle.seek(PAYLOAD_OFFSET)
        shared_prefix = handle.read(stored["source"]["used_bits"] // 8)
    if stored["source"]["used_payload_sha256"] != hashlib.sha256(shared_prefix).hexdigest():
        raise AssertionError("stored audit read a different payload prefix")
    for record in stored["seed_records"]:
        k = record["k"]
        if tuple(record["F"]["eisenstein_pair"]) != ladder[k]:
            raise AssertionError(f"k={k} disagrees with the stored scale audit: "
                                 f"{record['F']['eisenstein_pair']} vs {list(ladder[k])}")

    records = []
    negative_cross_terms = 0
    for k in range(MAX_K):
        f, nxt = ladder[k], ladder[k + 1]
        defect = (nxt[0] - 3 * f[0], nxt[1] - 3 * f[1])
        cross = twice_real_conjugate_product(f, defect)
        negative_cross_terms += cross < 0
        # F_(k+1) = 3*F_k + D_k, so the cross term carries the factor 3 that the
        # stored per-scale field (a bare 2*Re) does not.
        if norm_squared(nxt) != 9 * norm_squared(f) + 3 * cross + norm_squared(defect):
            raise AssertionError(f"exact energy identity fails at k={k}")
        records.append({
            "k": k, "N": 4 ** k,
            "F": approximations(f), "D": approximations(defect),
            "F_over_3_power_k": approximations(f, 3 ** k),
            "F_over_N": approximations(f, 4 ** k),
            "F_over_sqrt_N": norm_squared(f) / 4 ** k,
            "energy": norm_squared(f), "next_energy": norm_squared(nxt),
            "twice_real_F_conjugate_D": cross,
            "defect_energy": norm_squared(defect),
        })
    top = ladder[MAX_K]
    records.append({"k": MAX_K, "N": 4 ** MAX_K, "F": approximations(top),
                    "F_over_3_power_k": approximations(top, 3 ** MAX_K),
                    "F_over_N": approximations(top, 4 ** MAX_K),
                    "F_over_sqrt_N": norm_squared(top) / 4 ** MAX_K,
                    "energy": norm_squared(top)})

    report = {
        "status": "PASS",
        "scope": "Exact ladder over stored cached bits; no asymptotic claim, no new frequency, no fit",
        "extends": "third-frequency-scale-audit.json, k=0..10, verified identical on the shared range",
        "sign_convention": stored["sign_convention"],
        "omega": stored["omega"],
        "arithmetic": "Exact integers in Z[omega]; floating values are display only",
        "source": {"path": str(baseline.SOURCE.relative_to(HERE.parent.parent)),
                   "origin": "Wolfram Data Repository, A Billion Bits of the Center Column of the Rule 30 Cellular Automaton",
                   "payload_offset_bytes": PAYLOAD_OFFSET, "used_bits": n_max,
                   "used_payload_sha256": digest.hexdigest(),
                   "independent_packed_prefix_bits": 8192,
                   "independent_scalar_prefix_bits": 257,
                   "full_payload_independently_recomputed": False},
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "helper_sha256": hashlib.sha256(Path(baseline.__file__).read_bytes()).hexdigest(),
        "max_k": MAX_K,
        "exact_energy_identity_checks": MAX_K,
        "negative_radial_cross_terms": negative_cross_terms,
        "radial_cross_terms_checked": MAX_K,
        "records": records,
    }
    (HERE / "third-frequency-scale-extension.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "negative_radial_cross_terms": negative_cross_terms,
                      "ladder": [{"k": r["k"], "F": r["F"]["eisenstein_pair"],
                                  "energy": r["energy"],
                                  "abs_F_over_3k": round(r["F_over_3_power_k"]["amplitude_approx"], 9),
                                  "abs_F_over_sqrt_N": round(math.sqrt(r["F_over_sqrt_N"]), 4)}
                                 for r in records]}, indent=2))


if __name__ == "__main__":
    main()
