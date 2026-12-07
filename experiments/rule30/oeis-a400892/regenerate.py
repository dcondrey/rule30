"""Regenerate the counts of A400892 to length NMAX with a program written independently of
uc/r1-hardcore/r_exact_sat.py, in parallel over subtrees of the prefix-closed language.

    uv run --with python-sat python regenerate.py NMAX BASE TASKS WORKERS OUT.json

Levels 1..BASE are computed in one process by the extension method of a400892.py.  The words of length BASE
are then split into TASKS groups; a prefix-closed language extends each word independently of the others, so
each group is carried to length NMAX by its own solver and the counts of the groups add.  Two shortcuts, both
sound: a SAT answer returns a full response word, whose prefixes are all realizable and need no further query;
a candidate with a known unrealizable suffix is unrealizable (the language is suffix-closed, see RESULTS.md).
Nothing is read from any earlier record.
"""
import json
import sys
import time
from multiprocessing import Pool

from pysat.solvers import Cadical153


def build(nmax):
    width = 2 * nmax - 1
    var = {}
    for t in range(2 * nmax - 1):
        for i in range(1, width - t + 1):
            var[t, i] = len(var) + 1
    solver = Cadical153()
    for t in range(2 * nmax - 2):
        for i in range(1, width - t):
            for left in (0, 1):
                if i == 1 and left != t % 2:
                    continue
                for centre in (0, 1):
                    for right in (0, 1):
                        out = left ^ (centre | right)
                        clause = [(-1 if centre else 1) * var[t, i], (-1 if right else 1) * var[t, i + 1]]
                        if i > 1:
                            clause.append((-1 if left else 1) * var[t, i - 1])
                        clause.append((1 if out else -1) * var[t + 1, i])
                        solver.add_clause(clause)
    samples = [var[2 * k, 1] for k in range(nmax)]
    return solver, samples


def realizable(solver, samples, word):
    """Return None if unrealizable, else the full response word (length nmax) of one realizing row."""
    if not solver.solve(assumptions=[(1 if d == "1" else -1) * samples[k] for k, d in enumerate(word)]):
        return None
    model = solver.get_model()
    return "".join("1" if model[v - 1] > 0 else "0" for v in samples)


def has_forbidden_suffix(word, forbidden):
    return any(word[-length:] in words for length, words in forbidden.items() if length <= len(word))


def extend_level(level_words, n, solver, samples, realised, forbidden, nmax, new_forbidden=None):
    nxt = []
    for u in level_words:
        for c in "01":
            cand = u + c
            if cand in realised:
                nxt.append(cand)
            elif has_forbidden_suffix(cand, forbidden):
                continue
            else:
                full = realizable(solver, samples, cand)
                if full is None:
                    if new_forbidden is not None:
                        new_forbidden.append(cand)
                    continue
                for m in range(n, nmax + 1):
                    realised.add(full[:m])
                nxt.append(cand)
    return nxt


def task(job):
    nmax, base, words, forbidden = job
    solver, samples = build(nmax)
    realised, counts, level = set(), [], words
    t0 = time.time()
    for n in range(base + 1, nmax + 1):
        level = extend_level(level, n, solver, samples, realised, forbidden, nmax)
        counts.append(len(level))
    solver.delete()
    return counts, level, time.time() - t0


def main():
    nmax, base, ntasks, workers = map(int, sys.argv[1:5])
    out = sys.argv[5]
    t0 = time.time()
    solver, samples = build(base)
    realised, forbidden = set(), {}
    level, counts = [""], []
    for n in range(1, base + 1):
        new_forbidden = []
        level = extend_level(level, n, solver, samples, realised, forbidden, base, new_forbidden)
        counts.append(len(level))
        for f in new_forbidden:  # unrealizable although the prefix is realizable; skipped only as a suffix of later candidates
            forbidden.setdefault(len(f), set()).add(f)
    solver.delete()
    print(f"base {base}: {counts[-1]} words, {time.time() - t0:.1f}s", flush=True)
    groups = [level[i::ntasks] for i in range(ntasks)]
    jobs = [(nmax, base, g, forbidden) for g in groups if g]
    total = [0] * (nmax - base)
    last = []
    with Pool(workers) as pool:
        for k, (c, words, secs) in enumerate(pool.imap_unordered(task, jobs), 1):
            total = [a + b for a, b in zip(total, c)]
            last.extend(words)
            print(f"task {k}/{len(jobs)} done in {secs:.0f}s, elapsed {time.time() - t0:.0f}s", flush=True)
    counts += total
    assert len(last) == len(set(last)) == counts[-1]
    json.dump({"nmax": nmax, "counts": counts, "words_last_length": sorted(last)}, open(out, "w"))
    print("counts:", counts, flush=True)


if __name__ == "__main__":
    main()
