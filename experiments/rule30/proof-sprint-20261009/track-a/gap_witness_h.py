import sys
sys.path.insert(0, '.')
import gap_automaton as G
R = G.R; h = int(sys.argv[2])
cols = [(mu, nu) for mu in range(1 << R) for nu in range(1 << R) if G.failure_ok(mu, nu)]
def succs(mu, nu, flag):
    return [(m2, n2, f2, dp) for (m2, n2, f2, dp) in G.steps(mu, nu, flag) if G.failure_ok(m2, n2)]
shown = 0
for (mu0, nu0) in cols:
    layers = [{(mu0, nu0, 0, 0): None}]
    for depth in range(1, h + 1):
        nxt = {}
        for s in layers[-1]:
            mu, nu, flag, par = s
            for m2, n2, f2, dp in succs(mu, nu, flag):
                st = (m2, n2, f2, par ^ dp)
                if st not in nxt: nxt[st] = s
        layers.append(nxt)
    goal = (mu0, nu0, 0, G.target)
    if goal in layers[h]:
        path = [goal]
        for depth in range(h, 0, -1): path.append(layers[depth][path[-1]])
        path.reverse()
        word = []
        for a, b in zip(path, path[1:]):
            swap = ((a[3] ^ b[3]) >> 1) & 1; beta = ((a[3] ^ b[3]) >> 2) & 1
            word.append('T1' if swap and beta else 'T0' if swap else '.')
        print(f"R={R} h={h} witness: {' '.join(word)}   |T|={sum(w != '.' for w in word)} dots={word.count('.')}")
        shown += 1
        if shown >= 4: break
