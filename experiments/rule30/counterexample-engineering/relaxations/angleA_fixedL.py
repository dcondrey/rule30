# Angle A with a fixed finite left row L (right side arbitrary, infinite allowed).
import sys, random
from r30lib import *
Lstr=sys.argv[1]; HMAX=int(sys.argv[2]) if len(sys.argv)>2 else 80
N=len(Lstr)
l,tpin=left_only(Lstr,HMAX)
print(f'L = y(-{N}..-1) = {Lstr}')
print(f'pin (x^t(-1)=1 at odd t) first fails at t = {tpin} (left-only computation, no right data used)')
e=[l[2*k] for k in range(0,(len(l)+1)//2) if 2*k<len(l)]
print('e_k = x^{2k}(-1) for 2k < t_pin:', ''.join(map(str,e)))
# independence check: the column -1 of the full orbit (L,0,R) agrees with l while the centre alternates
random.seed(1)
for trial in range(4):
    R=''.join(random.choice('01') for _ in range(40))
    cen,lc=full_centre(Lstr,R,HMAX)
    s=next((t for t in range(len(cen)) if cen[t]!=t%2), None)
    agree=all(lc[t]==l[t] for t in range(min(s if s is not None else len(l), len(l))))
    print(f'  random R trial {trial}: centre first mismatch at t={s}; column -1 agrees with left-only l for t<{min(s,len(l)) if s is not None else len(l)}: {agree}')
# nested sets E_H: right rows compatible with alternation through H. E_H depends on R|[1,H+1] only.
cnt,wit=consistent_right_prefixes(e, tpin+1 if tpin is not None else HMAX)
print('width n -> number of right rows on [1,n] meeting every coupling rho_{2k} = NOT e_k with 2k <= n-1:')
print('  ', ' '.join(f'{n}:{c}' for n,c in enumerate(cnt)))
nempty=next((n for n,c in enumerate(cnt) if c==0), None)
if nempty is None:
    print(f'E_H nonempty for every H <= {tpin-1}; E_H = empty for H >= {tpin} because the pin fails at t = {tpin} (left-only).')
    print(f'  explicit right row in E_{tpin-1}: R = {wit} (then zeros; any continuation keeps membership)')
else:
    H_empty=nempty-1
    print(f'E_H = empty from H = {H_empty} (coupling at even time {H_empty} unrealisable by ANY right data), before the pin death at t = {tpin}.')
    print(f'  explicit right row in E_{H_empty-1}: R = {wit}')
