"""Which periodic one-time targets are realizable by finite left rows? For drive w (phase 0) and each
assignment of a constant value to each one-time phase, count rows of width <= W whose column -1 matches
the target at the first n one-times, for n = W, 2W, 4W, 6W. The pin target is marked. Rule 30 and 210.
Writes target_survey.json."""
import json, sys
from itertools import product
import numpy as np

def survey(rule, word, W, nmax):
    p = len(word); c = [int(word[t % p]) for t in range(nmax * p + 8 * W + 8)]; T = len(c)
    one_phases = [i for i in range(p) if word[i] == "1"]
    pin = {i: 1 ^ int(word[(i + 1) % p]) for i in one_phases}
    rows = np.arange(1 << W, dtype=np.int64); width = W + T + 4
    x = np.zeros((1 << W, width), dtype=np.uint8)
    for i in range(W): x[:, width - 1 - W + i] = (rows >> i) & 1
    targets = list(product((0, 1), repeat=len(one_phases)))
    alive = {tg: np.ones(1 << W, dtype=bool) for tg in targets}
    n = 0; res = {tg: {} for tg in targets}; marks = (W, 2 * W, 4 * W, 6 * W)
    for t in range(T):
        x[:, width - 1] = c[t]
        if c[t] == 1:
            ph = one_phases.index(t % p); bit = x[:, width - 2]; n += 1
            for tg in targets: alive[tg] &= (bit == tg[ph])
            if n in marks:
                for tg in targets: res[tg][n] = int(alive[tg].sum())
            if n >= nmax: break
        a = np.zeros_like(x); a[:, 1:] = x[:, :-1]; b = np.zeros_like(x); b[:, :-1] = x[:, 1:]
        x = a ^ (x | b) if rule == 30 else a ^ ((1 - x) & b)
        x[:, width - 1] = 0
    pin_tg = tuple(pin[i] for i in one_phases)
    return one_phases, pin_tg, res

out = {}
for rule in (30, 210):
    for word in ("01", "10", "011", "0111", "0011", "0001", "01011", "00111"):
        W = 14
        ph, pin_tg, res = survey(rule, word, W, 6 * W)
        out[f"{rule}:{word}"] = {"".join(map(str, tg)): v for tg, v in res.items()}
        line = []
        for tg, v in res.items():
            tag = "PIN" if tg == pin_tg else "   "
            line.append(f"{''.join(map(str, tg))}{tag}:{v[W]}/{v[2*W]}/{v[4*W]}/{v[6*W]}")
        print(f"rule {rule} w={word} one-phases {ph}  target:fibre at n=W/2W/4W/6W ->", "  ".join(line), flush=True)
json.dump(out, open("target_survey.json", "w"))
