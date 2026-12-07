"""Drive the C section oracle over class representatives, depth 1..NMAX, in parallel.

Uses g|_(ua) = (g|_u)|_a: only children of the previous depth's representatives are candidates.
Writes the representatives of each depth to sections_reps_n<N>.txt (x_1 first) for later analysis.
With LOOKAHEAD = d, signatures use y of length L = min(2n, n + d): distinct signatures are still
distinct sections, so the counts are rigorous lower bounds (exact when L = 2n, the default).
START resumes from the representatives file written at depth START.
Usage: uv run --no-project python refute_knot-theory_sections_driver.py NMAX [PROCS] [LOOKAHEAD] [START]
"""
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).parent
BIN = HERE / "sections_t"


def run_chunk(n, chunk, L):
    out = subprocess.run([str(BIN), str(n), str(L)], input="\n".join(map(str, chunk)) + "\n",
                         capture_output=True, text=True, check=True).stdout
    res = []
    for line in out.splitlines():
        u, h1, h2 = line.split()
        res.append((int(u), (h1, h2)))
    return res


def main():
    nmax = int(sys.argv[1])
    procs = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    d = int(sys.argv[3]) if len(sys.argv) > 3 else None
    subprocess.run(["cc", "-O3", "-o", str(BIN), str(HERE / "refute_knot-theory_sections.c")], check=True)
    start = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    reps, counts = [0], [1]
    if start:
        f = HERE / f"sections_reps_n{start}{'' if d is None else f'_d{d}'}.txt"
        reps = [int(w[::-1], 2) for w in f.read_text().split()]
        counts = [len(reps)]
    for n in range(start + 1, nmax + 1):
        cands = [u | (a << (n - 1)) for u in reps for a in (0, 1)]
        L = 2 * n if d is None else min(2 * n, n + d)
        chunks = [cands[i::procs] for i in range(procs)]
        with ThreadPoolExecutor(procs) as ex:
            results = [r for part in ex.map(lambda c: run_chunk(n, c, L), chunks) for r in part]
        byhash = {}
        for u, h in sorted(results):
            byhash.setdefault(h, u)
        reps = sorted(byhash.values())
        counts.append(len(reps))
        (HERE / f"sections_reps_n{n}{'' if d is None else f'_d{d}'}.txt").write_text(
            "\n".join(format(u, f"0{n}b")[::-1] for u in reps) + "\n")
        print(f"n={n}: L={L} candidates={len(cands)} distinct {'sections' if L == 2 * n else 'signatures (lower bound)'}={len(reps)}", flush=True)
    print(f"counts n={start}..{nmax}: {counts}")
    print("ratios: " + " ".join(f"{counts[i] / counts[i - 1]:.4f}" for i in range(1, len(counts))))


if __name__ == "__main__":
    main()
