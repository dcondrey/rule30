import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'.')
from itertools import permutations, combinations
from psi_kernel import Endpoint
import seam_history_inheritance as shi
W=tuple(int(ch) for ch in "12212121212121212"); n=len(W); c=2
e=Endpoint()
for s in W: e.append(s)
run,Q=shi.run(e,W,n,c,"wide",n+4)
print("run",run,"Q",Q)
def cut(word,j):
    e=Endpoint()
    for s in word+Q[:j]: e.append(s)
    return e.peek(Q[j])[1][n]
assert all(cut(W,j)==c for j in range(run))
D=[]
for j in range(run):
    D.append(sorted(i for i in range(n) if cut(W[:i]+(3-W[i],)+W[i+1:],j)!=c))
print("D",D)
twos=[i for i in range(n) if W[i]==2]
adj=[[i for i in D[j] if W[i]==2] for j in range(run)]
print("adj2",adj)
best=0
for k in range(run,0,-1):
    found=False
    for steps in combinations(range(run),k):
        # brute force: try to assign distinct 2s
        def rec(idx,used):
            if idx==len(steps): return True
            return any(rec(idx+1,used|{i}) for i in adj[steps[idx]] if i not in used)
        if rec(0,frozenset()): found=True; break
    if found: best=k; break
print("brute max matching",best,"#2",len(twos),"22 at",[i for i in range(n-1) if W[i]==W[i+1]==2])
