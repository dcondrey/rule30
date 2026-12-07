from __future__ import annotations

from fractions import Fraction

from coupled_birth_rank import exact_feasible


def recover(model, floats):
    active = {j for j, x in enumerate(floats) if abs(x) > 1e-10}
    weights = {j for j in active if model.variables[j][0] in ("offset", "weight")}
    potentials = active - weights
    anchor = -1
    parent = {j: j for j in potentials | {anchor}}
    size = dict.fromkeys(parent, 1)
    difference = {j: {} for j in parent}
    constant = dict.fromkeys(parent, Fraction(0))
    equations = []

    def combine(*terms):
        out = {}
        for factor, row in terms:
            for j, value in row.items():
                out[j] = out.get(j, Fraction(0)) + factor * value
                if not out[j]:
                    del out[j]
        return out

    def find(node):
        if parent[node] != node:
            previous = parent[node]
            root, row, value = find(previous)
            difference[node] = combine((1, difference[node]), (1, row))
            constant[node] += value
            parent[node] = root
        return parent[node], difference[node], constant[node]

    for raw, rhs in zip(model.rows, model.rhs):
        if abs(sum(a * floats[j] for j, a in raw.items()) - rhs) >= 1e-10:
            continue
        row = {j: Fraction(a) for j, a in raw.items() if j in active}
        aux = [(j, a) for j, a in row.items() if j in potentials]
        rank = {j: a for j, a in row.items() if j in weights}
        if not aux:
            equations.append((rank, Fraction(rhs)))
            continue
        assert len(aux) <= 2 and all(abs(a) == 1 for j, a in aux)
        if len(aux) == 1:
            node, factor = aux[0]
            plus, minus = node, anchor
            delta, bound = {j: -a / factor for j, a in rank.items()}, Fraction(rhs) / factor
        else:
            assert {a for j, a in aux} == {-1, 1}
            plus = next(j for j, a in aux if a == 1)
            minus = next(j for j, a in aux if a == -1)
            delta, bound = {j: -a for j, a in rank.items()}, Fraction(rhs)
        root_p, row_p, value_p = find(plus)
        root_m, row_m, value_m = find(minus)
        relation = combine((1, delta), (1, row_m), (-1, row_p))
        value = bound + value_m - value_p
        if root_p == root_m:
            equations.append((relation, -value))
        elif root_p == anchor or root_m != anchor and size[root_p] > size[root_m]:
            parent[root_m] = root_p
            difference[root_m] = {j: -a for j, a in relation.items()}
            constant[root_m] = -value
            size[root_p] += size[root_m]
        else:
            parent[root_p] = root_m
            difference[root_p] = relation
            constant[root_p] = value
            size[root_m] += size[root_p]
    pivots = {}
    for row, rhs in sorted(equations, key=lambda x: len(x[0])):
        while row:
            pivot = min(row)
            factor = row[pivot]
            if pivot not in pivots:
                pivots[pivot] = ({j: a / factor for j, a in row.items()}, rhs / factor)
                break
            previous, bound = pivots[pivot]
            row = combine((1, row), (-factor, previous))
            rhs -= factor * bound
        if not row:
            assert rhs == 0, "numerically selected tight face inconsistent"
    values = [Fraction(0)] * len(floats)
    free_weights = weights - pivots.keys()
    for j in free_weights:
        values[j] = Fraction(float(floats[j])).limit_denominator(10 ** 8)
    for pivot in sorted(pivots, reverse=True):
        row, rhs = pivots[pivot]
        values[pivot] = rhs - sum(a * values[j] for j, a in row.items() if j != pivot)
    roots = set()
    for j in potentials:
        root, row, value = find(j)
        roots.add(root)
        base = Fraction(0) if root == anchor else Fraction(float(floats[root])).limit_denominator(10 ** 8)
        values[j] = base + value + sum(a * values[k] for k, a in row.items())
    exact_feasible(model, values)
    return values, {"active_rank_variables": len(weights), "rank_pivots": len(pivots),
                    "free_rank_variables": len(free_weights), "active_potentials": len(potentials),
                    "potential_components": len(roots), "projected_tight_equations": len(equations)}
