"""Phase-0 against phase-1 response language (addendum 4, task 1): counts, intersection and union every four
samples, the minimal forbidden words of each phase to length 14, the phase-1 forbidden-word counts by length and
the phase-1 call counts. A phase-1 row one step later is a phase-0 row, so P^1_n is contained in P^0_n; the table
shows the containment as |P^0 ∩ P^1| = |P^1|. Usage: phase_language_comparison.py N"""
import sys, os, json, gzip, collections
HERE = os.path.dirname(os.path.abspath(__file__))
N = int(sys.argv[1])

def load_language(path):
    if os.path.exists(path): return json.load(open(path))
    return json.load(gzip.open(path + ".gz", "rt"))
J0 = load_language(os.path.join(HERE, "logs", f"response_language_sat_n{N}.json"))
J1 = load_language(os.path.join(HERE, "logs", f"response_language_sat_n{N}_f1.json"))
print("n |P^0_n| |P^1_n| |P^0 ∩ P^1| |P^0 ∪ P^1| (phase 0: drive t mod 2, h(s)=x_1(2s); phase 1: drive (t+1) mod 2, h(s)=x_1(2s+1))")
for n in range(4, N + 1, 4):
    A, B = set(J0["P"][str(n)]), set(J1["P"][str(n)])
    print(f"{n:3d} {len(A):6d} {len(B):6d} {len(A & B):6d} {len(A | B):6d}")
for f, J in ((0, J0), (1, J1)):
    print(f"minimal forbidden words to length 14, phase {f}:", [w for n, w in J["minimal_forbidden"] if n <= 14])
print("counts of minimal forbidden words by length, phase 1:", dict(sorted(collections.Counter(n for n, w in J1["minimal_forbidden"]).items())))
print("phase 1 calls:", J1["calls"])
