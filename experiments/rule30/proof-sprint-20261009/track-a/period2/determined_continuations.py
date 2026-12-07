"""Driver for determined_continuation.c (task 3 of addendum 4): exit times of determined continuations.

For a prefix u of length m the continuation h(m), h(m+1), ... is fixed by L(2j+1) = 0 (determined_continuation.c);
three exits are measured, each relative to m: e11 = (first j with h(j) = h(j+1) = 1) - m + 1, the number of
determined bits written before a 11 is complete (a proved forbidden factor, so the continuation has certainly
left H); eP = (first n with h(0..n-1) not in P_n) - m, the number of determined bits before the word leaves the
exact prefix language (P_n from response_language_sat_n{N}.json, certified by SAT to n = N; eP <= e11);
eZ = (first j >= m with L(2j+2) = 1) - m, the number of determined bits before the first failed even check
(the exit from Z_{2m}, independent of H); eC = min(eZ, eP), the number of determined bits a row with left half
[-2m, -1] and this prefix can carry at all (either exit ends the sustain), so 2 eC is the zero run of the completion
past position 2m and max eC over P_m is K(2m, 0)/2 up to the parity of positions. Populations: every no-11 prefix of length m (m = 8..16) and every
realisable prefix u in P_m (m = 8..N-1), the latter with eP. Gate: an independent Python completion (big-integer
bit-vectors, completion_dependency.py's recurrence) recomputes the continuation of 200 random prefixes.
Pre-registered reading: a uniform bound on eP (or e11) over all m and all u in P_m, flat in m, is the finite form of
(II); a maximum that grows with m kills it. Usage: determined_continuations.py N B [mmax]"""
import sys, os, json, subprocess, random, collections
HERE = os.path.dirname(os.path.abspath(__file__))
N, B = int(sys.argv[1]), int(sys.argv[2]); MMAX = int(sys.argv[3]) if len(sys.argv) > 3 else N

def load_language(path):
    """The language file, or its gzip twin when only that is present (the .json.gz is what the repository keeps)."""
    import gzip
    if os.path.exists(path): return json.load(open(path))
    return json.load(gzip.open(path + ".gz", "rt"))
J = load_language(os.path.join(HERE, "logs", f"response_language_sat_n{N}.json"))
P = {n: set(J["P"][str(n)]) for n in range(1, N + 1)}
EXE = os.path.join(HERE, "determined_continuation")

def py_completion(h, kmax):
    T = 2 * len(h) + 4; mask = (1 << T) - 1
    C0 = sum(((t % 2) << t) for t in range(T)); X1 = sum((h[s] << (2 * s)) for s in range(len(h)))
    B_, A = C0, ((C0 >> 1) ^ (C0 | X1)) & mask; L = [None]
    for k in range(1, kmax + 1):
        L.append(A & 1); A, B_ = ((A >> 1) ^ (A | B_)) & mask, A
    return L

def py_continuation(u, Bn):
    h = list(u)
    for j in range(len(u), len(u) + Bn):
        h.append(0); L0 = py_completion(h, 2 * j + 2)
        h[-1] = 1; L1 = py_completion(h, 2 * j + 2)
        assert L0[2 * j + 1] != L1[2 * j + 1]
        h[-1] = 0 if L0[2 * j + 1] == 0 else 1
    return h[len(u):]

def run(mode, arg, Bn):
    out = subprocess.run([EXE, str(Bn), mode, arg], capture_output=True, text=True, check=True).stdout
    rows = []
    for line in out.splitlines():
        u, cont, a, b, c = line.split()
        rows.append((u, cont, int(a.split("=")[1]), int(b.split("=")[1]), int(c.split("=")[1])))
    return rows

# gate
rng = random.Random(1)
tmp = os.path.join(HERE, "logs", "dc_gate_prefixes.txt")
with open(tmp, "w") as f:
    pref = []
    for _ in range(200):
        m = rng.randint(4, 30); u = [rng.randint(0, 1) for _ in range(m)]; pref.append(u); f.write("".join(map(str, u)) + "\n")
rows = run("file", tmp, 20)
for (u, cont, *_), uu in zip(rows, pref):
    assert [int(c) for c in cont] == py_continuation(uu, 20), (u, cont)
print("gate: 200 random prefixes, C continuation equals the independent Python completion", flush=True)

def summarise(rows, m, label, with_P):
    e11, eZ, eP, eC = [], [], [], []
    for u, cont, f11, ff, l2m in rows:
        h = [int(c) for c in u + cont]
        if "11" in u: continue
        e11.append((f11 - m + 2) if f11 >= 0 else B + 1)          # bits written when the 11 is complete: j+1-m+1
        eZ.append((ff - m + 1) if ff >= 0 else B + 1)
        if with_P:
            n = m + 1
            while n <= min(len(h), N) and "".join(map(str, h[:n])) in P[n]: n += 1
            eP.append(n - m if n <= N else B + 1)  # B+1: still in P at n = N (not decided)
            eC.append(min(eZ[-1], eP[-1]))
    def desc(xs):
        c = collections.Counter(xs); mx = max(xs); cap = c.get(B + 1, 0)
        return (f"n={len(xs)} max={mx if mx <= B else f'>{B}'} mean={sum(x for x in xs if x <= B)/max(1,len([x for x in xs if x <= B])):.2f} "
                f"undecided={cap} hist=" + " ".join(f"{k}:{c[k]}" for k in sorted(c) if k <= B))
    print(f"m={m:3d} {label}")
    print(f"   e11 (bits to a complete 11): {desc(e11)}")
    print(f"   eZ  (bits to first failed even check): {desc(eZ)}")
    if with_P:
        print(f"   eP  (bits to leave P_n, certified to n={N}): {desc(eP)}")
        print(f"   eC  = min(eZ, eP): {desc(eC)}")
    return max(e11), max(eZ), (max(eP) if eP else None), (max(eC) if eC else None)

print(f"B={B} determined bits per prefix; exits relative to m; '{B+1}' = no exit within B")
maxes = {}
for m in range(8, 17):
    maxes[("all", m)] = summarise(run("all", str(m), B), m, "all no-11 prefixes of length m", False)
for m in range(8, min(N, MMAX + 1)):
    fn = os.path.join(HERE, "logs", "dc_prefixes_tmp.txt")
    with open(fn, "w") as f:
        for u in sorted(P[m]): f.write(u + "\n")
    maxes[("P", m)] = summarise(run("file", fn, B), m, f"realisable prefixes P_m (|P_m|={len(P[m])})", True)
print("maximum exit times by m (population: max e11, max eZ, max eP, max eC):")
for key in sorted(maxes): print(f"  {key[0]:3s} m={key[1]:3d}: {maxes[key]}")
