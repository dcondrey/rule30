"""Exhaustive finite checks for the written lemmas of the excluded-periods paper.

Imports only the bundled census helper. Rule 30 is transcribed once, as
x_i' = x_{i-1} XOR (x_i OR x_{i+1}), and every claim below is checked over
every initial right row that can influence the cells and times in question
(a prefix of width W determines cells 1..W-t at time t).  Rows are handled
bit-sliced: cell i is an integer whose bit r is the value of cell i under
the r-th of the 2^W prefixes, so one update treats every prefix at once and
"holds for every row" is a comparison with the all-ones or all-zeros mask.
The script exits nonzero on any mismatch.  It also prints the residual
single-run words 1^a 0^b (a <= 8, b <= 20) that the paper's theorems and
closures leave open.

Run:  uv run --no-project python validate_excluded_periods.py
"""
import itertools
import sys

from exclusion_census import THRESHOLDS, load_snapshot, single_run


class Cone:
    """All 2^W right prefixes of width W, with the first `fixed` cells prescribed."""

    def __init__(self, width, prefix=()):
        free = width - len(prefix)
        self.n = 1 << free
        self.full = (1 << self.n) - 1
        cells = []
        for bit in prefix:
            cells.append(self.full if bit else 0)
        for i in range(free):
            block = ((1 << (1 << i)) - 1) << (1 << i)   # 2^i zeros then 2^i ones
            m, size = block, 1 << (i + 1)
            while size < self.n:
                m |= m << size
                size <<= 1
            cells.append(m)
        self.cells = cells

    def step(self, boundary):
        b = self.full if boundary else 0
        c = self.cells
        self.cells = [(b if i == 0 else c[i - 1]) ^ (c[i] | c[i + 1]) for i in range(len(c) - 1)]

    def run(self, drive):
        for bit in drive:
            self.step(bit)

    def forced(self, i):
        """1 or 0 if cell i+1 has that value under every prefix, else None."""
        m = self.cells[i]
        return 1 if m == self.full else 0 if m == 0 else None

    def prefix_is(self, word):
        return all(self.forced(i) == bit for i, bit in enumerate(word))


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name, flush=True)
    if not ok:
        sys.exit(1)


def capture():
    """All-ones drive: (x_1, x_2) = 01 by time 9 for every row (cells 1..11 matter)."""
    k = Cone(11)
    k.run([1] * 9)
    return k.prefix_is((0, 1))


def capture_absorbing():
    """01 is absorbing under the all-ones drive, whatever the exterior."""
    k = Cone(4, prefix=(0, 1))
    k.step(1)
    return k.prefix_is((0, 1))


def capture_sharp():
    k = Cone(10)
    k.run([1] * 8)
    return not k.prefix_is((0, 1))


def five_cell_return():
    """From 10101, five one-updates give the displayed prefixes; x_1 = 1,0,1,0,1,0,0,0."""
    want = [(1, 0, 1, 0, 1), (0, 0, 1, 0, 1), (1, 1, 1, 0, 1), (0, 0, 0, 0, 1), (1, 0, 0, 1, 1), (0, 1, 1, 1, 0)]
    k = Cone(14, prefix=(1, 0, 1, 0, 1))
    trace = []
    for t in range(8):
        if t < 6 and not k.prefix_is(want[t]):
            return False
        trace.append(k.forced(0))
        k.step(1)
    return trace == [1, 0, 1, 0, 1, 0, 0, 0]


def fixed_prefix():
    k = Cone(6, prefix=(1, 0, 1, 0, 1))
    k.step(0)
    return k.prefix_is((1, 0, 1, 0, 1))


def reset_mask():
    """After nine ones, the following zero run has x_1 = 0 at its first time and 1 afterwards."""
    k = Cone(17)
    k.run([1] * 9)
    if k.forced(0) != 0:
        return False
    for _ in range(6):
        k.step(0)
        if k.forced(0) != 1:
            return False
    return True


def delays():
    """From 10101, L ones then zeros: x_1 = 0 at exactly d(L) zero times, d = 2,0,4,0,1,1,1."""
    d = {1: 2, 2: 0, 3: 4, 4: 0, 5: 1, 6: 1, 7: 1}
    for L, dL in d.items():
        k = Cone(5 + L + dL + 2, prefix=(1, 0, 1, 0, 1))
        k.run([1] * L)
        for j in range(dL + 1):
            if k.forced(0) != (0 if j < dL else 1):
                return False
            k.step(0)
    return True


def latch_and_refill():
    """With x_1 = 1 and the drive 0, x_1 stays 1 and 18 zero updates make the prefix 10101."""
    k = Cone(24, prefix=(1,))
    for _ in range(18):
        k.step(0)
        if k.forced(0) != 1:
            return False
    return k.prefix_is((1, 0, 1, 0, 1))


def long_run_entry():
    """Nine ones then nineteen zeros give 10101 from every row (via the captured pair 01)."""
    k = Cone(25, prefix=(0, 1))
    k.run([0] * 19)
    return k.prefix_is((1, 0, 1, 0, 1))


