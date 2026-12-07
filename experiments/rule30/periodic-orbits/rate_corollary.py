"""Rigorous corollary of the rate lemma and the exhaustive census (drive phase 0).

Rule30DrivenLHPRate.lean: if c is P-periodic, the left part y has its leftmost one at -W,
and column -1 satisfies l(t+P) = l(t) for t in [T, T+L), then L + 1 <= T + P + W.
In a finite row whose centre column equals c on [0, H], column -1 at a zero time is
c(t+1) XOR x_1(t) and at a one-time is NOT c(t+1) (the pin), so a P-periodic stretch of
column 1 of the right half gives one of column -1. The census (horizon 3000, P = 8) shows
every right part of width <= W_R has x_1(t+8) = x_1(t) for t in [m+1, 2992), m the recorded
maximum of onset8. So with T = m + 1 and L = 2992 - T, the lemma forbids every nonzero left
part of width W_L with L >= T + 8 + W_L, i.e. W_L <= 2984 - 2T: no such row keeps the
centre equal to c on [0, 3000].
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
out = []
for word, files in (("0111", ["census_0111.json", "census_0111_parts.json"]),
                    ("0011", ["census_0011.json"]), ("0001", ["census_0001.json"])):
    rows = {}
    for f in files:
        for r in json.load(open(os.path.join(HERE, f))):
            if r["T"] == 3000 and r["n_unsettled"] == 0:
                rows[r["W"]] = r
    best = None
    for WR in sorted(rows):
        m = max(rows[w]["max_onset8"] for w in rows if w <= WR)
        WL = 2984 - 2 * (m + 1)
        if WL >= 1:
            best = dict(word=word, right_width=WR, max_onset8=m, left_width_max=WL)
    out.append(best)
    print(best)
json.dump(out, open(os.path.join(HERE, "rate_corollary.json"), "w"), indent=1)
