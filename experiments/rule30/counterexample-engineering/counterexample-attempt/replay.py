# Direct forward replay of one collapse step. Given a word w = e_0..e_j (with e_j = g_j, so y(-(2j+1)) = 0),
# take the finite row L = y(-(2j+1))..y(-1) from the sideways completion and evolve it forward under
# c_t = t mod 2 with r30lib.left_only. Column -1 must equal l = (e_0,1,e_1,1,...) for t <= 2j, and the
# truncation (true y(-(2j+2)) = 1 replaced by 0) must surface as x^{2j+1}(-1) = 0: the pin fails.
import subprocess, sys
sys.path.insert(0, '../relaxations')
from r30lib import left_only
def ycells(w):
    open('replay.e', 'w').write(w)
    out = subprocess.run(['./lam', 'fixed', 'replay.e'], capture_output=True, text=True, check=True).stdout.split('\n')
    y = {}
    for line in out:
        if line:
            j, ej, o, ev = map(int, line.split()); y[2*j+1] = o; y[2*j+2] = ev
    return y
def replay(w, label):
    j = len(w) - 1
    y = ycells(w)
    assert y[2*j+1] == 0, 'last letter is not g_j'
    L = ''.join(str(y[m]) for m in range(2*j+1, 0, -1))
    l, fail = left_only(L, 2*j + 3)
    exp = [int(w[t//2]) if t % 2 == 0 else 1 for t in range(2*j+1)]
    agree = l[:2*j+1] == exp
    print(f'{label}: j={j}, y(-{2*j+1})=0 (e_j=g_j={w[-1]}), y(-{2*j+2})={y[2*j+2]} (sideways)')
    print(f'  forward replay of width-{len(L)} row: column -1 equals l for t<= {2*j}: {agree}; '
          f'first pin failure at t={fail}; x^{2*j+1}(-1)={l[2*j+1] if len(l) > 2*j+1 else None}')
    print(f'  last 12 letters e_{j-11}..e_{j}: {w[-12:]}; other letter {1-int(w[-1])} gives y(-{2*j+1})=1')
    return fail == 2*j + 1 and agree
if __name__ == '__main__':
    print(replay(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'replay'))

def replay_odd(w, label):
    """Fixed-target case: y(-(2j+1)) = e_j XOR g_j = 1. Evolve L = y(-2j)..y(-1): column -1 equals l for t < 2j,
    and x^{2j}(-1) = g_j = 1 - e_j, so the target letter e_j cannot be produced by any row vanishing beyond 2j."""
    j = len(w) - 1
    y = ycells(w)
    assert y[2*j+1] == 1
    L = ''.join(str(y[m]) for m in range(2*j, 0, -1))
    l, fail = left_only(L, 2*j + 1)
    exp = [int(w[t//2]) if t % 2 == 0 else 1 for t in range(2*j)]
    print(f'{label}: j={j}, y(-{2*j+1})=1 (sideways); forward replay of width-{len(L)} row: column -1 equals l for t<{2*j}: '
          f'{l[:2*j] == exp}; x^{2*j}(-1)={l[2*j]} but e_{j}={w[-1]}')
    return l[:2*j] == exp and l[2*j] != int(w[-1])
