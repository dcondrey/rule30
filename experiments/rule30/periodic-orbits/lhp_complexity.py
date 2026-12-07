import random, math
def lhp_col1(word, y_bits, T):
    # left half-plane, bit i = cell -(i+1); column 0 = drive
    p=len(word); row=0
    for i,b in enumerate(y_bits): row|=b<<i
    out=[]
    for t in range(T):
        out.append(row&1)
        c=int(word[t%p])
        row = ((row>>1) ^ (row | ((row<<1)|c)))
        row &= (1<<(len(y_bits)+t+2))-1
    return out
def complexity(s, n):
    return len({tuple(s[i:i+n]) for i in range(len(s)-n)})
random.seed(1)
T=1<<16
for word in ('0111','0011','0001'):
    for name,y in (('lone',[1]),('rand8',[random.randint(0,1) for _ in range(8)]),('rand16',[random.randint(0,1) for _ in range(16)])):
        l=lhp_col1(word,y,T)
        u=[l[t] for t in range(T//4,T) if word[t%len(word)]=='0']   # column -1 on the zero set, after a burn-in
        pn=[complexity(u,n) for n in (4,8,12,16)]
        print(word,name,'len',len(u),'p(n) n=4,8,12,16:',pn,'log2 p(16)/16 = %.3f'%(math.log2(pn[-1])/16))
