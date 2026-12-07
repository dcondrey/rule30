"""Audit of p1-period2-invariant/z3_active_core_invariant.py (another session's script, not modified).
That script fits P(W) = C*len + sum phi + psi to 137 transitions at n = 4..7 and spot-checks n = 8..14.
Here the same fitted model is tested (a) at larger n, (b) along full forced chains from every state,
checking strict decrease and non-negativity at every step, and (c) for the sign of P on long words.
Writes z3_rank_audit.json."""
import json, sys, time
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from fastdk_core import distinct_final_states
from fastdk_fastedge import append_edge_fast

C = 49
phi = [[-50, 0, 0, -50], [0, -50, -50, 0], [-50, -50, 0, -50], [-50, -50, -50, 0]]
psi = [[0, 50, 50, 0]] * 4

def P(edge, endpoint):
    if len(edge) == 0: return C
    return len(edge) * C + sum(phi[edge[i]][edge[i + 1]] for i in range(len(edge) - 1)) + psi[edge[-1]][endpoint]

def forced(edge, endpoint):
    out = []
    for tail in (2, 3):
        cands = []
        for value in range(4):
            f = append_edge_fast(edge, endpoint, value)
            if f[-1] == tail: cands.append((f, value))
        if len(cands) == 1:
            ne, nv = cands[0]
            if nv not in (1, 2) or (endpoint == 1 and nv == 1): continue
            out.append((tail, ne, nv))
    return out

res = {}
for n in range(4, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 21):
    t0 = time.time()
    states = distinct_final_states(n)
    neg = dec_fail = steps = 0; first = None; minP = 10**9; maxlen = 0; chain_fail = 0; chain_neg = 0; longest = 0
    lens = set()
    for (edge, endpoint), _ in states.items():
        lens.add(len(edge)); p0 = P(edge, endpoint); minP = min(minP, p0)
        if p0 < 0: neg += 1
        for tail, ne, nv in forced(edge, endpoint):
            steps += 1
            if P(ne, nv) >= p0:
                dec_fail += 1
                if first is None: first = dict(n=n, edge=list(edge), endpoint=endpoint, tail=tail, next_edge=list(ne), next_endpoint=nv, P=p0, P_next=P(ne, nv))
            # follow the chain with the same tail
            cur_e, cur_v, cur_p, depth = ne, nv, P(ne, nv), 1
            while depth < 400:
                nxt = [x for x in forced(cur_e, cur_v) if x[0] == tail]
                if not nxt: break
                _, e2, v2 = nxt[0]; p2 = P(e2, v2)
                if p2 >= cur_p: chain_fail += 1
                if p2 < 0: chain_neg += 1
                cur_e, cur_v, cur_p, depth = e2, v2, p2, depth + 1
            longest = max(longest, depth)
    res[n] = dict(states=len(states), edge_lengths=sorted(lens), one_step_transitions=steps, negative_states=neg, min_P=minP,
                  one_step_decrease_failures=dec_fail, chain_decrease_failures=chain_fail, chain_negative=chain_neg,
                  longest_chain=longest, first_failure=first, seconds=round(time.time() - t0, 1))
    print(n, {k: v for k, v in res[n].items() if k != "first_failure"}, flush=True)
    if first: print("   first failure:", first, flush=True)
    if time.time() - t0 > 240: break
json.dump(res, open("experiments/rule30/left-diagonal-family/z3_rank_audit.json", "w"), indent=1)
