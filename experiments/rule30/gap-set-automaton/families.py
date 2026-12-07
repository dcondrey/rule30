"""Uniform run-length classifications inside the verified finite strip graph."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    records = []
    for width, model, filename in (
        (20, "strip", "graph-w20.npz"),
        (24, "strip", "graph-w24.npz"),
        (24, "strip plus certified-word avoidance", "refined-graph-w24.npz"),
    ):
        path = HERE / filename
        archive = np.load(path)
        edges = archive["edges"]
        n = len(edges)
        dead = n
        transitions = np.vstack(
            [np.where(edges >= 0, edges, dead), np.full((1, 4), dead)]
        )
        for repeated, excursion in ((4, 2), (2, 4), (1, 3)):
            step = transitions[:, repeated - 1]
            image = np.arange(n + 1)
            seen = {image.tobytes(): 0}
            powers = [image]
            while True:
                image = step[image]
                key = image.tobytes()
                if key in seen:
                    onset, period = seen[key], len(powers) - seen[key]
                    break
                seen[key] = len(powers)
                powers.append(image)
            verdicts = []
            for m, power in enumerate(powers):
                block = power[transitions[:, excursion - 1]]
                state = 0
                visited = set()
                while state != dead and state not in visited:
                    visited.add(state)
                    state = int(block[state])
                verdicts.append(state != dead)
            records.append(
                {
                    "width": width,
                    "model": model,
                    "graph_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "cyclic_family": [excursion, f"{repeated}^m"],
                    "repeated_map_onset": onset,
                    "repeated_map_period": period,
                    "m_values": list(range(len(powers))),
                    "strip_survival": verdicts,
                    "uniform_tail_survival": verdicts[onset:],
                    "scope": "Complete all-m classification in the relaxed strip; true is only a candidate.",
                }
            )
    (HERE / "families.json").write_text(json.dumps(records, indent=2) + "\n")
    print(json.dumps(records), flush=True)


if __name__ == "__main__":
    main()
