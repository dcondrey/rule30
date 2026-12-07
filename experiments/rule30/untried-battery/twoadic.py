"""N-th 2-adic complexity (Klapper-Goresky): for s_0..s_(N-1) let a = sum s_i 2^i. Euclid on (2^N, a) gives pairs (r_i, t_i) with
r_i = t_i * a (mod 2^N); the complexity is the least bit length of max(r_i, |t_i|) over i (rational p/q = r/t with q odd handled
by requiring t odd is not enforced: the quantity reported is log2 of the smallest height of a rational approximation, a lower
bound used as the statistic; the same quantity is computed for the null)."""
import sys, glob, random, math
from multiprocessing import Pool
def height_bits(bits):
    N = len(bits); a = 0
    for i, b in enumerate(bits):
        if b: a |= 1 << i
    r0, r1, t0, t1 = 1 << N, a, 0, 1
    best = max(r1, abs(t1)).bit_length() if a else 0
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
        h = max(r1, abs(t1)).bit_length()
        if h < best: best = h
        if r1 < (1 << (N // 2 - 4)) and abs(t1) > (1 << (N // 2 + 4)): break
    return best
def from_file(path, N):
    b = open(path, "rb").read()[:(N + 7) // 8]
    return [(b[i >> 3] >> (7 - (i & 7))) & 1 for i in range(N)]
def null_one(args):
    seed, N = args
    rnd = random.Random(seed)
    return height_bits([rnd.getrandbits(1) for _ in range(N)])
if __name__ == "__main__":
    path = sys.argv[1]
    # sanity: periodic and Thue-Morse
    per = [1, 1, 0, 1, 0, 0, 1]
    print("sanity: period-7 N=4096:", height_bits([per[i % 7] for i in range(4096)]), "Thue-Morse N=4096:", height_bits([bin(i).count('1') & 1 for i in range(4096)]))
    with Pool(8) as pool:
        for k in range(8, 16):
            N = 1 << k
            reps = 200 if k <= 12 else (100 if k <= 14 else 40)
            nul = pool.map(null_one, [(s, N) for s in range(reps)])
            cen = height_bits(from_file(path, N))
            m = sum(nul) / len(nul); sd = (sum((x - m) ** 2 for x in nul) / (len(nul) - 1)) ** .5
            out = cen < min(nul) or cen > max(nul)
            print(f"N=2^{k}: centre {cen}  null n={len(nul)} mean {m:.1f} sd {sd:.2f} range [{min(nul)}, {max(nul)}]  N/2={N//2} {'OUT' if out else ''}", flush=True)
