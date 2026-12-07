"""Sampled-word obstructions under prescribed centre drives, replayed on every control.

R5 (c227f1a19f95bfdf): alternating centre, even samples of site 1: no 11, no 00000.
42631811e7474f41: five successive zero-phase zeros impossible.
393cc1f083f6401a / 61123c467d131a0a: centre (011)^inf, sampled column 1 at phase 0 has no 100.
r30-src-missing-observation-words: drive 01 stride 2 misses 11; drive 0111 stride 4 misses 11;
drive 0011 stride 4 misses 010; drive 0011 stride 8 misses 10101.
"""
import itertools
from lbB_common import RULES, step_half


def sampled_words(rule, drive, stride, nsamples, width):
    """All words (site-1 value at times 0, stride, 2*stride, ...) over all initial right rows
    supported in 1..width, driven by the periodic centre word `drive` (c_t = drive[t mod p])."""
    p = len(drive)
    words = set()
    for bits in itertools.product((0, 1), repeat=width):
        row = list(bits)
        w = []
        for t in range(stride * (nsamples - 1) + 1):
            if t % stride == 0:
                w.append(row[0] if row else 0)
            row = step_half(rule, row, drive[t % p])
        words.add(tuple(w))
    return words


def factors(words, L):
    out = set()
    for w in words:
        for i in range(len(w) - L + 1):
            out.add(w[i:i + L])
    return out


for rule in RULES:
    print(f"=== Rule {rule}")
    # alternating centre c_(2k)=0, c_(2k+1)=1; samples rho_k = s(2k,1); 9-cell cone gives 5 samples
    W = sampled_words(rule, (0, 1), 2, 5, 9)
    f2, f5 = factors(W, 2), factors(W, 5)
    print("  alternating drive, even samples: 11 occurs:", (1, 1) in f2,
          "| 00000 occurs:", (0, 0, 0, 0, 0) in f5, "| #5-words:", len(W))
    # centre (011)^inf, samples a_n = s(3n,1) at phase 0; look after first sampled 1
    W = sampled_words(rule, (0, 1, 1), 3, 6, 12)
    seen100 = False
    for w in W:
        if 1 in w:
            i = w.index(1)
            tail = w[i:]
            if any(tail[j:j + 3] == (1, 0, 0) for j in range(len(tail) - 2)):
                seen100 = True
    print("  (011) drive, phase-0 samples: 100 after first sampled 1 occurs:", seen100)
    # src missing words
    for drive, stride, target in (((0, 1), 2, (1, 1)), ((0, 1, 1, 1), 4, (1, 1)),
                                  ((0, 0, 1, 1), 4, (0, 1, 0)), ((0, 0, 1, 1), 8, (1, 0, 1, 0, 1))):
        L = len(target)
        width = stride * (L - 1) + 2
        if width > 14:
            print(f"  drive {''.join(map(str,drive))} stride {stride}: word {''.join(map(str,target))}: not replayed (2^{width} cones)")
            continue
        W = sampled_words(rule, drive, stride, L, width)
        print(f"  drive {''.join(map(str,drive))} stride {stride}: word {''.join(map(str,target))} occurs:",
              target in W, f"(width {width}, {len(W)} distinct words)")
