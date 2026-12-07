"""Factor-closure of R at m <= 10 (every factor of a member is a member), own decider, and the
count of recorded minimal forbidden factors of length <= 13 (the lens's R13 list)."""
import json
import sys

sys.path.insert(0, "experiments/rule30/p1-period2-invariant/crosscheck/realizable-run")
from rcheck import P1, RDecider  # noqa: E402

dec = RDecider(10)
lang = {""}
langs = {0: lang}
for m in range(1, 11):
    lang = {w + b for w in lang for b in "01" if dec.member(w + b)}
    langs[m] = lang
viol = []
checked = 0
for m in range(1, 11):
    for w in langs[m]:
        for i in range(m):
            for j in range(i + 1, m + 1):
                checked += 1
                if w[i:j] not in langs[j - i]:
                    viol.append((w, w[i:j]))
print(f"factor closure m<=10: factors checked={checked} violations={len(viol)} {viol[:5]}")
# suffix-closure specifically (the non-trivial half)
suf = sum(1 for m in range(2, 11) for w in langs[m] if w[1:] not in langs[m - 1])
print(f"suffix-closure violations m<=10: {suf}")
forb = json.load(open(f"{P1}/uc/r1-hardcore/r_exact_language.json"))["forbidden"]
short = [f for f in forb if len(f) <= 13]
print(f"recorded minimal forbidden factors of length <= 13: {len(short)} {short}")
print("13 shortest:", sorted(forb, key=lambda f: (len(f), f))[:13])
dec.close()
