import sys
sys.argv = [sys.argv[0], '2']; sys.path.insert(0, '.')
import gap_automaton as G
cols = [(mu, nu) for mu in range(4) for nu in range(4) if G.failure_ok(mu, nu)]
for (mu0, nu0) in cols:
    start = (mu0, nu0, 0, int((mu0 & 1) == 0)); prev = {start: None}; q = [start]; goal = None
    while q and goal is None:
        s = q.pop(0); mu, nu, flag, s0 = s
        for mu2, nu2, flag2, dp in G.steps(mu, nu, flag):
            if not G.failure_ok(mu2, nu2): continue
            letter = 'T1' if (dp & 2) and (dp & 4) else ('T0' if dp & 2 else '.')
            s2 = s0 | int((mu2 & 1) == 0); st = (mu2, nu2, flag2, s2)
            if (mu2, nu2, flag2) == (mu0, nu0, 0) and s2:
                goal = (st, s, letter); break
            if st not in prev: prev[st] = (s, letter); q.append(st)
    if goal:
        path = [(goal[1], goal[2])]
        s = goal[1]
        while prev[s] is not None: s, l = prev[s]; path.append((s, l))
        path.reverse()
        print(f"closed failing walk from {(mu0, nu0)} of length {len(path)}:")
        print(" t  letter | mu1 nu1 e1 | mu2 nu2 e2 | frozen mu,nu")
        for t, ((mu, nu, flag, s0), l) in enumerate(path):
            m1, m2 = mu & 1, (mu >> 1) & 1; n1, n2 = nu & 1, (nu >> 1) & 1
            print(f"{t:2d}  {l:2s}     |  {m1}   {n1}  {m1^n1} |  {m2}   {n2}  {m2^n2} | {G.frozen(mu,0,2)} {G.frozen(nu,1,2)}")
        break
