"""Section 4 part 2: membership m -> [u_m in L_1(c)] along one-parameter families, fresh run at scale |u_m|."""
from __future__ import annotations

import sys
import time

sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import Endpoint  # noqa: E402

MMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
WHICH = sys.argv[2] if len(sys.argv) > 2 else "all"
t0 = time.time()


def first_step(e: Endpoint, word_last: int):
    """Return (cell, blocked) of the unique high-bit forcing symbol at cut depth |u| for endpoint e of u."""
    n = e.length
    chosen = None
    for s in (1, 2):
        _, nd = e.peek(s)
        if nd[n] >> 1 == 1:
            assert chosen is None
            chosen = (s, nd[n])
    assert chosen is not None
    s, cell = chosen
    return cell, (s == 1 and word_last == 1)


def member_bits(cell, blocked):
    return (0 if blocked else int(cell == 2)), (0 if blocked else int(cell == 3))


def period_of(bits, min_confirm=None):
    """Minimal T with b[m+T]=b[m] for all m >= rho(T); returns (T, rho) for the smallest T whose
    periodicity is confirmed over at least min_confirm terms."""
    M = len(bits)
    if min_confirm is None:
        min_confirm = M // 2
    best = None
    for T in range(1, M // 2 + 1):
        rho = 0
        for m in range(M - T - 1, -1, -1):
            if bits[m] != bits[m + T]:
                rho = m + 1
                break
        if M - T - rho >= min_confirm:
            best = (T, rho)
            break
    return best


def report(name, bits2, bits3):
    for c, bits in ((2, bits2), (3, bits3)):
        pr = period_of(bits)
        head = "".join(map(str, bits[:40]))
        print(f"{name:12s} c={c}: (T, preperiod)={pr}  head={head}", flush=True)


if WHICH in ("all", "drives"):
    for drive in ("12", "21", "2", "1", "122", "1222", "112", "12222"):
        d = list(map(int, drive))
        e = Endpoint()
        bits2, bits3 = [], []
        for m in range(1, MMAX + 1):
            s = d[(m - 1) % len(d)]
            e.append(s)
            cell, blocked = first_step(e, s)
            b2, b3 = member_bits(cell, blocked)
            bits2.append(b2)
            bits3.append(b3)
        report(f"({drive})^inf|m", bits2, bits3)
        # interpretation B: u_m = drive^m (subsequence m*|drive|), m*|drive| <= MMAX
        L = len(d)
        sub2 = [bits2[k * L - 1] for k in range(1, MMAX // L + 1)]
        sub3 = [bits3[k * L - 1] for k in range(1, MMAX // L + 1)]
        report(f"({drive})^m", sub2, sub3)
    print(f"drives done {time.time() - t0:.1f}s", flush=True)

if WHICH in ("all", "tails"):
    tails = ["1", "12", "112", "121", "1121", "12212"]
    e = Endpoint()
    bits = {v: ([], []) for v in tails}
    for m in range(1, MMAX + 1):
        e.append(2)
        for v in tails:
            f = e.clone()
            for s in map(int, v):
                f.append(s)
            cell, blocked = first_step(f, int(v[-1]))
            b2, b3 = member_bits(cell, blocked)
            bits[v][0].append(b2)
            bits[v][1].append(b3)
    for v in tails:
        report(f"2^m {v}", bits[v][0], bits[v][1])
    # m = 0 values for the record
    print(f"tails done {time.time() - t0:.1f}s", flush=True)
