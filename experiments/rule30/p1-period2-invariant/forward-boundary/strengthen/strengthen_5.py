"""Item 5: periods of the purely periodic words of R_60 (r_exact_language_m60.json), every p <= 30
checked exactly: a length-60 word is purely p-periodic iff w[i] = w[i+p] for all i < 60 - p."""
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
lang = json.load(open(os.path.join(HERE, "..", "..", "uc", "r1-hardcore", "r_exact_language_m60.json")))
words = lang["words_last_length"]
assert all(len(w) == 60 for w in words)
print(f"R_60: {len(words)} words (recorded count {lang['counts'][59]})")
by_min_period = Counter()
per_p = Counter()
examples = {}
for w in words:
    mins = None
    for p in range(1, 31):
        if all(w[i] == w[i + p] for i in range(60 - p)):
            per_p[p] += 1
            if mins is None:
                mins = p
                examples.setdefault(p, set()).add(w[:p])
    if mins is not None:
        by_min_period[mins] += 1
print(f"periods p <= 30 present (word p-periodic, not necessarily minimal): {sorted(per_p.items())}")
print(f"minimal period, count of words: {sorted(by_min_period.items())}")
for p in sorted(examples):
    print(f"  minimal period {p}: {len(examples[p])} distinct periodic blocks: {sorted(examples[p])}")
absent = [p for p in range(1, 31) if p not in per_p]
print(f"periods absent among 1..30: {absent}")
json.dump(dict(n_words=len(words), periodic_by_p=dict(sorted(per_p.items())), minimal=dict(sorted(by_min_period.items())),
               blocks={p: sorted(v) for p, v in examples.items()}, absent=absent),
          open(os.path.join(HERE, "strengthen_5.json"), "w"), indent=1)
