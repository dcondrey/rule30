import json, numpy as np
import source_control_check as S   # reuses helpers; its module-level run already executed
T, U, X = S.T, S.U, S.X
rows = S.diagram(lambda a, b, c: (a ^ b) | c); B = S.series(rows)
Q = [np.zeros((X, U), np.uint8) for _ in range(T + 1)]; Q[0][T, 0] = 1
for d in (-1, 0, 1): Q[1][T + d, 0] = 1
Binv = S.inv_series(B); E = [Binv[n] ^ Q[n] for n in range(T + 1)]
M = []
for n in range(T + 1):
    m = Q[n].copy(); m[:, 1:] ^= E[n][:, :-1]; M.append(m)
Gu = S.inv_series(M)
c = [int(sum(int(Gu[n][T, b]) << b for b in range(U))) for n in range(T + 1)]
centre = [rows[n].get(0, 0) for n in range(T + 1)]
ok_centre = [bin(v).count("1") & 1 for v in c] == centre
# cubic solution as before
def smul(a, b):
    r = [0] * (T + 1)
    for i in range(T + 1):
        if a[i]:
            for j in range(T + 1 - i): r[i + j] ^= S.pmul(a[i], b[j])
    return r
s_ = [0] * (T + 1)
for _ in range(T + 2):
    s3 = smul(smul(s_, s_), s_); s2 = smul(s_, s_); new = [0] * (T + 1)
    for i in range(T + 1): new[i] = s3[i] ^ (S.pmul(s2[i - 2], 2) if i >= 2 else 0)
    new[2] ^= 1; new[3] ^= 3; s_ = new
num = [0] * (T + 1); num[0] ^= 1; num[1] ^= 1
for i in range(T + 1): num[i] ^= s_[i]
den = smul(s_, s_); den[0] ^= 1
inv = [1] + [0] * T
for n in range(1, T + 1):
    v = 0
    for k in range(1, n + 1): v ^= S.pmul(den[k], inv[n - k])
    inv[n] = v
c190 = smul(num, inv)
cubic_ok = all(c190[n] == c[n] for n in range(T + 1))
tab = []
for N in range(1, 15):
    D = S.bareiss([[c[i + j] for j in range(N)] for i in range(N)]); o = S.ord1(D) if D else None
    tab.append((N, int(D != 0), o, None if o is None else bool(o >= 2 * (N - 4))))
print("rule190: c(1)=centre", ok_centre, "| cubic matches marked series", cubic_ok)
print("N, D!=0, ord_{u+1}, ord>=2(N-4):", tab)
json.dump(dict(centre_ok=ok_centre, cubic_ok=cubic_ok, table=tab), open("rule190_check.json", "w"))
