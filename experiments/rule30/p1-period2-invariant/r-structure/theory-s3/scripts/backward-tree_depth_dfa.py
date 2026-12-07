"""State growth of the depth-t backward-chain languages (Angle B, section 4 of the attempt).

J_t = rows y (read from the wall outward, y_1 y_2 ... y_L 0^(t+3)) that are F^t-images of a finite row
through a chain R_(T-t) -> ... -> R_T = y with the (L1) wall bits alpha_j = 1 at the odd times of the
chain (y at even time T, so levels 1, 3, 5, ... carry alpha = 1) and C(y) = 1.
I_t = the same without the (L1) constraints on the alphas.

Cascade NFA: level j reconstructs R_(T-j) from R_(T-j+1) by left-permutivity with pair state
(x_(m-1), x_m), initial (0, alpha_j); one input symbol advances every level once, the bit produced by
level j feeding level j+1.  Initial NFA states are the tuples of pairs reached after the alphas are
consumed.  Reading y then t+3 zeros, a level's pair is (0,0) iff its row was finite (else (1,1), the E1
dichotomy), so acceptance is "every level's pair is (0,0)".
Reported per t: number of reachable subsets of the subset construction (upper bound on the minimal
DFA size), number of distinct residual languages with suffixes of length <= K among those subsets
(lower bound), and the number of accepted words of each length (a census cross-check).
Usage: uv run --no-project --with numpy python backward-tree_depth_dfa.py [T_MAX=6] [K=10]
"""
import sys
from itertools import product

T_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 6
K = int(sys.argv[2]) if len(sys.argv) > 2 else 10


def F(X):
    return (X >> 1) ^ (X | (X << 1))


def C(X):
    return (X & 1) ^ ((X >> 1) & 1)


def cascade_step(pairs, a):
    """Advance the cascade on one input symbol a (a bit of y); returns the new tuple of pairs."""
    out = []
    bit = a
    for (p, q) in pairs:
        nb = bit ^ (p | q)
        out.append((q, nb))
        bit = nb
    return tuple(out)


def initial_states(t, l1):
    """Tuples of pairs after the alphas are consumed.  Level j starts (0, alpha_j) and must consume
    x^(j-1)_1 .. x^(j-1)_(j-1); we realise this by building level by level."""
    inits = set()
    for alphas in product((0, 1), repeat=t):
        if l1 and any(alphas[j] == 0 for j in range(0, t, 2)):  # levels 1,3,5,... (index 0,2,4,...)
            continue
        pairs = []
        prev_row = None  # bits x^(j-1)_1..x^(j-1)_(j-1) of the previous level
        for j in range(t):
            pair = (0, alphas[j])
            row = [alphas[j]]
            if prev_row is not None:
                for b in prev_row:
                    nb = b ^ (pair[0] | pair[1])
                    pair = (pair[1], nb)
                    row.append(nb)
            pairs.append(pair)
            prev_row = row
        inits.add(tuple(pairs))
    return frozenset(inits)


def accepting(subset):
    return any(all(p == (0, 0) for p in pairs) for pairs in subset)


def build(t, l1):
    start = initial_states(t, l1)
    seen = {start: 0}
    order = [start]
    trans = {}
    i = 0
    while i < len(order):
        S = order[i]
        i += 1
        for a in (0, 1):
            T = frozenset(cascade_step(pairs, a) for pairs in S)
            if T not in seen:
                seen[T] = len(order)
                order.append(T)
            trans[(seen[S], a)] = seen[T]
    acc = [accepting(S) for S in order]
    return order, trans, acc, seen[start]


def residual_signature(order, trans, acc, i, K):
    """Acceptance bits of all suffixes of length <= K from state i, as a tuple."""
    sig = []
    frontier = [i]
    for _ in range(K + 1):
        sig.append(tuple(acc[s] for s in frontier))
        frontier = [trans[(s, a)] for s in frontier for a in (0, 1)]
    return tuple(sig)


def count_accepted(t, l1, order, trans, acc, start, n_max):
    """Words y_1..y_L with y_L = 1 accepted after t+3 trailing zeros (and C(y) = 1 when l1),
    checked against the direct census F^t of finite rows of width L - t."""
    res = []
    for L in range(t + 1, n_max + 1):
        n_acc = 0
        n_direct = 0
        for Y in range(1 << (L - 1), 1 << L):
            if l1 and C(Y) != 1:
                continue
            s = start
            for m in range(L):
                s = trans[(s, (Y >> m) & 1)]
            for _ in range(t + 3):
                s = trans[(s, 0)]
            if acc[s]:
                n_acc += 1
        # direct: images of width L-t seeds W under F^t with wall bits 1 at odd chain times
        imgs = set()
        for W in range(1 << (L - t - 1), 1 << (L - t)):
            X = W
            ok = True
            for s_ in range(t):
                # X is R_(T-t+s_); its wall bit is at chain time T - t + s_, odd iff (t - s_) odd
                if (t - s_) % 2 == 1 and l1 and (X & 1) != 1:
                    ok = False
                    break
                X = F(X)
            if ok and (not l1 or C(X) == 1):
                imgs.add(X)
        n_direct = len(imgs)
        res.append((L, n_acc, n_direct))
    return res


print("t | L1 | reachable subsets | distinct K-residuals | accepted-word counts by width L (NFA = direct census)")
for t in range(1, T_MAX + 1):
    for l1 in (False, True):
        order, trans, acc, start = build(t, l1)
        sigs = {residual_signature(order, trans, acc, i, K) for i in range(len(order))}
        n_max = min(t + 9, 16)
        counts = count_accepted(t, l1, order, trans, acc, start, n_max)
        ok = all(a == d for _, a, d in counts)
        print(f"{t} | {'L1' if l1 else '--'} | {len(order):7d} | {len(sigs):7d} | "
              + " ".join(f"L={L}:{a}" for L, a, d in counts) + f" | {'PASS' if ok else 'FAIL'}")
