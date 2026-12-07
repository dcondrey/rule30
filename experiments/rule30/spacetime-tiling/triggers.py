"""Every plausible reading of "rotate the 4-cell block each time we hit a <?> 4".

The symbol did not survive the paste. Candidates, and how each is implemented:

  0  empty set / slashed zero  -> trigger when the centre cell is 0
  1  ...                       -> trigger when the centre cell is 1
  2  "an empty 4-block"        -> trigger when the 4-cell unit at the centre is
                                  the quiescent tile 000 -> 0
  3  "a run of four"           -> trigger on four consecutive 0s in the centre
  4  Theta / mod               -> trigger every 4th step
  5  phi, the archive's        -> trigger on a chosen state of the four-state
     four-state local kernel      kernel read at the centre
  6  "rotate through 4"        -> cycle the whole Klein four-group orbit
                                  {30, 86, 135, 149} rather than just {30, 86}

Reading 6 is the most natural sense of "rotate": <mirror, complement> is a
Klein four-group and the orbit of rule 30 under it has exactly four members, so
"rotating the block" is cycling that group.

Every system here is a DIFFERENT automaton from rule 30 (no rotation fixes 30),
so none of this bears on P1. A periodic centre would be a curiosity about the
switched system, not progress. The point of running it is that it is cheap and
a surprise would be worth knowing about.
"""

import sys

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rotations import (centre_trace, complement, eventual_period,  # noqa: E402
                       mirror)

T = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
QMAX = max(8, T // 8)          # scaled so the period test can certify

ORBIT = [30, mirror(30), complement(30), complement(mirror(30))]
print(f"Klein four-group orbit of 30: {ORBIT}")
print(f"orbit of 90:                  "
      f"{sorted({90, mirror(90), complement(90), complement(mirror(90))})}\n")


def cycler(rules):
    """Stateful rotation through `rules`, advanced only when fire(t, c) is true."""
    def make(fire):
        state = {"i": 0, "hist": 0}

        def sched(t, c):
            state["hist"] = ((state["hist"] << 1) | c) & 0xF
            r = rules[state["i"] % len(rules)]
            if fire(t, c, state["hist"]):
                state["i"] += 1
            return r
        return sched
    return make


def report(title, rules, fires):
    make = cycler(rules)
    print(f"{title}  (cycling {rules}, T={T}, cap={QMAX})")
    for name, fire in fires.items():
        v = centre_trace(make(fire), T)
        q = eventual_period(v, T, qmax=QMAX)
        print(f"    {name:34s} period {str(q):>6s}   "
              f"density {bin(v).count('1') / T:.4f}")
    print()


FIRES = {
    "0: centre cell is 0":              lambda t, c, h: c == 0,
    "1: centre cell is 1":              lambda t, c, h: c == 1,
    "2: quiescent unit (last two 0)":   lambda t, c, h: (h & 0b11) == 0,
    "3: four consecutive 0s":           lambda t, c, h: (h & 0xF) == 0,
    "4: every 4th step":                lambda t, c, h: t % 4 == 0,
    "5: kernel state (h mod 4) == 3":   lambda t, c, h: (h & 0b11) == 3,
    "never (control)":                  lambda t, c, h: False,
    "always (control)":                 lambda t, c, h: True,
}

report("[A] rotate through the full 4-rule orbit", ORBIT, FIRES)
report("[B] rotate through the mirror pair only", [30, mirror(30)], FIRES)
report("[C] rule 90 orbit, same triggers (control)",
       [90, complement(90)], FIRES)
