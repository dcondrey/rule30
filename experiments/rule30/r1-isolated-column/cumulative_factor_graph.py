"""Exact eventual avoidance graph after the certified family-seam exclusion.

Mechanism: every actual alternating-centre rho tail avoids the input factors.
Kill condition: every recurrent SCC is a simple cycle. A branching SCC instead
returns explicit uniform accepted loop families; their realizability is open.
No necklace census, cone solving, or frozen-file mutation is performed.
"""
from __future__ import annotations

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TERMINAL = HERE.parent / 'terminal-period'
SEAM = HERE.parent / 'family-seam'
sys.path.insert(0, str(TERMINAL))
import factor_graph as frozen_graph
from core_factor_graph import fast_automaton


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recurrent_tarjan(edges):
    # Independent SCC check; graph is small enough for the recursive algorithm.
    sys.setrecursionlimit(max(10000, 4*len(edges)))
    index, low, stack, active, result = {}, {}, [], set(), []

    def visit(v):
        index[v] = low[v] = len(index)
        stack.append(v)
        active.add(v)
        for w in edges[v].values():
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in active:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            component = []
            while True:
                w = stack.pop()
                active.remove(w)
                component.append(w)
                if w == v:
                    break
            result.append(sorted(component))

    for v in range(len(edges)):
        if v not in index:
            visit(v)
    return sorted(result)


def read_inputs():
    paths = [TERMINAL/'core-factor-results.json',
             TERMINAL/'factor-cone-results.json', TERMINAL/'core-factor-cone-results.json',
             SEAM/'uniform-seam-certificate.json', SEAM/'diagnostic-results.json']
    core, first_cone, core_cone, uniform, diagnostic = [json.loads(p.read_text()) for p in paths]
    assert uniform['sat'] is False and uniform['proof_check']['checked']
    assert len(diagnostic['rows']) == 11
    factors = [(word, 'terminal core-factor graph') for word in core['minimal_factors']]
    for stem, data in [('factor', first_cone), ('core-factor', core_cone)]:
        assert data['proof_check']['checked'] and data['proof_check']['empty_seen']
        for relative, digest in data['files'].items():
            assert sha(TERMINAL/relative) == digest
        factors.append((data['forbidden_prefix'], f'terminal {stem} cone'))
    for relative, digest in uniform['files'].items():
        assert sha(SEAM/relative) == digest
    factors.append((uniform['word'], 'uniform family seam'))
    for row in diagnostic['rows']:
        path = SEAM/f"certificate-k{row['k']}.json"
        paths.append(path)
        certificate = json.loads(path.read_text())
        assert certificate['n'] == row['n'] == len(row['forbidden_prefix'])
        check = certificate.get('proof_check', certificate)
        assert check.get('checked', check.get('verified', False)), check
        for relative, digest in certificate['files'].items():
            assert sha(SEAM/relative) == digest
        factors.append((row['forbidden_prefix'], f"family k={row['k']} boundary"))
    return core, factors, {str(p.relative_to(HERE.parent)): sha(p) for p in paths}


