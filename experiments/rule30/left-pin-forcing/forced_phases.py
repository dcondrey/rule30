"""Which cells of the left half-plane does the pin force, independently of the free bits?

Drive c periodic (one rotation of a word), column 0 = c. The pin, c_t = 1 => l_t = 1 XOR
c_{t+1}, fixes column -1 at every one-time; at every zero-time column -1 is a free bit u_n.
By left permutivity (I1: s(t,x-1) = s(t+1,x) XOR (s(t,x) OR s(t,x+1))) every cell s(t,-k)
is a Boolean function of the u's. Each u_j is a bitmask over all 2^M assignments, so a cell
is constant exactly when its mask is all-zeros or all-ones.

Prints, per column k and drive phase, the value 0/1 when forced and '.' when it depends on u.
"""
import sys

def run(word, K):
    p = len(word)
    c = [int(ch) for ch in word]
    zeros = [i for i in range(p) if c[i] == 0]
    T = K + 2 * p + 2
    nfree = sum(1 for t in range(T) if c[t % p] == 0)
    M = nfree
    FULL = (1 << (1 << M)) - 1
    # variable masks over 2^M assignments
    var = []
    for j in range(M):
        m = 0
        block = 1 << j
        for start in range(0, 1 << M, 2 * block):
            m |= ((1 << block) - 1) << (start + block)
        var.append(m)
    col0 = [FULL if c[t % p] else 0 for t in range(T)]
    col1, j = [], 0
    for t in range(T):
        if c[t % p] == 0:
            col1.append(var[j]); j += 1
        else:
            col1.append(FULL if (1 ^ c[(t + 1) % p]) else 0)
    cols = {0: col0, 1: col1}
    for k in range(2, K + 1):
        a, b = cols[k - 1], cols[k - 2]
        cols[k] = [a[t + 1] ^ (a[t] | b[t]) for t in range(len(a) - 1)]
    return cols, FULL, p

if __name__ == "__main__":
    word, K = sys.argv[1], int(sys.argv[2])
    cols, FULL, p = run(word, K)
    for k in range(1, K + 1):
        row = []
        for ph in range(p):
            v = cols[k][ph]
            row.append("1" if v == FULL else "0" if v == 0 else ".")
        print(f"col -{k:3d}: " + "".join(row))
