# Left completion from periodic (c, rho): columns as period-P words; exact finite-state periodicity in m.
import sys
P=int(sys.argv[1]) if len(sys.argv)>1 else 4
rho_word=[int(ch) for ch in (sys.argv[2] if len(sys.argv)>2 else '1100')]
MM=int(sys.argv[3]) if len(sys.argv)>3 else 200
c=[t%2 for t in range(P)]
def lam(u,v):   # u = a_m, v = a_{m-1} as period-P words; returns a_{m+1}
    return [u[(t+1)%P]^(u[t]|v[t]) for t in range(P)]
l=[c[(t+1)%P]^(c[t]|rho_word[t]) for t in range(P)]   # a_1 from Lambda at m=0 (pin + coupling)
cols=[c,l]
for m in range(1,MM): cols.append(lam(cols[m],cols[m-1]))
tau=[None]+[cols[m][0] for m in range(1,MM+1)]
print('c =',c,' rho =',rho_word,' l = a_1 =',l)
print('tau(R) = y(-1..-60):', ''.join(map(str,tau[1:61])))
# exact spatial period: smallest q with (a_{m+q},a_{m+q-1}) == (a_m,a_{m-1}) for some m, then periodic forever
found=None
for m in range(1,MM):
    for q in range(1,MM-m):
        if cols[m+q]==cols[m] and cols[m+q-1]==cols[m-1]:
            found=(m,q); break
    if found: break
m,q=found
print(f'column pair (a_m, a_(m-1)) returns: (a_{m+q}, a_{m+q-1}) = (a_{m}, a_{m-1}) with m={m}, q={q} -> a_(m+q)=a_m for all m>={m} (Lambda is a deterministic map on pairs)')
print('columns a_1..a_8 as period-%d words (time-periodic):'%P, [''.join(map(str,cols[k])) for k in range(1,9)])
print('spatial period word of the left tail (y(-1..-q)):', ''.join(str(tau[k]) for k in range(1,q+1)))
