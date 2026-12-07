from __future__ import annotations

import json
from pathlib import Path

from finite_bridge import DRIVE, origin
from stream_challenge import endpoints
from verify_coverage import cells, finite_step, full_step, integer


HERE = Path(__file__).resolve().parent


def response(seed, blocks):
    row, heads, masks, entry = seed, [], [], None
    for k in range(blocks):
        heads.append(row & 1)
        if entry is None and row & 3:
            entry = k
        for boundary in DRIVE:
            masks.append((1 - boundary) * (row & 1))
            row = ((row << 1) | boundary) ^ (row | (row >> 1))
    return heads, masks, entry


def find_windows(onset, heads, entry):
    best = {"constant": None, "nonconstant": None}
    if entry is None:
        return best
    for a in range(entry, 97):
        for rho in range(4):
            for q in range(1, 33):
                first, last = endpoints(onset, a, rho, q)
                if last + q >= len(heads):
                    continue
                if any(heads[k] != heads[k + q] for k in range(first, last + 1)):
                    continue
                word = heads[first:last + q + 1]
                constant = len(set(word)) == 1
                if q != 1 and constant:
                    continue
                kind = "constant" if constant else "nonconstant"
                t0 = onset + 4 * a + rho
                item = {"a": a, "rho": rho, "q": q, "t0": t0,
                        "U": 2 * t0 + 8 * q, "first": first, "last": last,
                        "last_required": last + q}
                key = lambda x: (x["U"], x["t0"], x["q"])
                if best[kind] is None or key(item) < key(best[kind]):
                    best[kind] = item
    return best


def verify_window(onset, masks, window):
    t0, q, upper = window["t0"], 4 * window["q"], window["U"]
    assert upper == 2 * t0 + 2 * q
    assert len(masks) >= upper - onset
    assert all(masks[t - onset] == masks[t + q - onset]
               for t in range(t0, upper - q))


def verify():
    history = origin(64)
    assert history[0] == 1
    for t, row in enumerate(history[:-1]):
        assert history[t + 1] == full_step(row, t)
    cases, scalar_steps = [], 0
    for r, actual in enumerate(history):
        seed = actual >> (r + 1)
        heads, masks, entry = response(seed, 257)
        windows = find_windows(r, heads, entry)
        retained = [w for w in windows.values() if w is not None]
        horizon = max((w["U"] - r for w in retained), default=4)
        physical = cells(seed, max(1, seed.bit_length()))
        row = seed
        for t in range(horizon):
            boundary = DRIVE[t % 4]
            assert masks[t] == (1 - boundary) * physical[0]
            physical = finite_step(physical, boundary)
            row = ((row << 1) | boundary) ^ (row | (row >> 1))
            assert row == integer(physical)
            scalar_steps += 1
        for window in retained:
            verify_window(r, masks, window)
        mismatch, full = None, actual
        for t in range(horizon + 1):
            if ((full >> (r + t)) & 1) != DRIVE[t % 4]:
                mismatch = r + t
                break
            full = full_step(full, r + t)
        if retained:
            assert mismatch is not None
            assert all(mismatch <= w["U"] for w in retained)
        cases.append({"r": r, "right_seed_hex": hex(seed), "entry": entry,
                      "heads": "".join(map(str, heads)), "windows": windows,
                      "actual_first_mismatch": mismatch})

    for r in range(4):
        b = 1
        w = r + 4 * b
        length = b + (r + 7) // 4 + 1
        assert 4 * length + 1 - (w + 2) == (7, 10, 9, 8)[r]
    # Reject omission of the last required head using a constant control.
    rejected = 0
    for r in range(4):
        for rho in range(4):
            for q in (1, 2, 3):
                a = 2
                first, last = endpoints(r, a, rho, q)
                heads = [1] * (last + q + 2)
                t0 = r + 4 * a + rho
                window = {"t0": t0, "q": q, "U": 2 * t0 + 8 * q}
                masks = [bit for e in heads for bit in (e, 1, 0, 0)]
                verify_window(r, masks, window)
                heads[last + q] = 0
                assert all(heads[k] == heads[k + q] for k in range(first, last))
                masks = [bit for e in heads for bit in (e, 1, 0, 0)]
                try:
                    verify_window(r, masks, window)
                except AssertionError:
                    rejected += 1
                else:
                    raise AssertionError("accepted missing endpoint")

    summary = {"origins": len(cases), "scalar_right_steps": scalar_steps,
               "constant_certificates": sum(c["windows"]["constant"] is not None for c in cases),
               "nonconstant_certificates": sum(c["windows"]["nonconstant"] is not None for c in cases),
               "endpoint_mutations_rejected": rejected,
               "all_onset_right_implication_obtained": False}
    return {"scope": "Bounded right-only certificates; no settling or all-onset theorem",
            "search": {"r_max": 64, "blocks": 257, "a_max": 96, "q_max": 32,
                       "all_phase_offsets": True, "requires_A0_entry": True},
            "origin_encoding": {"initial": "delta_0", "bit_zero_position": "-t",
                                "full_rows_hex": [hex(row) for row in history]},
            "summary": summary, "cases": cases}


if __name__ == "__main__":
    result = verify()
    (HERE / "right_windows_checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["summary"], sort_keys=True))