def build_result():
    core, factors, sources = read_inputs()
    unique = sorted({word for word, source in factors}, key=lambda w: (len(w), w))
    minimal = []
    redundancy = []
    for word in unique:
        contained = next((other for other in minimal if other in word), None)
        if contained:
            redundancy.append(dict(word=word, implied_by=contained))
        else:
            minimal.append(word)
    states, edges = fast_automaton(minimal)
    assert (states, edges) == frozen_graph.automaton(minimal)
    components = sorted(frozen_graph.components(edges))
    assert components == recurrent_tarjan(edges)
    components = [comp for comp in components if len(comp) > 1 or comp[0] in edges[comp[0]].values()]
    summaries, families = [], []
    positives = set(json.loads(frozen_graph.SOURCE.read_text())['positive_tori'])
    for component in components:
        allowed = set(component)
        branches = [s for s in component if sum(t in allowed for t in edges[s].values()) == 2]
        summaries.append(dict(states=len(component),
                              edges=sum(t in allowed for s in component for t in edges[s].values()),
                              branching_states=len(branches), state_ids=component))
        for start in branches:
            loops = [bit+frozen_graph.path_to(target, start, edges, allowed)
                     for bit, target in edges[start].items() if target in allowed]
            assert len(loops) == 2 and loops[0][0] != loops[1][0]
            for word in loops:
                assert frozen_graph.walk(start, word, edges)[0] == start
            families.append(dict(start_id=start, start_suffix=states[start], A=loops[0], B=loops[1]))
    families.sort(key=lambda r: (len(r['A'])+len(r['B']), max(len(r['A']), len(r['B'])),
                                r['A'], r['B'], r['start_suffix']))
    selected = families[0] if families else None
    if selected:
        start = selected['start_id']
        for label in ('A', 'B'):
            selected[label+'_state_trace'] = frozen_graph.walk(start, selected[label], edges)[1]
        selected['family_formula'] = 'A B^k, k>=0, and all arbitrary concatenations of A and B'
        selected['family_checks'] = []
        for k in [0, 1, 2, 3, 4, 10, 100]:
            word = selected['A']+selected['B']*k
            assert frozen_graph.walk(start, word, edges)[0] == start
            assert not frozen_graph.hits(word, unique)
            primitive = frozen_graph.root(word)
            rho = frozen_graph.necklace(primitive)
            selected['family_checks'].append(dict(k=k, length=len(word), minimal_period=len(primitive),
                                                   canonical_rho=rho if k<=4 else None,
                                                   known_realized=rho in positives,
                                                   would_fire_diff420_if_realizable=420 % (2*len(primitive)) != 0))
    novel = []
    for family in families:
        for a, b in [(family['A'], family['B']), (family['B'], family['A'])]:
            for k in range(3):
                word = a+b*k
                rho = frozen_graph.necklace(frozen_graph.root(word))
                if rho not in positives:
                    assert not frozen_graph.hits(word, unique)
                    novel.append(dict(start_id=family['start_id'], start_suffix=family['start_suffix'],
                                      A=a, B=b, k=k, rho=rho, h=len(rho)))
                    break
    novel.sort(key=lambda r: (r['h'], r['rho'], len(r['A'])+len(r['B']), r['A'], r['B']))
    regression = {rho: not frozen_graph.hits(rho, unique) for rho in sorted(positives)}
    assert all(regression.values())
    return dict(evidence='C/R', scope='Exact necessary eventual language; no realizability conclusion',
                mechanism='Every actual tail avoids these certified factors; simple recurrent SCCs would force eventual periodicity.',
                kill_condition_fired=not any(row['branching_states'] for row in summaries),
                source_sha256=sources, max_required_burn_in_rho_samples=core['max_required_burn_in_rho_samples'],
                input_factor_records=len(factors), unique_factor_count=len(unique),
                minimal_factor_count=len(minimal), minimal_factors=minimal,
                input_factor_sources=[dict(word=w, source=s) for w,s in factors],
                redundant_factors=redundancy, automaton_states=len(states),
                automaton_edges=sum(map(len, edges)), recurrent_components=summaries,
                number_of_shortest_return_pairs=len(families), shortest_return_pair=selected,
                smallest_novel_among_shortest_return_candidates=novel[0] if novel else None,
                known_positive_regression=regression,
                independent_prefix_suffix_automaton_agrees=True, independent_tarjan_agrees=True,
                automaton=[dict(state=s, suffix=states[s], edges=edges[s]) for s in range(len(states))])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = build_result()
    path = HERE/'cumulative-factor-results.json'
    if args.write:
        assert not path.exists()
        path.write_text(json.dumps(result, indent=2)+'\n')
    else:
        assert result == json.loads(path.read_text())
    compact = {k:v for k,v in result.items() if k not in ('automaton', 'source_sha256', 'minimal_factors',
                                                        'input_factor_sources', 'redundant_factors')}
    compact['recurrent_components'] = [{k:v for k,v in row.items() if k != 'state_ids'}
                                       for row in result['recurrent_components']]
    print(json.dumps(compact, indent=2))


if __name__ == '__main__':
    main()
