"""Time zero prefixes along the left completion of a finite right row under an alternating centre (2026-12-05).

The right half-line i >= 1 evolves with drive x^t(0) = (t + phase) mod 2. The left half is the unique sideways
completion x^t(i-1) = x^{t+1}(i) XOR (x^t(i) OR x^t(i+1)). Columns are ints with bit t = x^t(i). At depth m the
pair zero prefix is the largest l with x^t(-m+1) = x^t(-m) = 0 for every t < l; the census reports its running
maximum over depths m' <= m.

Usage: uv run python -I zero_prefix.py > zero_prefix.out
"""
import random


def completion(right_row, phase, T):
    """Columns -1, -2, ... of the completion as (bits, valid length), from columns 0 and 1 over t <= T."""
    w = len(right_row)
    row = sum(b << i for i, b in enumerate(right_row))   # bit i-1 holds cell i
    c0 = sum(((t + phase) & 1) << t for t in range(T + 1))
    c1 = 0
    for t in range(T + 1):
        c1 |= (row & 1) << t
        row = (((row << 1) | ((t + phase) & 1)) ^ (row | (row >> 1))) & ((1 << (w + t + 2)) - 1)
    right, cur, length, out = c1, c0, T + 1, []
    for _ in range(1, T):
        length -= 1
        nxt = ((cur >> 1) ^ (cur | right)) & ((1 << length) - 1)
        out.append((nxt, length))
        right, cur = cur, nxt
    return out


def zero_prefix(col, length):
    return length if col == 0 else (col & -col).bit_length() - 1


def running_max(right_row, phase, T):
    """Running maximum of the pair zero prefix at each power-of-two depth, stopping where the column runs out."""
    cols = completion(right_row, phase, T)
    best, rec = 0, {}
    for m in range(2, len(cols) + 1):
        (a, la), (b, lb) = cols[m - 2], cols[m - 1]
        p = min(zero_prefix(a, lb), zero_prefix(b, lb))
        if p >= lb:
            break
        best = max(best, p)
        if m & (m - 1) == 0:
            rec[m] = best
    return rec


def forward_check(trials, T, flip_depth=None):
    """Evolve the time-0 completion plus the right row forward; count trials whose centre stops alternating."""
    rng, failures = random.Random(7), 0
    for trial in range(trials):
        w = rng.choice([1, 7, 16, 40])
        r = [rng.randint(0, 1) for _ in range(w - 1)] + [1]
        phase = trial & 1
        left = [col & 1 for col, _ in completion(r, phase, T)]
        K = len(left)
        x = (phase & 1) << (2 * K)
        for m, b in enumerate(left, 1):
            x |= (b ^ (m == flip_depth)) << (2 * K - m)
        for i, b in enumerate(r, 1):
            x |= b << (2 * K + i)
        mask = (1 << (5 * K + w)) - 1
        for t in range(K - 1):
            if (x >> (2 * K)) & 1 != (t + phase) & 1:
                failures += 1
                break
            x = ((x << 1) ^ (x | (x >> 1))) & mask
    return failures


def fair_pair_null(sequences, depths, rng):
    """Running maximum for independent fair column pairs: P(pair zero prefix >= l) = 4^-l."""
    out = {d: [] for d in depths}
    for _ in range(sequences):
        best, m = 0, 0
        for d in depths:
            while m < d:
                m += 1
                l = 0
                while rng.random() < 0.25:
                    l += 1
                best = max(best, l)
            out[d].append(best)
    return out


def summary(values):
    v = sorted(values)
    return len(v), v[0], v[len(v) // 2], v[-1]


def main():
    print("forward check, 40 trials, T = 512: centre failures", forward_check(40, 512))
    print("negative control, completion cell at depth 5 flipped: centre failures", forward_check(40, 512, flip_depth=5))

    depths = [2 ** k for k in range(3, 12)]
    print("\nnamed rows, T = 4096: running maximum at depths", depths)
    for name, r in (("1", [1]), ("1001011", [1, 0, 0, 1, 0, 1, 1])):
        for phase in (0, 1):
            rec = running_max(r, phase, 4096)
            print(name, "phase", phase, [rec.get(d) for d in depths])

    rng = random.Random(20261205)
    agg = {d: [] for d in depths}
    for w in (8, 16, 32, 64):
        for _ in range(25):
            r = [rng.randint(0, 1) for _ in range(w - 1)] + [1]
            for phase in (0, 1):
                rec = running_max(r, phase, 4096)
                for d in depths:
                    if d in rec:
                        agg[d].append(rec[d])
    print("\n200 random rows (widths 8, 16, 32, 64; 25 each; both phases), T = 4096: depth, n, min, median, max")
    for d in depths:
        print(d, *summary(agg[d]))

    deep = [2 ** k for k in range(7, 14)]
    rng = random.Random(20261206)
    agg, grew = {d: [] for d in deep}, 0
    for i in range(24):
        r = [rng.randint(0, 1) for _ in range(31)] + [1]
        rec = running_max(r, i & 1, 16384)
        for d in deep:
            if d in rec:
                agg[d].append(rec[d])
        grew += rec[8192] > rec[512]
    null = fair_pair_null(400, deep, random.Random(20261207))
    print("\n24 random rows of width 32, alternating phases, T = 16384, against 400 fair column-pair sequences")
    print("depth | rows: n, min, median, max | null: n, min, median, max")
    for d in deep:
        print(d, *summary(agg[d]), "|", *summary(null[d]))
    print("rows whose running maximum at depth 8192 exceeds that at depth 512:", grew, "of 24")


if __name__ == "__main__":
    main()