def expanding_region():
    """After L ones the first 2 floor(L/9) cells are (01)^k (checked for L = 9, 18)."""
    for L in (9, 18):
        k = Cone(L + 2 * (L // 9) + 1)
        k.run([1] * L)
        if not k.prefix_is((0, 1) * (L // 9)):
            return False
    return True


def moving_edge():
    """Driven left half-plane: the leftmost one moves left one cell per step."""
    for drive in ([0] * 6, [1] * 6, [0, 1] * 3, [1, 1, 0, 1, 0, 0], [0, 0, 1, 0, 0, 1]):
        for y in itertools.product((0, 1), repeat=8):
            if not any(y):
                continue
            cells = {-(8 - i): y[i] for i in range(8)}   # cells -8..-1; cell 0 is the drive
            edge = min(x for x, v in cells.items() if v)
            for t in range(6):
                cells[0] = drive[t]
                lo = min(cells) - 1
                cells = {x: cells.get(x - 1, 0) ^ (cells.get(x, 0) | cells.get(x + 1, 0)) for x in range(lo, 0)}
                edge -= 1
                if cells.get(edge, 0) != 1 or any(cells.get(x, 0) for x in range(lo - 1, edge)):
                    return False
    return True


def residual_single_run_words():
    data = load_snapshot()
    exact = set(data["groups"]["exact_one_zero"]) | set(data["groups"]["exact_single_run"])
    open_pc = [(a, b) for a in range(1, 9) for b in range(1, 21)
               if b < THRESHOLDS[a] and single_run(a, b) not in exact]
    return open_pc, [tuple(pair) for pair in data["summary"]["single_run_open_pairs"]]


def response_detector():
    cone = Cone(3)
    empty = cone.full ^ (cone.cells[0] | cone.cells[1] | cone.cells[2])
    cone.run((0, 1))
    return cone.cells[0] == empty


def trace_language_count(n):
    cone = Cone(2 * n - 1)
    classes = [cone.full]
    for time in range(2 * n - 1):
        if time % 2 == 0:
            bit = cone.cells[0]
            classes = [part for group in classes for mask in (bit, cone.full ^ bit)
                       if (part := group & mask)]
        if time < 2 * n - 2:
            cone.step(time % 2)
    return len(classes)


def prefix_compatibility():
    for horizon in range(1, 5):
        for right in range(1 << horizon):
            row = {i + 1: (right >> i) & 1 for i in range(horizon)}
            response = []
            for time in range(horizon):
                response.append(row.get(1, 0))
                row[0] = time % 2
                row = {i: row.get(i - 1, 0) ^ (row.get(i, 0) | row.get(i + 1, 0))
                       for i in range(1, horizon + time + 2)}
            previous = [time % 2 for time in range(horizon + 1)]
            current = [1 ^ response[time] if time % 2 == 0 else 1
                       for time in range(horizon)]
            reconstructed = []
            while current:
                reconstructed.append(current[0])
                previous, current = current, [current[time + 1] ^ (current[time] | previous[time])
                                              for time in range(len(current) - 1)]
            for left in range(1 << horizon):
                row = {-(i + 1): (left >> i) & 1 for i in range(horizon)}
                row.update({i + 1: (right >> i) & 1 for i in range(horizon)})
                row[0] = 0
                pinned = True
                for time in range(1, horizon + 1):
                    row = {i: row.get(i - 1, 0) ^ (row.get(i, 0) | row.get(i + 1, 0))
                           for i in range(-horizon - time, horizon + time + 1)}
                    pinned = pinned and row[0] == time % 2
                    agrees = all((left >> j) & 1 == reconstructed[j] for j in range(time))
                    if pinned != agrees:
                        return False
    return True


if __name__ == "__main__":
    check("capture: (x_1,x_2) = 01 by time 9 under the all-ones drive", capture())
    check("01 is absorbing under the all-ones drive", capture_absorbing())
    check("capture constant nine is sharp", capture_sharp())
    check("five-cell return 10101 -> 00101 -> 11101 -> 00001 -> 10011 -> 01110, x_1 = 1,0,1,0,1,0,0,0", five_cell_return())
    check("10101 is fixed by a zero update", fixed_prefix())
    check("reset mask: after nine ones the zero run has x_1 = 0 then 1", reset_mask())
    check("delays d(L) = 2,0,4,0,1,1,1 for L = 1..7", delays())
    check("latch: x_1 = 1 persists under zeros and 18 zero updates refill 10101", latch_and_refill())
    check("captured 01 then nineteen zeros give 10101", long_run_entry())
    check("after L ones the first 2 floor(L/9) cells are (01)^k", expanding_region())
    check("driven left half-plane: the leftmost one moves left one cell per step", moving_edge())
    check("period-two response is a 000 detector", response_detector())
    check("finite-prefix compatibility through four steps, every four-cell half-row", prefix_compatibility())
    check("first eight trace-language counts", [trace_language_count(n) for n in range(1, 9)] == [2, 3, 5, 8, 12, 17, 25, 36])
    pc, al = residual_single_run_words()
    print(f"residual 1^a 0^b (a<=8, b<=20) after thresholds and exact cones: {len(pc)}")
    print("  " + " ".join(f"({a},{b})" for a, b in pc))
    print(f"residual after replayed refutations as well: {len(al)}")
    print("  " + " ".join(f"({a},{b})" for a, b in al))
