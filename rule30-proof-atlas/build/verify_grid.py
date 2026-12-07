"""Re-simulate lone-seed Rule 30 and test the grid annotations that state an exact, checkable fact.

Run from the repository root:  uv run --with numpy python rule30-proof-atlas/build/verify_grid.py
Writes data/research-metadata/grid_verification.json, which 2-enrich.py reads.
A match confirms the claim over the rows simulated and that the region's coordinates are placed as
drawn (x = -t + d for left diagonals, x = t - d for right diagonals). It does not prove an all-t claim.
"""
import itertools, json, os, subprocess, sys, tempfile
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
META = os.path.join(ROOT, 'data', 'research-metadata')

C_SRC = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
static inline int get(uint64_t*a,long i){return (a[i/64]>>(i%64))&1;}
int main(int argc,char**argv){
  long T=atol(argv[1]); long W=2*T+4; long nw=(W+63)/64+2; long c0=T+2;
  uint64_t*a=calloc(nw,8),*b=calloc(nw,8); a[c0/64]|=1ULL<<(c0%64);
  int nd=argc-3; long*sd=malloc(nd*8); char*sid=malloc(nd);
  for(int k=0;k<nd;k++){ sid[k]=argv[3+k][0]; sd[k]=atol(argv[3+k]+1); }
  unsigned char*out=malloc((size_t)nd*T);
  for(long t=0;t<T;t++){
    for(int k=0;k<nd;k++){ long x=sid[k]=='L'?-t+sd[k]:(sid[k]=='R'?t-sd[k]:sd[k]); long i=c0+x; out[(size_t)k*T+t]=(i>=0&&i<W)?get(a,i):0; }
    long lo=(c0-t-2)/64; if(lo<0)lo=0; long hi=(c0+t+2)/64+1; if(hi>=nw)hi=nw-1;
    uint64_t carry=0;
    for(long w=lo;w<=hi;w++){ uint64_t r=a[w],nx=(w<nw-1)?a[w+1]:0; uint64_t l=(r<<1)|carry; carry=r>>63; uint64_t rt=(r>>1)|(nx<<63); b[w]=l^(r|rt); }
    uint64_t*tmp=a;a=b;b=tmp;
  }
  FILE*f=fopen(argv[2],"wb"); fwrite(out,1,(size_t)nd*T,f); fclose(f); return 0; }
