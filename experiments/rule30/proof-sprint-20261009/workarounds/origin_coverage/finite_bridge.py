from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
DRIVE = (0, 0, 1, 1)
CAP_PATH = ROOT / "experiments/rule30/safe-invariant-multi/caps.json"
CAPS = {cap["name"]: cap for cap in json.loads(CAP_PATH.read_text())}


def block(row):
    for boundary in DRIVE:
        row = ((row << 1) | boundary) ^ (row | (row >> 1))
    return row


def origin(onset):
    rows = [1]
    for _ in range(onset):
        row = rows[-1]
        rows.append((row << 2) ^ ((row << 1) | row))
    return rows


def capture(row):
    for initial, family, cap_name in ((0, 2, "X"), (3, 2, "X"), (0, 63, "Y")):
        suffix, repetitions = row >> initial, 0
        if initial and row & 7:
            continue
        cap = CAPS[cap_name]
        while True:
            state = suffix & ((1 << cap["window"]) - 1)
            if state in cap["states"]:
                return {"leading_zeros": initial, "relay": family,
                        "repetitions": repetitions, "cap": cap_name,
                        "cap_state": state, "mask": "00" if initial else
                        ("01" if cap_name == "X" else "11")}
            if suffix & 127 != family:
                break
            suffix >>= 7
            repetitions += 1
    return None


def certificate(onset):
    history = origin(onset)
    seed = history[-1] >> (onset + 1)
    row = seed
    for k in range(2049):
        cap = capture(row)
        if cap is not None:
            break
        row = block(row)
    else:
        raise RuntimeError("no capture certificate at the registered horizon")
    t0, period = onset + 4 * k, 4
    upper = 2 * t0 + 2 * period
    actual = history[-1]
    mismatch = None
    for t in range(onset, upper + 1):
        if ((actual >> t) & 1) != DRIVE[(t - onset) % 4]:
            mismatch = t
            break
        actual = (actual << 2) ^ ((actual << 1) | actual)
    assert mismatch is not None
    return {"onset": onset, "drive": list(DRIVE),
            "origin_encoding": {"initial": "delta_0", "row_bit_zero_position": "-t",
                                "full_rows_hex": [hex(r) for r in history]},
            "right_seed": str(seed), "capture_block": k, "capture_row": str(row),
            "closed_prefix": cap, "response_onset": t0, "response_period": period,
            "sufficient_center_compatibility_through": upper,
            "actual_first_mismatch": mismatch,
            "scope": "One actual origin, forced right drive; infinite compatibility is not asserted"}


def main():
    data = {"cases": [certificate(t) for t in (6, 20)],
            "theorem": "For every onset T and response certificate (t0,Q), center matching through 2*t0+2*Q is impossible",
            "source_sha256": {Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                              CAP_PATH.relative_to(ROOT).as_posix(): hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}}
    (HERE / "finite_bridge.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps([{k: c[k] for k in ("onset", "capture_block", "response_onset",
                      "sufficient_center_compatibility_through", "actual_first_mismatch")}
                     for c in data["cases"]]))


if __name__ == "__main__":
    main()
