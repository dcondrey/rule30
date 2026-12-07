"""Drive 01 (w(0)=0, w(1)=1), Rule 30 left half-plane. Pin forever <=> x_-2(2k) XOR x_-1(2k) = 1 for all k
(target 'v': x_-2(2k) XOR x_-1(2k) = v). The condition at block m is permutive in cell -(2m+2) at time 0,
so the even cells e_i = x_-2i are forced by the odd cells o_i = x_-(2i-1). For odd sequences that are
eventually zero (all prefixes of length <= P, zero after), compute the forced even cells to depth D by
search, confirm the determination is unique, and report whether the forced even tail is ever eventually
zero (which would give a finite pinned row). Writes forced_even.json."""
import json, sys
from itertools import product

def lhp_cells(row, T):
    """row: dict pos->bit (pos<=-1). Simulate T steps with drive w(t)=t%2; return list of rows."""
    out = [dict(row)]
    cur = dict(row)
    for t in range(T):
        lo = min(cur) - 1 if cur else -1
        nxt = {}
        for j in range(lo, 0):
            a = cur.get(j - 1, 0); b = cur.get(j, 0); c = cur.get(j + 1, 0) if j + 1 <= -1 else (t % 2)
            v = a ^ (b | c)
            if v: nxt[j] = 1
        cur = nxt; out.append(dict(cur))
    return out

def forced(o_bits, D, v):
    """o_bits: odd cells o_1..(len) then zeros. Returns forced even cells e_1..e_D (or None if no/ambiguous)."""
    row = {}
    for i, b in enumerate(o_bits, 1):
        if b: row[-(2 * i - 1)] = 1
    e = []
    for m in range(D):
        # need block m (times 2m and condition x_-2(2m) xor x_-1(2m) = v): determines e_{m+1} = x_-(2m+2)
        ok = []
        for cand in (0, 1):
            r = dict(row)
            if cand: r[-(2 * m + 2)] = 1
            rows = lhp_cells(r, 2 * m + 1)
            cond = all((rows[2 * k].get(-2, 0) ^ rows[2 * k].get(-1, 0)) == v for k in range(m + 1))
            if cond: ok.append(cand)
        if len(ok) != 1: return e, ("ambiguous" if len(ok) == 2 else "none")
        e.append(ok[0]); 
        if ok[0]: row[-(2 * m + 2)] = 1
    return e, "unique"

def main():
    D = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    out = {}
    for v in (1, 0):
        tails = {}
        for P in range(0, 8):
            for o in product((0, 1), repeat=P):
                if P and o[-1] == 0: continue
                e, status = forced(o, D, v)
                key = "".join(map(str, o)) or "-"
                tail = "".join(map(str, e[max(P, 0):]))
                tails[key] = dict(status=status, e="".join(map(str, e)), e_tail_beyond_odd_support=tail,
                                  eventually_zero=e[-8:] == [0] * 8 if len(e) >= 8 else None)
        out[v] = tails
        ez = [k for k, r in tails.items() if r["eventually_zero"]]
        amb = [k for k, r in tails.items() if r["status"] != "unique"]
        print(f"target v={v}: {len(tails)} odd prefixes, determination non-unique for {len(amb)}, forced even tail eventually zero for {len(ez)}: {ez[:10]}")
        for k in ("-", "1", "01", "11", "001", "101", "0000001"):
            if k in tails: print(f"   o={k:9s} e={tails[k]['e']}")
    json.dump(out, open("forced_even.json", "w"))

if __name__ == "__main__":
    main()
