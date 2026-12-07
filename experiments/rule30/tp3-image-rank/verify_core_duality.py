"""Exact local certificates and controls for finite-core/dual reversal."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from period3_011_zero_tail_dual import generator_action,zero_transition
from period3_active_core import quotient_driven_step,normalize_deep
from period3_signature import signature
PERIOD=(0,1,1)
P=((2,0,0),(2,0,2))

def forward_letter(a,q):
 out=0
 for j in range(3):
  carry=(q>>j)&1
  out|=(carry^int(a!=0))<<j
  a=2 if carry else int(a==2)
 return out,a

def interior(w):
 carry=0;out=[]
 for a in w:
  out.append(2 if carry else int(a==2));carry^=int(a!=0)
 return tuple(out)

def raw_step(w,phase):
 p=sum(a!=0 for a in w)&1;c=PERIOD[phase];following=PERIOD[(phase+1)%3]
 if c==1 and p!=(1^following):return None
 return interior(w)+(2 if p else c,)

def raw_macro(w):
 for phase in range(3):
  w=raw_step(w,phase)
  if w is None:return None
 return w

def flush(q):
 bits=[(q>>j)&1 for j in range(3)]
 suffix=[]
 # Insert each boundary and propagate it through the remaining layers.
 for phase in range(3):
  p=bits[phase];c=PERIOD[phase];following=PERIOD[(phase+1)%3]
  if c==1 and p!=(1^following):return None
  a=2 if p else c
  for layer in range(phase+1,3):
   carry=bits[layer];bits[layer]^=int(a!=0)
   a=2 if carry else int(a==2)
  suffix.append(a)
 return tuple(suffix)

def g(a,z):
 out=z^((z<<1)|(z<<2))
 if a:out^=1
 if a==2:out^=2*(1-(z&1))
 return out

def inverse_word_at_zero(u):
 z=0
 for a in reversed(u):z=g(a,z)
 return z

def macro_integer(x):
 if x%8 not in (0,7):return None
 d=x&1;z=x>>3
 # h_Pd inverse is the forward action of reverse(Pd).
 for a in reversed(P[d]):z=g(a,z)
 return z

def main():
 local=[]
 for a,q in product(range(3),range(8)):
  out,s=forward_letter(a,q)
  back,inverse_section=generator_action(a,out)
  assert (back,inverse_section)==(q,s)
  local.append({'symbol':a,'input':q,'output':out,'section':s})
 boundary=[]
 for q in range(8):
  out=flush(q)
  assert (out is not None)==(q in (0,7))
  if out is not None:assert out==tuple(reversed(P[q&1]))
  boundary.append({'input':q,'suffix':out})
 word_count=accepted=0
 for length in range(5):
  for u in product(range(3),repeat=length):
   word_count+=1;w=tuple(reversed(u));following=raw_macro(w);dual=zero_transition(u)
   assert (following is None)==(dual is None)
   assert signature(w)==inverse_word_at_zero(u)
   assert macro_integer(signature(w))==(None if following is None else signature(following))
   old=w
   for phase in range(3):
    old=quotient_driven_step(old,PERIOD,phase)
    if old is None:break
   assert old==(None if following is None else normalize_deep(following))
   if dual is not None:
    accepted+=1;assert following==tuple(reversed(dual[1]))
    assert signature(following)==inverse_word_at_zero(dual[1])
 # Three decisive controls of orientation, boundary and full macro domain.
 assert zero_transition((0,1)) is not None and raw_macro((0,1)) is None
 assert raw_macro(())==(0,0,2) and raw_macro(())!=tuple(reversed(P[1]))
 bad=(2,)
 assert raw_step(bad,0) is not None
 second=raw_step(raw_step(bad,0),1);assert second is not None
 assert raw_step(second,2) is None and zero_transition(bad) is None
 controls=['wrong reversal rejected','wrong branch prefix rejected','omitted final pin rejected']
 result={'status':'PASS','scope':'all local inverse/section and boundary-flush cases; written induction supplies arbitrary word length',
  'inverse_letter_cases':local,'boundary_cases':boundary,'finite_word_controls':word_count,
  'accepted_macro_controls':accepted,'negative_controls':controls,
  'checker_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
  'dependencies':{name:sha256((HERE.parent/name).read_bytes()).hexdigest() for name in
   ('period3_011_zero_tail_dual.py','period3_active_core.py','period3_signature.py','period3_survival_automaton.py')}}
 (HERE/'core_duality_verification.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ('inverse_letter_cases','boundary_cases','dependencies')}))
if __name__=='__main__':main()
