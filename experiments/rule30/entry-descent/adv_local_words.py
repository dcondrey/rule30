"""Which bad-event words b_0..b_m can occur at all, from any row (no seed or entry constraint)?

b_0..b_m depend only on cells 1..4m+1 of the row, so enumerating all 2^(4m+1) prefixes gives the
exact set of realisable words of length m+1. Reports, for m <= 5, the forbidden words and the
maximum number of ones in a realisable word (a local density cap a rank argument may use).
Writes adv_local_words.json.
"""
import json

from adv_lib import HERE, G


def main():
    out = {}
    for m in range(1, 6):
        L = 4 * m + 1
        seen = set()
        for y in range(1 << L):
            w, z = 0, y
            for k in range(m + 1):
                w |= (z & 1) << k
                z = G(z)
            seen.add(w)
        words = 1 << (m + 1)
        forb = [format(w, "0%db" % (m + 1))[::-1] for w in range(words) if w not in seen]
        out[m + 1] = dict(prefix_cells=L, realisable=len(seen), of=words, forbidden_b0_first=forb,
                          max_ones=max(bin(w).count("1") for w in seen))
        print(m + 1, out[m + 1]["realisable"], "/", words, "max ones", out[m + 1]["max_ones"],
              "forbidden", forb[:12], flush=True)
    (HERE / "adv_local_words.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
