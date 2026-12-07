"""Re-use of near-wall states at bad events. For each seed, over pairs of bad times k < k',
lam = common prefix length of G^k(y) and G^k'(y) (cells from the wall). Report per width the
max lam, the pair, and max lam/(k'-k). Rule 90 zero seed for comparison."""
import json, sys
from multiprocessing import Pool
from dev_lib import orbit, R90G


def lcp(a, b):
    x = a ^ b
    return (x & -x).bit_length() - 1 if x else 10**9


def scan(rows):
    bad = [(k, r) for k, r in enumerate(rows) if r & 1]
    best = (0, None)
    bestratio = (0.0, None)
    for i in range(len(bad)):
        for j in range(i + 1, len(bad)):
            (k, a), (k2, b) = bad[i], bad[j]
            lam = lcp(a, b)
            if lam > best[0]:
                best = (lam, (k, k2))
            if lam / (k2 - k) > bestratio[0]:
                bestratio = (lam / (k2 - k), (k, k2, lam))
    return best, bestratio


def work(rng):
    out = []
    for y in range(*rng):
        rows, k, c = orbit(y)
        (lam, pr), (rat, pr2) = scan(rows)
        out.append((y, lam, pr, rat, pr2))
    return out


if __name__ == "__main__":
    W = int(sys.argv[1])
    res = []
    with Pool(3) as p:
        for r in p.imap_unordered(work, [(a, a + 4096) for a in range(0, 1 << W, 4096)]):
            res.extend(r)
    summ = {}
    for w in range(2, W + 1):
        sub = [r for r in res if (1 << (w - 1)) <= r[0] < (1 << w)]
        m = max(sub, key=lambda r: r[1])
        mr = max(sub, key=lambda r: r[3])
        summ[w] = dict(max_lcp=m[1], seed=m[0], pair=m[2], max_ratio=round(mr[3], 3), ratio_seed=mr[0], ratio_pair=mr[4])
    rows, y = [], 0
    for k in range(4096):
        rows.append(y)
        y = R90G(y)
    bad = [k for k, r in enumerate(rows) if r & 1]
    # rule 90: lcp between consecutive bad rows and between bad rows k and 2k-ish
    r90 = [(k, k2, lcp(rows[k], rows[k2])) for k, k2 in [(1, 2), (2, 8), (8, 32), (32, 128), (128, 512), (512, 2048)]]
    out = dict(rule30=summ, rule90_zero_lcp_samples=r90, rule90_bad_count_lt4096=len(bad))
    print(json.dumps(out, indent=1))
    json.dump(out, open(f"dev_reuse_W{W}.json", "w"), indent=1)
