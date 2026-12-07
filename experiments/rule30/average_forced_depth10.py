"""The preregistered depth-ten falsification test, with external resource caps.

This advances the mean-forcing hypothesis at one temporal depth only. Passing
does not establish the hypothesis at arbitrary depths or prove mortality.
The previous through-nine artifact is neither rerun nor overwritten.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CONTRACT = HERE / "average-forced-depth10-contract.json"
OUTPUT = HERE / "average-forced-depth10.json"
DEPTH, TRANSFERS, WALL_SECONDS, RSS_BYTES = 10, 64, 60, 1 << 30


def source_hashes():
    return {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in
            ("average_forced_depth10.py", "average_forced_history_probe.py",
             "cumulative_history_transfer.py", "history_locality_certificate.py",
             "panel/cert33.py")}


def worker():
    import numpy as np
    from average_forced_history_probe import reverse_graph, advance_counts
    from cumulative_history_transfer import signature

    contract = json.loads(CONTRACT.read_text())
    assert contract["source_sha256"] == source_hashes()
    edges, terminal = reverse_graph(DEPTH)
    count, total = terminal.astype(np.uint64), terminal.astype(np.uint64)
    tapes = ["".join(map(str, t)) for t in product(range(2), repeat=DEPTH)]
    targets = np.array([signature(tuple(map(int, t))) for t in tapes])
    repeats = np.array([sum(a == b for a, b in zip(t, t[1:])) for t in tapes], dtype=np.uint64)
    best = None
    comparisons = 0
    # r=1 is the initialized array. At most 64 transitions are allowed.
    for r in range(1, TRANSFERS+2):
        assert 2*int(total.max()) < 2**64
        assert (DEPTH-1)*int(count.max()) < 2**64
        g, q = count[targets], total[targets]
        valid = g > 0
        lhs, rhs = 2*q, repeats*g
        comparisons += len(tapes)
        failures = np.flatnonzero(lhs < rhs)
        if len(failures):
            i = int(failures[0])
            print(json.dumps({"kind": "summary", "complete": True, "status": "refuted",
                              "r": r, "tape": tapes[i], "D": int(repeats[i]),
                              "G": int(g[i]), "Q": int(q[i]),
                              "comparisons": comparisons}), flush=True)
            return
        worst = None
        for i in np.flatnonzero(valid & (repeats > 0)):
            ratio = Fraction(int(q[i]), int(g[i])*int(repeats[i]))
            row = {"r": r, "tape": tapes[i], "D": int(repeats[i]),
                   "G": int(g[i]), "Q": int(q[i]),
                   "mean_per_repeat": str(ratio)}
            if worst is None or ratio < worst[0]:
                worst = ratio, row
            if best is None or ratio < best[0]:
                best = ratio, row
        print(json.dumps({"kind": "length", "r": r,
                          "nonempty_tapes": int(valid.sum()),
                          "worst": None if worst is None else worst[1]}), flush=True)
        if np.all(count > 0) and np.all(2*total >= (DEPTH-1)*count):
            surplus = 2*total-(DEPTH-1)*count
            index = int(np.argmin(surplus))
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            if sys.platform != "darwin":
                peak *= 1024
            assert peak <= RSS_BYTES
            print(json.dumps({"kind": "summary", "complete": True,
                              "status": "all_original_lengths_certified",
                              "depth": DEPTH, "reverse_states": len(edges),
                              "tail_cutoff_original_length": r,
                              "transfers_used": r-1, "comparisons": comparisons,
                              "minimum_tail_surplus": int(surplus[index]),
                              "minimum_surplus_state": index,
                              "G_at_minimum_surplus": int(count[index]),
                              "Q_at_minimum_surplus": int(total[index]),
                              "count_array_sha256": hashlib.sha256(count.tobytes()).hexdigest(),
                              "forced_sum_array_sha256": hashlib.sha256(total.tobytes()).hexdigest(),
                              "worst_finite_prefix": None if best is None else best[1],
                              "worker_peak_rss_bytes": int(peak)}), flush=True)
            return
        if r <= TRANSFERS:
            count, total = advance_counts(edges, count, total)
    print(json.dumps({"kind": "summary", "complete": False, "status": "transfer_cap"}), flush=True)


def main():
    if OUTPUT.exists():
        raise SystemExit("Result already exists; no automatic repeated scientific run.")
    contract = {
        "schema": "rule30.local-falsification-contract.v1", "temporal_depth": DEPTH,
        "hypothesis": "2*sum_C forced >= D*|C|, with every chronological guard",
        "original_length_transfer_cap": TRANSFERS,
        "external_wall_seconds": WALL_SECONDS, "resident_memory_bytes": RSS_BYTES,
        "stop_at": ["first negative valid-signature surplus", "positive-cone tail certificate",
                    "arithmetic or external resource cap"],
        "negative_decision": "retain and independently verify witness; do not reduce constant automatically",
        "positive_decision": "stop increasing temporal depth and attempt uniform proof",
        "paid_compute": False, "seed_generation": False, "source_sha256": source_hashes()}
    if CONTRACT.exists():
        assert json.loads(CONTRACT.read_text()) == contract
    else:
        # This is written before the scientific worker is started.
        CONTRACT.write_text(json.dumps(contract, indent=2)+"\n")
    started = time.monotonic()
    peak_sampled = 0
    stop = None
    with tempfile.TemporaryDirectory(prefix="rule30-depth10-") as directory:
        outpath, errpath = Path(directory)/"worker.jsonl", Path(directory)/"worker.stderr"
        with outpath.open("w") as out, errpath.open("w") as err:
            process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--worker"],
                                       stdout=out, stderr=err)
            while process.poll() is None:
                if time.monotonic()-started > WALL_SECONDS:
                    stop = "wall_cap"
                rss = subprocess.run(["ps", "-o", "rss=", "-p", str(process.pid)],
                                     capture_output=True, text=True, timeout=2)
                if rss.stdout.strip():
                    resident = int(rss.stdout.strip())*1024
                    peak_sampled = max(peak_sampled, resident)
                    if resident > RSS_BYTES:
                        stop = "resident_memory_cap"
                if stop:
                    process.kill()
                    break
                time.sleep(0.05)
            process.wait(timeout=2)
        records = [json.loads(line) for line in outpath.read_text().splitlines()]
        stderr = errpath.read_text()
    summary = records[-1] if records and records[-1]["kind"] == "summary" else None
    complete = not stop and process.returncode == 0 and summary is not None and summary["complete"]
    result = {"schema": "rule30.average-forced-depth10.v1", "complete": complete,
              "contract_sha256": hashlib.sha256(CONTRACT.read_bytes()).hexdigest(),
              "contract": contract, "elapsed_seconds": round(time.monotonic()-started, 3),
              "sampled_peak_rss_bytes": peak_sampled, "external_stop": stop,
              "worker_exit_code": process.returncode, "worker_stderr": stderr,
              "records": records, "summary": summary,
              "scope": {"uniform_hypothesis_proved": False, "mortality_proved": False,
                        "period_two_excluded": False, "seed_reachability_claimed": False}}
    OUTPUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"complete": complete, "summary": summary,
                      "elapsed_seconds": result["elapsed_seconds"],
                      "sampled_peak_rss_bytes": peak_sampled,
                      "external_stop": stop}, indent=2))
    if not complete:
        raise SystemExit(2)


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        worker()
    elif sys.argv[1:]:
        raise SystemExit("No configurable depth or resource cap in this preregistered test.")
    else:
        main()
