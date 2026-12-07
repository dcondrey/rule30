# Exact death of a left-finite candidate: left row y_L of width N under the alternating drive.
# Print the strip x^t(-4..0) with the pin checks, the e-sequence, and the first failing odd time.
import sys
N=int(sys.argv[1]); bits=sys.argv[2]   # bits = y(-N+1..-1) as a string, left to right
TCAP=int(sys.argv[3]) if len(sys.argv)>3 else 60
S=N+TCAP+2; mask0=(1<<(S+1))-1
x=1<<(S-N)
for i,b in enumerate(bits):
    if b=='1': x|=1<<(S-N+1+i)
def row(x,lo,hi): return ''.join(str((x>>(S+p))&1) for p in range(lo,hi+1))
print('t   x^t(-N-t..0)                              pin  e')
e=[]
t=0
while t<=TCAP:
    pin=''
    if t%2==1: pin='ok' if (x>>(S-1))&1 else 'FAIL'
    else: e.append((x>>(S-1))&1)
    print(f'{t:3d} {row(x,-N-t,0):>40s} {pin:4s} {"e%d=%d"%(len(e)-1,e[-1]) if t%2==0 else ""}')
    if pin=='FAIL': break
    x=((x<<1)^(x|(x>>1)))&mask0; t+=1
    if t%2==1: x|=1<<S
    else: x&=~(1<<S)
print('e =',''.join(map(str,e)))
