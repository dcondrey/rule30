"""Make the exact section counts collision-free.

For each depth n in [N0, N1]: rehash the children of the exact depth-(n-1) representatives with the
C oracle, and for every candidate the hash merged into an existing class, compare it with that
class's representative on the full table (verify_merges). Also checks that representatives are
pairwise distinct by hash (distinct hashes are always distinct tables). If every merge verifies
"equal", count(n) is exact with no hash assumption.
Usage: uv run --no-project python refute_knot-theory_verify_merges.py N0 N1 [PROCS]
"""
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).parent


def build(name, src):
    subprocess.run(["cc", "-O3", "-o", str(HERE / name), str(HERE / src)], check=True)
    return HERE / name


def par(binary, n, lines, procs):
    chunks = [lines[i::procs] for i in range(procs)]

    def run(chunk):
        if not chunk:
            return []
        return subprocess.run([str(binary), str(n)], input="\n".join(chunk) + "\n",
                              capture_output=True, text=True, check=True).stdout.splitlines()

    with ThreadPoolExecutor(procs) as ex:
        return [ln for part in ex.map(run, chunks) for ln in part]


def reps_at(n):
    if n == 0:
        return [0]
    return [int(w[::-1], 2) for w in (HERE / f"sections_reps_n{n}.txt").read_text().split()]


def main():
    n0, n1 = int(sys.argv[1]), int(sys.argv[2])
    procs = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    sig = build("sections_v", "refute_knot-theory_sections.c")
    ver = build("verify_merges", "refute_knot-theory_verify_merges.c")
    for n in range(n0, n1 + 1):
        cands = [u | (a << (n - 1)) for u in reps_at(n - 1) for a in (0, 1)]
        h = {}
        for ln in par(sig, n, [str(u) for u in cands], procs):
            u, a, b = ln.split()
            h[int(u)] = (a, b)
        rep_of = {}
        for u in sorted(cands):
            rep_of.setdefault(h[u], u)
        pairs = [f"{u} {rep_of[h[u]]}" for u in cands if rep_of[h[u]] != u]
        res = par(ver, n, pairs, procs)
        bad = [ln for ln in res if not ln.endswith("equal")]
        stored = set(reps_at(n))
        ok = set(rep_of.values()) == stored
        print(f"V n={n}: candidates={len(cands)} classes={len(rep_of)} merges={len(pairs)} "
              f"merges verified equal={len(res) - len(bad)} failed={len(bad)} "
              f"reps match stored file={ok}", flush=True)
        for ln in bad[:5]:
            print("  FAILED", ln)


if __name__ == "__main__":
    main()
