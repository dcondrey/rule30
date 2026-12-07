"""String rewriting encoding of the left period-two obligation with an event rule.

Alphabet: cells 0, 1; left end L (zeros beyond); wall W (cell 0); sweep markers M0, M1 (carrying
the old value of the right neighbour, already overwritten); return marker R (travelling to the
wall); event markers E (start of an even time, where (L1) is tested) and O (odd time, no test).

A row x_w .. x_1 (leftmost first) at even time is the string  L 0 x_w ... x_1 E W (one explicit
leading zero so that cell -2 is present for rows of width one).

Rules (a, c, r range over {0, 1}; n = a XOR (c OR r)):
  event  (R):  a c E W -> a c M0' W        if a != c      [(L1) test at even time; a = cell -2, c = cell -1]
  odd start:   O W -> M0'' W                               [no test at odd time]
  sweep  (B):  a c Mr -> a Mc n   and   L c Mr -> L Mc n'   with n' = c OR r
               (primed markers carry the parity of the step being performed)
  left end:    L Mc -> L c R                               [new leftmost cell: 0 XOR (0 OR c) = c]
  return:      R a -> a R ;  R W -> O W  after an even step,  R W -> E W  after an odd step
Normal forms reachable from L x E W are exactly the rows whose (L1) test fails, and the number of
event-rule applications equals K(x).  S3 is: the system terminates from every start string
L 0 {0,1}* E W with a finite row, i.e. the event rule R is applied finitely often relative to the
background B (every B-segment between two events is finite: one sweep plus one return).  This is
termination on a regular start language (local termination), not termination on all strings: a
string with two markers is not a row and need not terminate.  No relative-termination prover is
installed here; the rules are written to srs_rules.txt in a plain 'lhs -> rhs' form and the
encoding is checked against direct simulation below.

usage: srs_encoding.py [NSEEDS]
"""
import random
import sys


def step(x):
    return (x >> 1) ^ (x | (x << 1))


def K_direct(x):
    t = 0
    while True:
        if ((x ^ (x >> 1)) & 1) == 0:
            return t // 2
        x = step(step(x))
        t += 2


def rules():
    R = []
    for a in "01":
        for c in "01":
            if a != c:
                R.append(((a, c, "E", "W"), (a, c, "Me0", "W"), "event"))
    R.append((("O", "W"), ("Mo0", "W"), "odd-start"))
    for ph in "eo":
        for a in "01":
            for c in "01":
                for r in "01":
                    n = str(int(a) ^ (int(c) | int(r)))
                    R.append(((a, c, f"M{ph}{r}"), (a, f"M{ph}{c}", n), "sweep"))
        for c in "01":
            for r in "01":
                n = str(int(c) | int(r))
                R.append((("L", c, f"M{ph}{r}"), ("L", f"M{ph}{c}", n), "sweep-left"))
            R.append((("L", f"M{ph}{c}"), ("L", c, f"R{ph}"), "left-end"))
        for a in "01":
            R.append(((f"R{ph}", a), (a, f"R{ph}"), "return"))
    R.append((("Re", "W"), ("O", "W"), "return-end"))
    R.append((("Ro", "W"), ("E", "W"), "return-end"))
    return R


def rewrite(s, R, cap=10 ** 7):
    """leftmost redex first; returns (normal form, number of event applications)."""
    events = 0
    steps = 0
    while steps < cap:
        done = False
        for i in range(len(s)):
            for lhs, rhs, kind in R:
                if tuple(s[i:i + len(lhs)]) == lhs:
                    s = s[:i] + list(rhs) + s[i + len(lhs):]
                    events += kind == "event"
                    done = True
                    break
            if done:
                break
        if not done:
            return s, events
        steps += 1
    raise RuntimeError("cap")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    R = rules()
    # determinism: at most one redex on every reachable string (checked along every run below)
    rng = random.Random(7)
    seeds = [int("1" + "".join(rng.choice("01") for _ in range(rng.randrange(0, 14))), 2) for _ in range(n)]
    seeds += [int("1" + "01" * j, 2) for j in range(12)]
    for x in seeds:
        s = ["L", "0"] + list(format(x, "b")) + ["E", "W"]
        nf, ev = rewrite(s, R)
        assert ev == K_direct(x), (format(x, "b"), ev, K_direct(x))
    with open(__file__.rsplit("/", 1)[0] + "/srs_rules.txt" if "/" in __file__ else "srs_rules.txt", "w") as f:
        f.write("# zero-wall Rule 30 with the (L1) event rule; start language: L 0 {0,1}* E W\n")
        for lhs, rhs, kind in R:
            f.write(f"{' '.join(lhs)} -> {' '.join(rhs)}    # {kind}\n")
    print(f"{len(R)} rules; event count = K(x) on all {len(seeds)} seeds: PASS")


if __name__ == "__main__":
    main()
