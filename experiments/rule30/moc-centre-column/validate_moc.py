"""Brute-force check of moc.c: M(N) = least m such that s[i..i+m-1] -> s[i+m] is a function for all i with i+m < N."""
import subprocess, random, sys
def brute(s):
    out = []
    for N in range(1, len(s) + 1):
        m = 0
        while True:
            d = {}; ok = True
            for i in range(0, N - m):
                k = tuple(s[i:i + m]); v = s[i + m]
                if d.setdefault(k, v) != v: ok = False; break
            if ok: break
            m += 1
        out.append(m)
    return out
random.seed(7); bad = 0; tests = 0
for t in range(500):
    N = random.randint(2, 120 if t < 480 else 400)
    kind = t % 4
    if kind == 0: s = [random.randint(0, 1) for _ in range(N)]
    elif kind == 1: p = [random.randint(0, 1) for _ in range(random.randint(1, 9))]; s = [p[i % len(p)] for i in range(N)]
    elif kind == 2: s = [bin(i).count("1") & 1 for i in range(N)]
    else: s = [1 if random.random() < 0.9 else 0 for _ in range(N)]
    open("/tmp/moc_vec.bin", "wb").write(bytes(int("".join(map(str, s[i:i + 8] + [0] * (8 - len(s[i:i + 8])))), 2) for i in range(0, N, 8)))
    r = subprocess.run(["./moc", "file", "/tmp/moc_vec.bin", str(N), "all"], capture_output=True, text=True).stdout.split("\n")
    got = {int(l.split()[0]): int(l.split()[1]) for l in r if l}
    exp = brute(s)
    for n in range(1, N + 1):
        if n in got:
            tests += 1
            if got[n] != exp[n - 1]: bad += 1; print("MISMATCH", N, n, got[n], exp[n - 1], kind)
print("checked", tests, "values; mismatches", bad)
