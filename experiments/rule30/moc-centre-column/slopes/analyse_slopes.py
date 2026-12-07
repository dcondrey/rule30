import glob
def loadnull(k):
    v = []
    for f in glob.glob("../out/null*_*.txt"):
        for l in open(f):
            n, m = l.split()
            if int(n) == (1 << k): v.append(int(m))
    return v
for k in (14, 16, 18, 20):
    v = loadnull(k); n = len(v); mean = sum(v) / n; sd = (sum((x - mean) ** 2 for x in v) / (n - 1)) ** .5; mx = max(v)
    rows = [tuple(map(int, l.split())) for l in open(f"results/M_{k}.txt")]
    M = {j - 64: m for j, m, s in rows}; S = {j - 64: s for j, m, s in rows}
    st = {j: M[j] > mx for j in M}
    def edge(sign):
        for j in range(1, 65):
            jj = sign * j
            if st[jj]:
                ahead = [st.get(jj + sign * i, True) for i in (1, 2, 3)]
                if all(ahead) or abs(jj) == 64: return jj
        return sign * 64
    L, R = edge(-1), edge(1)
    print(f"2^{k}: null n={n} mean={mean:.2f} sd={sd:.2f} max={mx} | band edges L={L} ({L/64:.3f}) R={R} ({R/64:.3f}) | structured {sum(st.values())}/129 | shuffled structured {sum(S[j] > mx for j in S)}/129 | centre M={M[0]}")
    print("   M by j (step 4):", " ".join(f"{j}:{M[j]}" for j in range(-64, 65, 4)))
