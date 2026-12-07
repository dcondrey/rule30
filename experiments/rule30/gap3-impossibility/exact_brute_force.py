"""Independent, EXACT (not sound-over-approximate) check that the pattern
"gap-2, gap-2, gap-3" (anchored right after an observed 1) does not occur
for a fully free/arbitrary initial right row -- i.e. at fresh alternating
onset with no periodicity assumption at all.

Reuses experiments/rule30/p1-period2-invariant/right_trace_forbidden.py
READ-ONLY (numeric_rho / realized_language), which enumerates every
possible outcome for an unconstrained initial row of exactly the width the
light cone requires for `length` observed samples (2*length-1 bits). This
is EXACT exhaustive enumeration, not an over-approximation, so absence at
any tested length is a direct exact proof for that length, and absence is
monotone non-increasing in length (any longer achievable word restricts to
a shorter achievable word), so once absent it stays absent at every larger
length and hence at every later onset (same "shift" argument as Lemma U in
docs/rule30/RESULTS-terminal-period-core-obstruction.md section 3).

This does not replace the strip check in gap3_probe.py; it is a second,
independent, exact cross-check of ONE of its findings, using a completely
different method and a different frozen module.
"""
from __future__ import annotations
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
P1DIR = HERE.parent / "p1-period2-invariant"
sys.path.insert(0, str(P1DIR))
sys.dont_write_bytecode = True

from right_trace_forbidden import realized_language  # noqa: E402 (frozen, read-only import)

GAP_WORD = {1: '01', 2: '001', 3: '0001', 4: '00001'}


def anchored_pattern(gaps):
    return '1' + ''.join(GAP_WORD[g] for g in gaps)


def check(gaps, lengths):
    pat = anchored_pattern(gaps)
    out = {'gaps': gaps, 'pattern': pat, 'pattern_len': len(pat), 'rows': []}
    for L in lengths:
        if L < len(pat):
            continue
        t0 = time.time()
        lang = realized_language(L, rule30=True)
        present = any(w.startswith(pat) for w in lang)
        out['rows'].append(dict(L=L, language_size=len(lang),
                                 pattern_present=present,
                                 seconds=round(time.time() - t0, 2)))
        print(out['rows'][-1], flush=True)
    return out


def main():
    import json
    results = {}
    print("=== pattern 2,2,3 (anchored) ===")
    results['2_2_3'] = check([2, 2, 3], [10, 11, 12])
    (HERE / "exact-brute-force-results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == '__main__':
    main()
