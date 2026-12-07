"""Independent reproduction of the stated all-length identities, without re-running the
repo verifiers (which rewrite tracked JSON). Equality claims use exact section-string equality
(M_W = s_1..s_n, equal strings => equal actions); minimality claims use explicit
distinguishing outputs on a finite input."""
import sys, json
from itertools import product
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'p1-period2-invariant')); sys.path.insert(0, str(ROOT))
from endpoint_section_machine import block_section, word_step, J
import rw_interrupted_defect_absorption as ria

def sec(w): return block_section(w)[1]

def act(section, x):
    out, s = [], section
    for a in x:
        o, s = word_step(s, a); out.append(o)
    return tuple(out)

def distinguishes(s1, s2, maxlen=8):
    for L in range(1, maxlen+1):
        for x in product(range(4), repeat=L):
            if act(s1, x) != act(s2, x): return x
    return None

def f_pad(k): return {0: 0, 1: 0, 2: 2, 3: 2}.get(k, 3*k-8)

res = {}
# (1) F^{4k+3}(2^k 1 2^{3k+2} v) = F^{4k+3}(2^{4k+3} v): equal sections
res['identity_1_k_0_40'] = all(sec((2,)*k+(1,)+(2,)*(3*k+2)) == sec((2,)*(4*k+3)) for k in range(41))
# (9)-(10): f(k) exact minimum. equality at j=f(k) by string equality; inequality at j=f(k)-1 by explicit input
exact, sharp = [], []
for k in range(0, 21):
    j = f_pad(k)
    a = lambda j: sec((2,)*k+(1,2,2)+(2,)*j); b = lambda j: sec((2,)*(k+3+j))
    eq = a(j) == b(j)
    exact.append(eq)
    if j > 0:
        # any smaller padding j' < j must fail; test all j' in [0, j-1]
        sharp.append(all(a(jj) != b(jj) and distinguishes(a(jj), b(jj), 6 if k < 12 else 5) is not None for jj in range(j)) if k <= 9 else
                     all(a(jj) != b(jj) for jj in range(j)))
res['f_k_equality_at_f(k)_k_0_20'] = all(exact)
res['f_k_smaller_padding_fails_k_1_20_(string_inequality; distinguishing word searched k<=9)'] = all(sharp)
# interrupted absorption lemma, stronger form: 1 t ~ 2 t whenever J(t) begins 2,2 (B and C sync after 22)
lemma = []
for n in range(2, 15):
    for t in product((1, 2), repeat=n):
        if J(t)[:2] == (2, 2):
            lemma.append(sec((1,)+t) == sec((2,)+t))
res['leading_flip_lemma_all_binary_t_len_2_14_with_J(t)[:2]==(2,2)'] = {'cases': len(lemma), 'all_equal': all(lemma)}
# bridge: J(t)[:2]==(2,2) <=> t[:2]==(2,2) for binary t (J(t)[1]=morph(t)[0] reads only t[0..1]; locality is the
# repo's inverse_terminal/peel/terminal argument). Exhaustive to length 14; random long extensions for locality.
import random
bridge = all((J(t)[:2] == (2, 2)) == (t[:2] == (2, 2)) for n in range(2, 15) for t in product((1, 2), repeat=n))
rnd = random.Random(5)
loc = all(J(p+tuple(rnd.choice((1, 2)) for _ in range(rnd.randrange(0, 40))))[:2] == J(p+(2,)*30)[:2] for p in product((1, 2), repeat=2) for _ in range(30))
res['bridge_J(t)[:2]==(2,2)_iff_t[:2]==(2,2)_len2_14'] = bridge
res['J(t)[:2]_depends_only_on_t[:2]_random_extensions'] = loc
res['k_ge_2_absorption_k_2_60'] = all(sec((1,)+(2,)*k+(1,)) == sec((2,)*(k+1)+(1,)) for k in range(2, 61))
res['ria_threshold_certificate'] = {k: v for k, v in ria.threshold_certificate().items() if k in ('g_0', 'g_1')}
print(json.dumps(res, indent=1))
