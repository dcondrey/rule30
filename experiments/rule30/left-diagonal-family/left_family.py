import numpy as np, json, sys
T, K = 16000, 4000
def simulate(seed_positions, T, drive=None):
    """Full line (drive None) or left half-plane with x_0(t)=drive(t) (positions <= -1 evolve, column 0 forced)."""
    off = T + 8
    x = np.zeros(2*T + 16, dtype=np.uint8)
    for p in seed_positions: x[off + p] = 1
    rows = np.zeros((T, 2*T+16), dtype=np.uint8)
    for t in range(T):
        if drive is not None: x[off] = drive[t]; x[off+1:] = 0
        rows[t] = x
        xl = np.roll(x, 1); xr = np.roll(x, -1); x = xl ^ (x | xr); x[0]=0; x[-1]=0
    return rows, off
def eventual(seq, minlen=512, maxp=4096):
    s = np.asarray(seq, dtype=np.uint8); n = len(s); p = 1
    while p <= maxp and p*4 + minlen <= n:
        bad = np.nonzero(s[p:] != s[:-p])[0]
        rho = 0 if len(bad)==0 else int(bad[-1]) + 1
        if n - rho >= max(4*p, minlen): return rho, p
        p *= 2
    return None
def left_family(rows, off, K, W=0):
    """E_k(t) = x_{k-t-W}(t) measured from the left edge at -W-t; returns dict k -> (rho, pi, birth_t)."""
    out = {}
    T = rows.shape[0]
    for k in range(K+1):
        ts = np.arange(T); pos = k - ts - W
        ok = (pos <= rows.shape[1]-off-1) & (pos >= -(off))
        tb = int(np.nonzero(ok)[0][0]); seq = rows[tb:, 0][:0]  # placeholder
        seq = rows[np.arange(tb, T), off + k - np.arange(tb, T) - W]
        if drive_mode: seq = seq[(k - np.arange(tb, T) - W) <= -1]; tb = max(tb, k - W + 1)
        r = eventual(seq)
        out[k] = (r, tb)
    return out
# --- single seed
drive_mode = False
rows, off = simulate([0], T)
fam = left_family(rows, off, K)
res = {k: v[0] for k, v in fam.items()}
und = [k for k, r in res.items() if r is None]
ks = np.array([k for k in range(K+1) if res[k]]); rho = np.array([res[k][0] for k in ks]); pi = np.array([res[k][1] for k in ks])
slope = np.polyfit(ks[ks>200], rho[ks>200], 1)[0]
print("single seed: undetermined", len(und), "| max period", int(pi.max()), "| rho slope", round(slope,4), "| centre in periodic regime for k:", [int(k) for k in ks if k//2 >= res[k][0]][-6:])
print("period by k:", {int(k): int(res[k][1]) for k in [8,16,32,64,128,256,512,1024,2048,3000,4000] if res.get(k)})
# doublings: k where pi_k > max(pi_{k-1}, pi_{k-2}); check E_{k-1} eventually zero there
dbl = [int(k) for k in ks[2:] if res[k] and res[k-1] and res[k-2] and res[k][1] > max(res[k-1][1], res[k-2][1])]
def tail_zero(k):
    tb = fam[k][1]; seq = rows[np.arange(tb, T), off + k - np.arange(tb, T)]; return bool((seq[-2000:] == 0).all())
print("doubling diagonals:", dbl, "| E_{k-1} eventually zero at each:", [tail_zero(k-1) for k in dbl])
# integrate-and-reset identity check: E_k(t) = 1 XOR parity(E_{k-2} on [t', t-1]), t' = last s<t with E_{k-1}(s)=1
import random; rng = random.Random(0); bad = 0; tested = 0
for _ in range(20000):
    k = rng.randint(3, 3000); t = rng.randint(k, T-1)   # t >= k so all three diagonals exist back to birth of k
    Ekm1 = lambda s: rows[s, off + k-1-s]; Ekm2 = lambda s: rows[s, off + k-2-s]
    s = t-1
    while s >= (k-1+1)//2 and Ekm1(s) == 0: s -= 1
    if s < (k-1+1)//2: continue
    par = 0
    for u in range(s, t): par ^= int(Ekm2(u))
    tested += 1; bad += int(rows[t, off + k - t]) != (1 ^ par)
print("integrate-and-reset identity: tested", tested, "failures", bad)
# front position: time when E_k becomes periodic, in absolute time and position
tau = np.array([fam[k][1] + res[k][0] for k in ks]); posf = ks - tau
print("front: tau_k/k ~", round(float(np.polyfit(ks[ks>200], tau[ks>200],1)[0]),3), "; position/time ~", round(float(np.polyfit(tau[ks>200], posf[ks>200],1)[0]),3))
json.dump({"single": {int(k): res[k] for k in ks}, "doublings": dbl}, open("leftdiag2.json","w"))
# --- driven LHP with periodic 0111 and a random finite left row of width 12
drive_mode = True
rng = random.Random(5); L = [-(i+1) for i in range(12) if rng.random() < 0.5] or [-1]
T2, K2 = 12000, 3000
c = [(0,1,1,1)[t % 4] for t in range(T2)]
rows, off = simulate(L, T2, drive=c)
fam2 = left_family(rows, off, K2, W=12)
res2 = {k: v[0] for k, v in fam2.items()}
ks2 = np.array([k for k in range(K2+1) if res2[k]]); rho2 = np.array([res2[k][0] for k in ks2]); pi2 = np.array([res2[k][1] for k in ks2])
print("LHP 0111, L =", sorted(L), ": undetermined", sum(1 for k in res2 if res2[k] is None), "| max period", int(pi2.max()), "| rho slope", round(float(np.polyfit(ks2[ks2>200], rho2[ks2>200],1)[0]),4))
print("period by k:", {int(k): int(res2[k][1]) for k in [16,64,256,1024,2048,3000] if res2.get(k)})
