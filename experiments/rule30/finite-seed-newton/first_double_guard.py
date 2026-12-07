"""Independently certify that a consumption cannot next restore two."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from defect_rank import assemble, inverse_prefix, normalize
from post_entry_positive_exit import cap_absorption
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "eighteen-cell-first-double-guard.json"
SELECTORS = {74890, 131046, 140426, 196582, 205962, 262118}
MASK = (1 << 18) - 1


def numbered_step(core: int) -> tuple[int, int]:
    row = list(numbered_rows(assemble(1, core), 4, DRIVE))[-1]
    layers, child = normalize(sum(bit << j for j, bit in enumerate(row)))
    return layers - 1, child


def verify(certificate: dict | None = None) -> dict:
    if certificate is None:
        certificate = json.loads(CERTIFICATE.read_text())
    raw = certificate["forward_closed_heads"]
    assert isinstance(raw, list) and all(type(p) is int for p in raw)
    assert raw == sorted(set(raw)) and certificate["visited_count"] == len(raw)
    heads = set(raw)
    caps = cap_states()
    assert all(0 <= p <= MASK and p & 3 == 2 and p & 127 != 2
               and p & 16383 not in caps for p in heads)
    selectors = {source >> 7 for source in inverse_prefix(33026, 21, independent=True)
                 if normalize(source)[0] == 1}
    assert selectors == SELECTORS and not heads & selectors
    roots = set()
    source_cones = 0
    for source in range(1 << 15):
        if source & 3 == 2:
            continue
        change, child = numbered_step(source)
        assert change == -1
        source_cones += 1
        if child & 16383 in caps:
            continue
        head = child & MASK
        assert head in heads, f"missing consumption root {head}"
        roots.add(head)
    assert len(roots) == certificate["root_count"] == 747
    extensions = zero_extensions = unit_extensions = continuing_zero = 0
    for head in raw:
        for tail in range(16):
            change, child = numbered_step(head | (tail << 18))
            assert change in (0, 1), "a double selector survived the guard"
            extensions += 1
            if change == 1:
                unit_extensions += 1
                continue
            zero_extensions += 1
            if child & 16383 in caps or child & 3 != 2:
                continue
            continuing_zero += 1
            assert child & MASK in heads, "missing continuing zero edge"
    absorption = cap_absorption()
    return {"substance": "certified finite computation", "guard_heads": len(heads),
            "root_heads": len(roots), "consumption_source_core_cells": 15,
            "consumption_source_cones": source_cones,
            "zero_source_core_cells": 22, "checked_extensions": extensions,
            "zero_extensions": zero_extensions, "unit_extensions": unit_extensions,
            "continuing_zero_extensions": continuing_zero,
            "cap_absorption_cones": absorption["complete_cones"],
            "double_selectors_in_guard": 0,
            "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest()}


if __name__ == "__main__":
    report = verify()
    (HERE / "first-double-guard-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
