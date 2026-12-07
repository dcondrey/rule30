"""P3: does the itinerary word A (Phi-transform of B^h(0), section 4 of
RESULTS-p3-implicit-boundary-investigation.md) admit a sublinear grammar
representation, i.e. is direction 1 of the open note (Phi/K-automaton
route to a sublinear itinerary evaluator) even possible in the SLP/grammar
model?

Any straight-line-grammar (context-free grammar producing exactly one
string) of size g for a length-n string has g >= z, the LZ77 factor count,
because every LZ77 factor is realizable as a grammar-derivable substring
occurrence (Rytter 2003 / Charikar et al. 2005, the standard z <= g bound
used throughout the SLP-compression literature). So z(n) = Theta(n) on the
actual word A is a rigorous kill: no grammar-based (hence no SLP/repeat-
transduction-based) representation of A can be sublinear, independent of
which specific construction is tried.

Pre-registered kill: z(h)/h does not shrink with h (stays flat or grows),
or z(h) tracks the i.i.d. random control within noise, rather than the
periodic control (z = O(log n)). Either observation closes direction 1 in
the grammar model.

Word source: p3_itinerary_conjugacy.k_prefix, state 'B', applied h times
starting from x=0, exactly as used for the two-time density measurement
(RESULTS-p3-two-time-density-refuted.md) -- reused verified module, no new
generation logic for the itinerary side.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from p3_itinerary_conjugacy import k_prefix, prefix_digits


def itinerary_word(h, digits):
    x = 0
    for _ in range(h):
        x = k_prefix(x, digits, 'B')
    return prefix_digits(x, digits)


def lz77_factor_count_fast(s):
    """Standard forward-extension LZ77 count using a suffix-automaton-free
    O(n^2) scan restricted to the practical sizes tested (n <= 2000). Correct
    reference semantics: at position i, find the longest prefix of s[i:] that
    occurs starting at some j < i, extending past i is allowed (self-ref)."""
    n = len(s)
    i = 0
    factors = 0
    while i < n:
        best = 0
        for j in range(i):
            k = 0
            while i + k < n and s[j + (k % (i - j))] == s[i + k]:
                k += 1
            if k > best:
                best = k
        factors += 1
        i += max(1, best)
    return factors


def run():
    random.seed(0)
    sizes = [64, 128, 256, 512, 1024]
    rows = []
    for n in sizes:
        h = n  # one digit per generator application, matches k_prefix usage above
        real = itinerary_word(h, n)
        periodic = ([0, 1, 2, 3] * (n // 4 + 1))[:n]
        rand = [random.randrange(4) for _ in range(n)]
        z_real = lz77_factor_count_fast(real)
        z_periodic = lz77_factor_count_fast(periodic)
        z_random = lz77_factor_count_fast(rand)
        rows.append({
            "n": n, "z_real": z_real, "z_periodic": z_periodic, "z_random": z_random,
            "z_real_over_n": round(z_real / n, 4),
            "z_periodic_over_n": round(z_periodic / n, 4),
            "z_random_over_n": round(z_random / n, 4),
        })
        print(rows[-1])
    ratios = [r["z_real_over_n"] for r in rows]
    flat_or_growing = ratios[-1] >= ratios[0] * 0.8  # not shrinking materially
    tracks_random = abs(rows[-1]["z_real_over_n"] - rows[-1]["z_random_over_n"]) < 0.15 * rows[-1]["z_random_over_n"]
    verdict = "KILL" if (flat_or_growing or tracks_random) else "LIVE"
    result = {
        "schema": "rule30.p3-itinerary-grammar-lower-bound.v1",
        "claim": "z(h)/h for the real itinerary word A, vs periodic and i.i.d. random controls",
        "rows": rows,
        "flat_or_growing_ratio": flat_or_growing,
        "tracks_random_control": tracks_random,
        "verdict": verdict,
    }
    out = Path(__file__).with_name("p3-itinerary-grammar-lower-bound.json")
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verdict": verdict}, indent=2))


if __name__ == "__main__":
    run()
