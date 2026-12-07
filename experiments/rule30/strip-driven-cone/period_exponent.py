"""Entry block against the strip's period exponent, every seed of width 2..WMAX.

For a seed of width w the strip A = d_(w-1) has period 2^e with e <= w-1 (Lemma S); e is computed exactly from the
diagonal cascade (each diagonal's period is L or 2L, L = lcm of its parents' periods, by the parity of the OR over L).
Prints, per (w, e), the number of seeds and the largest entry block, to test whether the worst case follows e or w.
Usage: uv run --no-project python period_exponent.py WMAX   -> writes period_exponent.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from exact_fw import member, step, drive


def entry_block(s, T=8000):
    row = s
    for t in range(T + 1):
        if t % 4 == 0 and member(row) is not None: return t // 4
        row = step(row, drive[t % 4])
    return -1


def period_exponent(s, w):
    """exact period of d_(w-1) and d_(w-2) via the cascade: diagonals as bit sequences over one period"""
    # d_k(0) = x_(w-k)(0) = bit (w-k-1) of s
    per = {0: 1, -1: 1}
    seq = {0: [1], -1: [0]}
    for k in range(1, w):
        L = max(per[k - 1], per[k - 2])          # periods are powers of two, so lcm = max
        a, b = seq[k - 1], seq[k - 2]
        sk = [(a[t % len(a)] | b[t % len(b)]) for t in range(L)]
        d0 = (s >> (w - k - 1)) & 1
        d = [d0]
        for t in range(2 * L - 1):
            d.append(d[-1] ^ sk[t % L])
        sigma = sum(sk) & 1
        per[k] = 2 * L if sigma else L
        seq[k] = d[:per[k]]
    return per[w - 1].bit_length() - 1, per[w - 2].bit_length() - 1 if w >= 2 else 0


def main():
    W = int(sys.argv[1])
    out = {}
    for w in range(2, W + 1):
        tab = {}
        for s in range(1 << (w - 1), 1 << w):
            e, e2 = period_exponent(s, w)
            en = entry_block(s)
            t = tab.setdefault(e, [0, -1, None]); t[0] += 1
            if en > t[1]: t[1], t[2] = en, s
        out[w] = tab
        print(f"w={w:2d}: " + "  ".join(f"e={e}: {c} seeds, max entry {m} (seed {a})" for e, (c, m, a) in sorted(tab.items())), flush=True)
    json.dump({str(w): {str(e): v for e, v in t.items()} for w, t in out.items()}, open(f"{HERE}/period_exponent.json", "w"), indent=1)


if __name__ == "__main__":
    main()
