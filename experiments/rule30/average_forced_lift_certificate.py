"""Exact checks for the all-depth reverse factorization and temporal lift.

This does not extend the depth-ten falsification census. It checks local
algebra, new spatial-limit statistics through depth eight, and independently
verifies a specific decrease of the conditional mean at a repeat. Every
actual history class retains its original variables and all earlier guards.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "average-forced-lift-certificate.json"


def half_graphs(n):
    """H: pairs -> physical columns; K: columns -> inverse pairs."""
    import numpy as np

    columns = np.arange(2*4**n, dtype=np.int64)
    q, tau = columns & ~1, columns & 1
    h = np.column_stack((q, q ^ 1 ^ (2*tau)))
    k = np.empty((len(columns), 2), dtype=np.int64)
    for low in range(2):
        old_a, new_a, new_b = 0, columns & 1, low
        before = np.zeros(len(columns), dtype=np.int64)
        for j in range(n):
            pair = (columns >> (2*j+1)) & 3
            u, v = pair >> 1, pair & 1
            a = u ^ (v | new_a)
            b = v ^ (old_a | new_b)
            before |= (2*a+b) << (2*j+1)
            old_a, new_a, new_b = a, u, v
        k[:, low] = before | (1-low)
    return h, k


def local_algebra():
    # The arbitrary-depth induction uses only these bit identities.
    cases = 0
    for a, b, previous_a, previous_b in product(range(2), repeat=4):
        image = ((a ^ (b | previous_a)), b ^ previous_b)
        recovered_b = image[1] ^ previous_b
        recovered_a = image[0] ^ (recovered_b | previous_a)
        assert (recovered_a, recovered_b) == (a, b)
        cases += 1
    return {"top_pair_permutation_inverse_cases": cases}


def graph_and_lift_controls():
    import numpy as np
    from average_forced_history_probe import reverse_graph, advance_counts
    from cumulative_history_transfer import graph, origin

    records = []
    previous = None
    for n in range(1, 6):
        forward, incoming = graph(n)
        reverse, terminal = reverse_graph(n)
        h, k = half_graphs(n)
        assert np.all(np.bincount(h.ravel(), minlength=len(h)) == 2)
        assert np.all(np.bincount(k.ravel(), minlength=len(k)) == 2)
        assert np.array_equal(k[h].reshape(-1, 4), reverse)
        assert np.array_equal(np.sort(h[k].reshape(-1, 4), axis=1),
                              np.sort(incoming, axis=1))
        v0 = np.zeros(len(h), dtype=np.uint64)
        v0[origin(n, 0)] = v0[origin(n, 1)] = 1
        assert np.array_equal(v0[h].sum(axis=1), terminal)
        # Counts and forced totals at the SAME original lengths, compared
        # after partitioning by all four possible top temporal pairs.
        g = terminal.astype(np.uint64)
        q = g.copy()
        arrays = []
        for r in range(1, 9):
            if previous is not None:
                old_g, old_q = previous[r-1]
                assert np.array_equal(g.reshape(4, -1).sum(axis=0), old_g)
                assert np.all(q.reshape(4, -1).sum(axis=0) >= old_q)
            arrays.append((g.copy(), q.copy()))
            if r < 8:
                g, q = advance_counts(reverse, g, q)
        records.append({"depth": n, "states": len(h),
                        "H_K_equals_reverse": True,
                        "K_H_equals_transposed_forward": True,
                        "half_graph_row_and_column_degree": 2,
                        "four_lift_lengths_checked": 0 if n == 1 else 8})
        previous = arrays
    return records


def spatial_limits():
    import numpy as np
    from average_forced_history_probe import reverse_graph, advance_counts

    records = []
    last = Fraction(0)
    for n in range(1, 9):
        edges, terminal = reverse_graph(n)
        g, q = terminal.astype(np.uint64), terminal.astype(np.uint64)
        for k in range(32):
            if np.all(g > 0):
                total_g, total_q = sum(map(int, g)), sum(map(int, q))
                assert total_g == 4**(k+1)
                mu = Fraction(total_q, total_g)
                assert last <= mu <= 2*n
                records.append({"depth": n, "first_full_support_k": k,
                                "G_sum": total_g, "Q_sum": total_q,
                                "limiting_mean_for_every_tape": str(mu),
                                "strictly_above_half_repeat_threshold":
                                    2*mu > n-1})
                last = mu
                break
            g, q = advance_counts(edges, g, q)
        else:
            raise RuntimeError("Fixed support-search cap; inconclusive")
    assert records[0]["limiting_mean_for_every_tape"] == "29/16"
    return records


def independent_bdd_controls():
    old = json.loads((HERE/"average-forced-history-probe.json").read_text())
    rows = old["existing_cohort_preflight"]["records"]
    by_tape = {row["tape"]: row for row in rows if row["r"] == 29}
    depth10 = json.loads((HERE/"average-forced-depth10.json").read_text())
    assert depth10["complete"]
    selected = [row["worst"] for row in depth10["records"]
                if row.get("r") in (14, 20, 28)]
    selected.append({"r": 29, "tape": "0001111111",
                     "G": int(by_tape["0001111111"]["count"]),
                     "Q": int(by_tape["0001111111"]["forced_sum"])})
    records = []
    with tempfile.TemporaryDirectory(prefix="rule30-forcing-lift-bdd-") as directory:
        binary = Path(directory)/"probe"
        subprocess.run(["c++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic",
                        str(HERE/"average_forced_history_probe.cpp"), "-o", str(binary)],
                       check=True, capture_output=True, text=True, timeout=20)
        for row in selected:
            cut = max(3, row["r"]//3)
            run = subprocess.run([str(binary), "count", str(row["r"]), str(cut), row["tape"]],
                                 check=True, capture_output=True, text=True, timeout=18)
            lines = [json.loads(line) for line in run.stdout.splitlines()]
            assert lines[-1]["complete"]
            answer = lines[-2]
            assert (int(answer["count"]), int(answer["forced_sum"])) == (row["G"], row["Q"])
            records.append({"r": row["r"], "cut": cut, **answer})
            if row["r"] == 29:
                parent = next(x for x in lines if x.get("tape") == "000111111")
                assert parent["count"] == by_tape["000111111"]["count"]
                assert parent["forced_sum"] == by_tape["000111111"]["forced_sum"]
    return records


def mean_drop_worker():
    import resource
    import numpy as np
    from average_forced_history_probe import reverse_graph, advance_counts
    from cumulative_history_transfer import signature

    # One specified witness, not a new depth or an original-frontier census.
    n, r, alpha = 10, 29, "000111111"
    edges, terminal = reverse_graph(n)
    g, q = terminal.astype(np.uint64), terminal.astype(np.uint64)
    for _ in range(r-1):
        g, q = advance_counts(edges, g, q)
    old = json.loads((HERE/"average-forced-history-probe.json").read_text())
    rows = old["existing_cohort_preflight"]["records"]
    by_tape = {row["tape"]: row for row in rows if row["r"] == r}
    base = signature(tuple(map(int, alpha)))
    children = {signature(tuple(map(int, alpha+s))): alpha+s for s in "01"}
    lifted = []
    for top in range(4):
        state = base | (top << (2*n-1))
        tape = children.get(state)
        if tape is not None:
            assert int(g[state]) == int(by_tape[tape]["count"])
            assert int(q[state]) == int(by_tape[tape]["forced_sum"])
        lifted.append({"top_pair": top, "pair_state": state,
                       "successful_tape": tape,
                       "tenth_guard_passes": tape is not None,
                       "G": int(g[state]), "Q": int(q[state])})
    parent = by_tape[alpha]
    child = by_tape[alpha+"1"]
    assert sum(row["G"] for row in lifted) == int(parent["count"])
    gain = sum(row["Q"] for row in lifted)-int(parent["forced_sum"])
    assert gain >= 0
    parent_mean = Fraction(int(parent["forced_sum"]), int(parent["count"]))
    child_mean = Fraction(int(child["forced_sum"]), int(child["count"]))
    assert child_mean < parent_mean
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != "darwin":
        peak *= 1024
    assert peak <= 1 << 30
    print(json.dumps({"r": r, "parent_tape": alpha, "repeated_extension": alpha+"1",
                      "parent_G": int(parent["count"]), "parent_Q": int(parent["forced_sum"]),
                      "parent_mean": str(parent_mean), "child_mean": str(child_mean),
                      "mean_change_at_repeat": str(child_mean-parent_mean),
                      "four_lift_partition": lifted,
                      "sum_of_four_lift_Q_minus_parent_Q": gain,
                      "worker_peak_rss_bytes": int(peak),
                      "hypothesis_H_refuted": False}))


def main():
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="rule30-forcing-lift-worker-") as directory:
        outpath, errpath = Path(directory)/"out", Path(directory)/"err"
        peak, stop = 0, None
        with outpath.open("w") as out, errpath.open("w") as err:
            process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--mean-drop"],
                                       stdout=out, stderr=err)
            while process.poll() is None:
                if time.monotonic()-started > 60:
                    stop = "wall_cap"
                rss = subprocess.run(["ps", "-o", "rss=", "-p", str(process.pid)],
                                     capture_output=True, text=True, timeout=2)
                if rss.stdout.strip():
                    peak = max(peak, 1024*int(rss.stdout.strip()))
                if peak > 1 << 30:
                    stop = "memory_cap"
                if stop:
                    process.kill()
                    break
                time.sleep(0.05)
            process.wait(timeout=2)
        if stop or process.returncode:
            raise RuntimeError(f"Independent witness check incomplete: {stop}, {errpath.read_text()}")
        witness = json.loads(outpath.read_text())
    result = {"schema": "rule30.average-forcing-lift-certificate.v1", "complete": True,
              "local_algebra": local_algebra(),
              "factorization_and_lift_controls": graph_and_lift_controls(),
              "new_spatial_limit_statistics": spatial_limits(),
              "independent_bdd_controls": independent_bdd_controls(),
              "conditional_mean_drop": witness,
              "independent_witness_worker_sampled_peak_rss_bytes": peak,
              "source_sha256": {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest()
                                for name in (Path(__file__).name,
                                             "average_forced_history_probe.py",
                                             "average_forced_history_probe.cpp",
                                             "guarded_history_bdd.cpp",
                                             "cumulative_history_transfer.py",
                                             "panel/cert33.py")},
              "input_sha256": {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest()
                               for name in ("average-forced-history-probe.json",
                                            "average-forced-depth10.json")},
              "scope": {"uniform_hypothesis_H_proved": False,
                        "original_counting_target_refuted": False,
                        "mortality_proved": False, "period_two_excluded": False,
                        "singleton_seed_reachability_claimed": False}}
    result["elapsed_seconds"] = round(time.monotonic()-started, 3)
    OUTPUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"complete": True, "elapsed_seconds": result["elapsed_seconds"],
                      "mean_drop": witness["mean_change_at_repeat"],
                      "worker_peak_rss_bytes": peak,
                      "spatial_limits": [x["limiting_mean_for_every_tape"]
                                         for x in result["new_spatial_limit_statistics"]]}, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--mean-drop"]:
        mean_drop_worker()
    elif sys.argv[1:]:
        raise SystemExit("This verifier has fixed bounded tasks; no configurable depth sweep.")
    else:
        main()