'''
# selector letters: L<d> is x=-t+d, R<d> is x=t-d, C<x> is the fixed column x (x may be negative via 'C-1')

def simulate(tmp, T, specs):
    src = os.path.join(tmp, 'r30.c'); exe = os.path.join(tmp, 'r30'); out = os.path.join(tmp, f'o{T}.bin')
    open(src, 'w').write(C_SRC)
    if not os.path.exists(exe):
        subprocess.run(['cc', '-O3', '-o', exe, src], check=True)
    subprocess.run([exe, str(T), out] + specs, check=True)
    return np.fromfile(out, dtype=np.uint8).reshape(len(specs), T)


def last_mismatch(s, p):
    mm = np.nonzero(s[:-p] != s[p:])[0]
    return int(mm[-1] + 1) if len(mm) else 0


def bigint_rows(n):
    W = 2 * n + 3; row = 1 << (n + 1)
    for _ in range(n):
        yield row
        row = ((row << 1) ^ (row | (row >> 1))) & ((1 << W) - 1)


def main():
    ann = json.load(open(os.path.join(META, 'grid_annotations.json')))['annotations']
    key = lambda a: (os.path.basename(a['doc']), a['label'])
    res = []
    def add(a, ok, observed, through):
        res.append(dict(doc=a['doc'], label=a['label'], result='match' if ok else 'MISMATCH', observed=observed, through_t=through))
    with tempfile.TemporaryDirectory() as tmp:
        cols = simulate(tmp, 1 << 20, ['C-1', 'C0', 'C1'])
        c0, c1 = cols[1], cols[2]
        T2 = 212608
        d = simulate(tmp, T2, ['L0', 'R0', 'R1', 'R16', 'R33', 'L400', 'L87867'])
        L0, R0, R1, R16, R33, L400, L87867 = d
        def runs(x):
            m = [0, 0]
            for k, g in itertools.groupby(x.tolist()):
                m[k] = max(m[k], sum(1 for _ in g))
            return m
        for a in ann:
            lab, r = a['label'], a['region']
            if a['space'] not in ('lone_seed', 'all_finite_seeds'):
                continue
            if r['kind'] == 'diagonal' and r['d'] == 0 and r['t1'] is None and a['status'] == 'proved' and ('edge' in lab.lower() or 'occupied' in lab.lower()):
                arr = L0 if r['side'] == 'left' else R0
                add(a, bool(arr.all()), f"edge diagonal is 1 at all {T2} rows", T2)
            elif lab.startswith('Diagonal x=B+t-1 equals'):
                add(a, bool((R1 == (np.arange(T2) % 2)).all()), f"x=t-1 equals t mod 2 at all {T2} rows", T2)
            elif lab.startswith('Centre column reproduced to n=1,000,000'):
                n = int(c0[:10**6].sum()); add(a, n == 500768, f"ones in first 10^6 rows = {n}", 10**6 - 1)
            elif lab.startswith("Generator agrees bit-exactly with Wolfram's"):
                n = int(c0[:10**6].sum()); add(a, n == 500768, f"ones in first 10^6 rows = {n} (published 500768); bits themselves not compared", 10**6 - 1)
            elif lab.startswith('Lone-seed centre column symbol density 0.500362'):
                v = c0[:200001].mean(); add(a, abs(v - 0.500362) < 5e-7, f"density over 200001 rows = {v:.6f}", 200000)
            elif lab.startswith('Column 1 has density of ones 0.5007'):
                v = c1[:200000].mean(); add(a, abs(v - 0.5007) < 5e-5, f"density = {v:.4f}", 199999)
            elif lab.startswith('Centre column longest runs over 2^20'):
                m = runs(c0); add(a, m == [19, 22], f"longest 0-run {m[0]}, 1-run {m[1]}", (1 << 20) - 1)
            elif lab.startswith('Left diagonal d=400'):
                s = L400[:32768]; add(a, last_mismatch(s, 16) == 498 and all(last_mismatch(s, p) > 498 for p in (1, 2, 4, 8)), f"period 16 from row {last_mismatch(s, 16)}", 32767)
            elif lab.startswith('Right diagonal d=33'):
                s = R33[:32768]; add(a, last_mismatch(s, 4096) == 0 and last_mismatch(s, 2048) > 0, f"4096-periodic from row 0; 2048 fails until row {last_mismatch(s, 2048)}", 32767)
            elif lab.startswith('Right diagonal at offset 16'):
                add(a, last_mismatch(R16, 256) == 0 and last_mismatch(R16, 128) > 0, f"256-periodic from row 0; 128 fails until row {last_mismatch(R16, 128)}", T2)
            elif lab.startswith('Left diagonal 87,867'):
                s = L87867; add(a, last_mismatch(s, 16) > 200000 and last_mismatch(s, 32) < 120000, f"16-periodic fails until row {last_mismatch(s, 16)}; 32-periodic from row {last_mismatch(s, 32)}", T2)
            elif lab.startswith('Lone seed: sum_{t<T} D_t'):
                cum = 0; ok = True; n = 3000
                for t, row in enumerate(bigint_rows(n)):
                    cum += bin(row & (row >> 1)).count('1'); T1 = t + 1
                    if 5 * cum > 2 * T1 * T1 + 4 * T1 - 6: ok = False; break
                add(a, ok, f"bound holds for every T <= {n}", n)
    out = os.path.join(META, 'grid_verification.json')
    json.dump(dict(simulated_rows=dict(centre_columns=1 << 20, diagonals=212608), items=res), open(out, 'w'), indent=1)
    bad = [r for r in res if r['result'] != 'match']
    print(f"{len(res)} annotations re-simulated, {len(bad)} mismatches")
    for r in bad: print('MISMATCH', r)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
