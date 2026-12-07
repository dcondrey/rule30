from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRIVE = (0, 0, 1, 1)
RELAYS = {"A": 2, "B": 63}


def block(row: int) -> int:
    for boundary in DRIVE:
        row = ((row << 1) | boundary) ^ (row | (row >> 1))
    return row


def main():
    transitions = []
    for prefix in range(128):
        for tail in range(256):
            combined = block(prefix + 128 * tail)
            transitions.append([combined & 127, (combined >> 7) ^ block(tail)])
    tables = {}
    for name, relay in RELAYS.items():
        entries = []
        for tail in range(256):
            prefix, fault = transitions[relay * 256 + tail]
            entries.append({"tail_prefix": tail, "prefix": prefix, "tail_fault": fault})
        witness = next((entry for entry in entries
                        if entry["tail_fault"] and
                        (block(entry["tail_prefix"]) ^ entry["tail_fault"]) >
                        block(entry["tail_prefix"])), None)
        tables[name] = {"initial_relay": relay, "entries": entries,
                        "integer_rank_counterexample": witness}
    data = {"drive": list(DRIVE), "known_tail_cells": 8, "retained_prefix_cells": 7,
            "fault_cells": 4, "elapsed_blocks": 1, "tables": tables,
            "transitions": transitions,
            "scope": "Exact original-rule rewrite for every seven-cell control and finite tail; not a coverage theorem",
            "source_sha256": {Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}}
    (HERE / "relay_rewrite.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({name: {"fault_masks": sorted({e["tail_fault"] for e in table["entries"]}),
                             "rank_counterexample": table["integer_rank_counterexample"]}
                      for name, table in tables.items()}))


if __name__ == "__main__":
    main()
