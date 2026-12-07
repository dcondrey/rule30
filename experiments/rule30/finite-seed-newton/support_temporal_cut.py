"""Decide the registered support-charge falsifier on observed temporal cuts."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, normalize
from sparse_core import CERTIFICATE, decode
from support_reflected_charge import first_failure, minimize
from surplus_ancestry import ROWS
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    limits = {}
    for level in decode(json.loads(CERTIFICATE.read_text())):
        for node in level:
            _, core = normalize(node.seed)
            limits[core] = max(limits.get(core, 0), node.block)
    for row in ROWS:
        _, core = normalize(row)
        limits[core] = max(limits.get(core, 0), 100)
    caps = cap_states()
    best = None
    starts = pruned = checked = endpoints = 0
    for source, horizon in sorted(limits.items()):
        states = [(0, source)]
        for _ in range(horizon):
            debt, core = states[-1]
            if core & 16383 in caps:
                break
            change, core = core_step(core)
            states.append((debt + change, core))
        available = len(states) - 1
        first_X = available if states[-1][1] & 16383 in caps else None
        last = available if first_X is None else first_X - 1
        counts = [0]
        for k in range(available):
            counts.append(counts[-1] + int(states[k + 1][0] - states[k][0] == 1))
        for start in range(last):
            debt, core = states[start]
            p = core.bit_count()
            if p < 4:
                continue
            starts += 1
            if counts[last] - counts[start] <= p:
                pruned += 1
                continue
            checked += 1
            minimum = 0
            for end in range(start + 1, last + 1):
                minimum = min(minimum, states[end][0] - debt)
                if counts[end] == counts[end - 1]:
                    continue
                endpoints += 1
                units = counts[end] - counts[start]
                if units + minimum > p:
                    span = end - start
                    candidate = {"source": source, "source_horizon": horizon,
                                 "start": start, "end": end, "core": core,
                                 "remaining_horizon": available - start,
                                 "units": units, "relative_minimum": minimum,
                                 "initial_core_ones": p, "first_failed_local_endpoint": span}
                    if best is None or (core, span) < (best["core"], best["first_failed_local_endpoint"]):
                        best = candidate
                    break
    if best is not None:
        raw = assemble(-best["relative_minimum"], best["core"])
        assert raw & 3 == 2
        assert first_failure(raw, best["first_failed_local_endpoint"])["first_failed_endpoint"] == best["first_failed_local_endpoint"]
        best["raw_counter"] = raw
        best["minimized"] = minimize(raw, best["remaining_horizon"])
    return {"substance": "finite check of observed cuts; absence is not a universal sign",
            "source_cores": len(limits), "observed_starts_with_at_least_four_ones": starts,
            "starts_pruned_by_remaining_unit_count": pruned,
            "starts_checked": checked, "unit_endpoints_checked": endpoints,
            "counter": best}


if __name__ == "__main__":
    report = audit()
    (HERE / "support-temporal-cut-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report), flush=True)
