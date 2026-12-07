"""Check the local rank obstruction and its incompatible shared-tail path."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, inverse_prefix, normalize
from relay_debt import core_width
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "zero-double-head-rank.json"
MASK = (1 << 18) - 1


def joint_cones() -> list[dict]:
    levels = []
    targets = {205962}
    width = 18
    for head in (163362, 3910):
        parents = set()
        checked = 0
        for target in sorted(targets):
            physical = assemble(1, target)
            cones = inverse_prefix(physical, width + 7)
            assert cones == inverse_prefix(physical, width + 7, independent=True)
            checked += len(cones)
            for raw in cones:
                layers, source = normalize(raw)
                if layers != 1 or source & MASK != head:
                    continue
                change, child = core_step(source)
                assert change == 0 and child & ((1 << width) - 1) == target
                parents.add(source)
        levels.append({"target_width": width, "parent_width": width + 4,
                       "parent_head": head, "targets": sorted(targets),
                       "inverse_cones_checked": checked, "parents": sorted(parents)})
        targets = parents
        width += 4
    assert [len(level["parents"]) for level in levels] == [3, 0]
    return levels


def verify(certificate: dict | None = None) -> dict:
    if certificate is None:
        certificate = json.loads(CERTIFICATE.read_text())
    cycle = certificate["cycle"]
    assert cycle == [205962, 3910, 163362, 205962]
    edges = certificate["local_edge_witnesses"]
    assert len(edges) == 3
    changes = []
    for index, edge in enumerate(edges):
        source = edge["source"]
        change, child = core_step(source)
        assert child == edge["complete_successor"], "lost complete successor"
        assert change == edge["change"]
        assert source & MASK == cycle[index] and child & MASK == cycle[index + 1]
        assert all(v & 3 == 2 and v & 127 != 2 and v & 16383 not in cap_states()
                   for v in (source, child))
        row = list(numbered_rows(source, 4, DRIVE))[-1]
        assert normalize(sum(bit << j for j, bit in enumerate(row))) == (change, child)
        assert core_width(child) - core_width(source) == 4 - 7 * change
        changes.append(change)
    assert changes == [2, 0, 0]
    return {"substance": "certified finite computation", "cycle": cycle,
            "local_edge_witnesses": edges, "changes": changes,
            "strict_rank_drops_required": 1,
            "cycle_width_change": -2, "joint_levels": joint_cones(),
            "joint_realization": False,
            "forbidden_zero_head_triple": [3910, 163362, 205962]}


if __name__ == "__main__":
    report = verify()
    (HERE / "zero-double-cycle-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
