"""Combined certificate per drive: S_v^24 union small forward closures of the S_v^24 misses.

From closure_<word>_W<W>.json: every miss gets its smallest 'pure' certifying window; T_(L,v) is
the pure forward closure (all 16 exteriors) of the union of the late states of the misses grouped
at (L, v). Also built: one closure per v of all misses' late states at window 36. Every T set is
checked closed with plain-list updates (pattern v at the zero phases and successor in T). A seed is
certified at the first block time its 24-prefix is in S_v^24 or its L-prefix is in some T_(L,v);
the certificate (a union of closed pattern-v sets) proves x_1|Z periodic from that time on. All
seeds R < 2^W_test are rerun exactly to T = 4000. argv: word W_build [W_test] [min|w36]; mode w36
uses only the one window-36 closure per v. Writes combined_<word>_W<W>[_test<Wt>_<mode>].json.
"""
import sys, json, time
import numpy as np
from multiprocessing import get_context
from common import WORDS, ZERO, step, block, pattern_of
from check_safe_sets import plain_block
import cycle_closure as cc

word, W = sys.argv[1], int(sys.argv[2])
WTEST = int(sys.argv[3]) if len(sys.argv) > 3 else W
MODE = sys.argv[4] if len(sys.argv) > 4 else "min"
drive, zero = WORDS[word], ZERO[word]
LAB24 = np.load(f"labels_{word}_L24.npy")
TT = 4000

def late(R, L):
    return {r & ((1 << L) - 1) for r in cc.late_rows(R)}

def plain_closed(Tset, L, v):
    bad = 0
    for u in Tset:
        for z in range(16):
            w, x1 = plain_block(u, z, L, drive)
            if pattern_of(x1, zero) != v or w not in Tset: bad += 1
    return bad

groups = {}
for s in json.load(open(f"closure_{word}_W{W}.json"))["seeds"]:
    L = next(r["L"] for r in s["pure"] if r["status"] == "SAFE")
    groups.setdefault((L, s["v"]), []).append(s["R"])
CERT = {}; report = []
for (L, v), Rs in sorted(groups.items()):
    st = set().union(*(late(R, L) for R in Rs))
    status, n, seen = cc.closure(st, L, v, False)
    assert status == "SAFE"
    if MODE == "min": CERT[(L, v)] = seen
    report.append(dict(L=L, v=v, seeds=len(Rs), start_states=len(st), size=n, plain_failures=plain_closed(seen, L, v)))
    print(report[-1], flush=True)
one36 = []
for v in sorted({v for _, v in groups}):
    Rs = [R for (L, vv), rs in groups.items() if vv == v for R in rs]
    st = set().union(*(late(R, 36) for R in Rs))
    status, n, seen = cc.closure(st, 36, v, False)
    one36.append(dict(v=v, seeds=len(Rs), start_states=len(st), status=status, size=n,
                      plain_failures=plain_closed(seen, 36, v) if status == "SAFE" else None))
    print("window36", one36[-1], flush=True)
    if MODE == "w36":
        assert status == "SAFE"
        CERT[(36, v)] = seen

def first_cert(R):
    row = R; x1 = []; hit = None
    for t in range(TT):
        if t % 4 == 0 and hit is None:
            v = int(LAB24[row & 0xFFFFFF])
            if v >= 0: hit = (t, v, "S24")
            else:
                for (L, vv), S in CERT.items():
                    if row & ((1 << L) - 1) in S: hit = (t, vv, f"T{L}"); break
        x1.append(row & 1)
        row = step(row, drive[t % 4], R.bit_length() + t + 3)
    if hit is not None:
        for t in range(hit[0], TT):
            if t % 4 in zero and x1[t] != (hit[1] >> zero.index(t % 4)) & 1: return R, hit, False
    return R, hit, True

if __name__ == "__main__":
    t0 = time.time()
    with get_context("fork").Pool(4) as p: res = p.map(first_cert, range(1 << WTEST), chunksize=256)
    unc = [R for R, h, _ in res if h is None]
    out = dict(word=word, W_build=W, W_test=WTEST, mode=MODE, T=TT, seeds=1 << WTEST, groups=report, one_closure_window36=one36,
               uncertified=len(unc), uncertified_list=unc[:50],
               xcheck_failures=[R for R, h, ok in res if not ok],
               certified_by={k: sum(1 for _, h, _ in res if h and h[2] == k) for k in ["S24"] + [f"T{L}" for L, _ in CERT]},
               latest_certification=max(h[0] for _, h, _ in res if h),
               T_certified=[[R, h[0], h[2]] for R, h, _ in res if h and h[2] != "S24"], seconds=round(time.time() - t0, 1),
               T_sets={f"L{L}_v{v}": sorted(S) for (L, v), S in CERT.items()})
    json.dump(out, open(f"combined_{word}_W{W}" + ("" if (WTEST, MODE) == (W, "min") else f"_test{WTEST}_{MODE}") + ".json", "w"))
    print(json.dumps({k: x for k, x in out.items() if k not in ("T_sets", "T_certified")}), flush=True)
    tc = out["T_certified"]
    print("T-certified:", len(tc), "max time", max((x[1] for x in tc), default=None), [x for x in tc if x[0] == 64049], flush=True)
