"""Separating window w(n): the least L such that the exact depth-n section representatives have
pairwise distinct L-truncated signatures (cells 1..L of F^n(u y), y in {0,1}^L). Equivalently
the maximum over pairs of distinct sections of the least cell where some y separates them.
Uses the C oracle (sections_t) on sections_reps_n<N>.txt from the exact driver run.
Usage: uv run --no-project python refute_knot-theory_window.py N0 N1
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
BIN = HERE / "sections_t"


def main():
    subprocess.run(["cc", "-O3", "-o", str(BIN), str(HERE / "refute_knot-theory_sections.c")], check=True)
    for n in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        reps = [int(w[::-1], 2) for w in (HERE / f"sections_reps_n{n}.txt").read_text().split()]
        for L in range(1, 2 * n + 1):
            out = subprocess.run([str(BIN), str(n), str(L)], input="\n".join(map(str, reps)) + "\n",
                                 capture_output=True, text=True, check=True).stdout.splitlines()
            if len({tuple(ln.split()[1:]) for ln in out}) == len(reps):
                print(f"W n={n}: count={len(reps)} separating window w(n)={L}  (n+1={n + 1})", flush=True)
                break


if __name__ == "__main__":
    main()
