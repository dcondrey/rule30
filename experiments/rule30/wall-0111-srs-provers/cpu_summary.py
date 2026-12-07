"""Summarise logs/cpu_samples.txt: last cumulative CPU seconds and sampled span per container.

Samples are taken every 30 s, so each figure is a lower bound short by at most 30 s of CPU per core.
Writes cpu_summary.json.
"""

import json

last, first = {}, {}
with open("logs/cpu_samples.txt") as f:
    for line in f:
        parts = line.split()
        if len(parts) != 3:
            continue
        ts, name, usec = parts
        first.setdefault(name, ts)
        last[name] = (ts, int(usec))
out = {name: {"first_sample": first[name], "last_sample": ts, "cpu_seconds": round(usec / 1e6)}
       for name, (ts, usec) in last.items()}
print(json.dumps(out, indent=1))
with open("cpu_summary.json", "w") as f:
    json.dump(out, f, indent=1)
