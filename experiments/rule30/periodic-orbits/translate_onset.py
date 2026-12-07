"""Last zero-time disagreement with the empty seed for a seed s moved d cells from the wall.

RHP(R, c) for R = 0^d s against RHP(0, c), drive c = word at phase 0, horizon T. Records the
last zero time with x_1 different. Exact simulation on Python integers (bit i = cell i+1).
"""
import json, sys

def x1_trace(word, R, T):
    p = len(word); row = R; out = []
    for t in range(T):
        out.append(row & 1)
        c = int(word[t % p])
        row = ((row << 1) | c) ^ (row | (row >> 1))
        row &= (1 << (R.bit_length() + t + 2)) - 1
    return out

if __name__ == "__main__":
    word, seeds, dmax, T = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), int(sys.argv[4])
    p = len(word)
    empty = x1_trace(word, 0, T)
    res = {}
    for s in seeds:
        sv = int(s[::-1], 2)                      # s[0] is the cell nearest the wall
        row = []
        for d in range(0, dmax + 1):
            tr = x1_trace(word, sv << d, T)
            dis = [t for t in range(T) if word[t % p] == "0" and tr[t] != empty[t]]
            row.append(dis[-1] if dis else None)
        res[s] = row
        print(s, " ".join(f"{d}:{row[d]}" for d in range(0, dmax + 1, max(1, dmax // 30))), flush=True)
    json.dump(dict(word=word, T=T, last_disagreement=res), open(f"translate_{word}.json", "w"))
