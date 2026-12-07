"""Localisation test (item 2). For each depth m, the shortest suffix window of the response prefix e_0..e_{q-1}
(q = floor((m-1)/2) + 1, the bits y(-m) = a_m(0) can depend on, Lemma D) that determines y(-m) on the exact
language P_q (phase 0, n = 64). Every factor of a response is a prefix, so the same windows hold for a_m(2k) at
every k. Pre-registered readings: bounded windows to m about 100 would make the left generator a finite-state
recurrence over the language (eventually periodic generated words, closed by Lemma A); windows growing with q
close that route. Usage: window.py [mmax]"""
import json, sys, numpy as np
import os
LANG=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','proof-sprint-20261009','track-a','period2','logs','response_language_sat_n64.json'))
d=json.load(open(LANG))
H=d['P']['64']
n=64
E=np.array([[1-int(ch) for ch in w] for w in H],dtype=np.uint8)   # e = 1 - h
Nw=len(E); T=2*n
c=np.tile(np.array([t%2 for t in range(T)],dtype=np.uint8),(Nw,1))
l=np.ones((Nw,T),dtype=np.uint8); l[:,0::2]=E
MMAX=int(sys.argv[1]) if len(sys.argv)>1 else 127
Y=np.zeros((Nw,MMAX+1),dtype=np.uint8)
prev,cur=c,l
Y[:,1]=l[:,0]
for m in range(1,MMAX):
    nxt=cur[:,1:]^(cur[:,:-1]|prev[:,:-1])
    prev,cur=cur[:,:-1],nxt
    Y[:,m+1]=cur[:,0]

def keys(arr):
    # pack rows of bits into bytes keys
    return [bytes(r) for r in np.packbits(arr,axis=1)]
for m in range(1,MMAX+1):
    q=(m-1)//2+1
    pre=E[:,:q]
    _,idx=np.unique(np.packbits(pre,axis=1),axis=0,return_index=True)
    P=pre[idx]; y=Y[idx,m]
    vals=set(y.tolist())
    wmin=None
    for w in range(0,q+1):
        suf=P[:,q-w:] if w else np.zeros((len(P),1),dtype=np.uint8)
        k=np.packbits(suf,axis=1)
        # determinacy: each key maps to a single y
        kk=np.concatenate([k,y[:,None]],axis=1)
        nk=len(np.unique(k,axis=0)); nkk=len(np.unique(kk,axis=0))
        if nk==nkk: wmin=w; break
    print(f"m={m:3d} q={q:2d} |P_q|={len(P):6d} values={sorted(vals)} suffix-window={wmin}",flush=True)
