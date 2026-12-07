import sys
T=int(sys.argv[1]); N=T+2; x=1<<N; rows=[]
for t in range(T+1):
    rows.append(x); x=((x<<1)^(x|(x>>1)))
def A(t,j): return (rows[t]>>(j-t+N))&1 if j<=2*t else 0
t0=T//2
out=[]
for j in range(0,60):
    s=[A(t,j) for t in range(t0,T+1)]
    if all(v==1 for v in s): out.append('1')
    elif all(v==0 for v in s): out.append('0')
    else: out.append('.')
print('eventual constant per left diagonal j=0..59:', ''.join(out))
