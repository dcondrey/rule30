"""A5: the realizable-sample language for an arbitrary periodic centre word.

`support_H` in `frontier.py` needs a necessary condition on the free bits `u`
(that is, `col_1` sampled at the centre-zero times).  For the alternating centre
that condition is `no 11` in consecutive samples, derived in
`p1-period2-invariant/RESULTS-BILATERAL.md` by a two-step identity.  It was
never generalised, so every period >= 3 ran under the strictly weaker one-step
model and the numbers were not comparable.

This module derives the condition for ANY periodic word, mechanically.

The whole content is the column-1 update with `col_2` existentially free:

    s(t+1, 1) = c_t XOR (s(t, 1) OR s(t, 2))

    s(t,1) = 1  =>  s(t+1,1) = 1 XOR c_t     deterministic, the OR saturates
    s(t,1) = 0  =>  s(t+1,1) free            since s(t,2) is unconstrained

So a one in `col_1` propagates deterministically, surviving each centre-zero
time and dying at the step after the first centre-one time; after that the
column is free again.  Quantifying `col_2` away is a relaxation, so the language
computed here is a SUPERSET of the realizable samples and a terminating
`support_H` under it remains a sound exclusion.

For the alternating word this reproduces `no 11` exactly (see the tests).
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product


def zero_positions(word: str) -> list[int]:
    """Residues t mod p at which the centre is zero, i.e. where u is sampled."""
    return [t for t, ch in enumerate(word) if ch == "0"]


def _advance(c: list[int], t: int, x: int) -> set[tuple[int, int]]:
    """From time t with s(t,1) = x, the achievable (t+1, s(t+1,1))."""
    p = len(c)
    if x == 1:
        return {((t + 1) % p, 1 ^ c[t % p])}
    return {((t + 1) % p, 0), ((t + 1) % p, 1)}


@lru_cache(maxsize=None)
def sample_nfa(word: str):
    """NFA over the sample alphabet {0,1}, indexed by successive centre-zero
    times.  States are (residue, col_1 value) at a centre-zero time; the state's
    value IS the symbol just emitted.

    Returns (states, delta, starts) with delta[(state, symbol)] = set(states).
    """
    c = [int(ch) for ch in word]
    p = len(c)
    zs = zero_positions(word)
    if not zs:
        raise ValueError("constant-one word has no free samples")

    states = [(t, x) for t in zs for x in (0, 1)]
    delta: dict[tuple[tuple[int, int], int], set] = {}
    for st in states:
        t, x = st
        # walk from this centre-zero time to the next one
        reach = {(t, x)}
        while True:
            nxt: set[tuple[int, int]] = set()
            for (tt, xx) in reach:
                nxt |= _advance(c, tt, xx)
            reach = nxt
            if all(tt in zs for tt, _ in reach) and reach:
                break
            if not reach:
                break
        for sym in (0, 1):
            delta[(st, sym)] = {(tt, xx) for tt, xx in reach if xx == sym}
    starts = set(states)
    return states, delta, starts


def accepts(word: str, samples) -> bool:
    """Is `samples` a realizable sample word under the relaxation?"""
    states, delta, starts = sample_nfa(word)
    if not samples:
        return True
    cur = {st for st in starts if st[1] == samples[0]}
    for sym in samples[1:]:
        nxt: set = set()
        for st in cur:
            nxt |= delta.get((st, sym), set())
        cur = nxt
        if not cur:
            return False
    return bool(cur)


def anchored_acceptor(word: str):
    """Acceptor for `support_H`, phase-anchored at the FIRST centre-zero time.

    `accepts` allows any starting residue, which is right for forbidden factors
    but wrong for a search whose sample 0 sits at a definite time.
    """
    _, delta, starts = sample_nfa(word)
    z0 = zero_positions(word)[0]

    def ok(samples) -> bool:
        if not samples:
            return True
        cur = {st for st in starts if st == (z0, samples[0])}
        for sym in samples[1:]:
            nxt: set = set()
            for st in cur:
                nxt |= delta.get((st, sym), set())
            cur = nxt
            if not cur:
                return False
        return bool(cur)

    return ok


def minimal_forbidden(word: str, maxlen: int = 8) -> list[tuple[int, ...]]:
    """Minimal sample words that are NOT realizable, i.e. the generalisation of
    `no 11`.  A word is minimal-forbidden if it is rejected and every proper
    factor is accepted."""
    out: list[tuple[int, ...]] = []
    for n in range(1, maxlen + 1):
        for w in product((0, 1), repeat=n):
            if accepts(word, w):
                continue
            if all(accepts(word, w[i:j])
                   for i in range(len(w) + 1)
                   for j in range(i, len(w) + 1)
                   if (j - i) < len(w)):
                out.append(w)
    return out


def report(words):
    print(f"{'word':>10} {'samples/period':>15} {'minimal forbidden':>30}")
    for w in words:
        try:
            mf = minimal_forbidden(w)
        except ValueError as exc:
            print(f"{w:>10} {'-':>15} {str(exc):>30}")
            continue
        z = len(zero_positions(w))
        pretty = ", ".join("".join(map(str, m)) for m in mf) or "(none)"
        print(f"{w:>10} {z:>15} {pretty:>30}", flush=True)


if __name__ == "__main__":
    print("period 2:")
    report(["01", "10"])
    print("\nperiod 3:")
    report(["001", "010", "011", "100", "101", "110"])
    print("\nperiod 4 and 5, a sample:")
    report(["0011", "0101", "0111", "00011", "01011", "01101"])
