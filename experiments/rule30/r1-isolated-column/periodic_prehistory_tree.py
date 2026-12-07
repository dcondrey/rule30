"""Bounded exact periodic-prehistory diagnostic for the c=01 halfline.

Rows here begin at spatial cell 1.  Inverse rows are complete right-halfline
preimages, not preimages of a truncated cone.  The finite four-state
backward-map argument makes their enumeration exact at every visited node.
"""
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from clock40_preimage_collision import all_full_line_preimages, FWD, LADDER


def primitive(word):
    word = tuple(word)
    return next(word[:d] for d in range(1, len(word)+1)
                if len(word) % d == 0 and word[:d]*(len(word)//d) == word)


def inverse(word, boundary):
    # The imported routine indexes full periodic rows from cell 0.
    target = list(word[-1:]+word[:-1])
    mapping, records = all_full_line_preimages(target)
    result = []
    for record in records:
        if record['c'] != boundary:
            continue
        full = record['row']
        source = primitive(full[1:]+full[:1])
        count = 2*len(full)
        padded = [boundary]+[source[i % len(source)] for i in range(count+1)]
        actual = [FWD[30](*padded[i:i+3]) for i in range(count)]
        assert actual == [word[i % len(word)] for i in range(count)]
        result.append((source, count))
    assert len(result) <= 2 and len({row for row, _ in result}) == len(result)
    return mapping, sorted(result)


def main():
    limits = dict(depth=12, seconds=60, total_period=1000000)
    started = time.monotonic()
    # Histories are listed from the earliest available zero phase to time -1.
    nodes = [dict(id=0, depth=0, word='0', period=1, zero_history='')]
    current = [0]
    levels = [dict(depth=0, rows=1, period_sum=1, distinct_zero_histories=1)]
    edges, inverse_maps = [], []
    forward_cells = 0
    reason = 'depth cap reached'
    for depth in range(1, limits['depth']+1):
        if time.monotonic()-started >= limits['seconds']:
            reason = 'time cap reached'
            break
        boundary = depth % 2  # times -1,-2,... have prescribed bits 1,0,...
        following = []
        for parent in current:
            node = nodes[parent]
            mapping, preimages = inverse(tuple(map(int, node['word'])), boundary)
            inverse_maps.append(dict(parent=parent, boundary=boundary, map=mapping,
                                     preimage_count=len(preimages)))
            for row, checks in preimages:
                forward_cells += checks
                word = ''.join(map(str, row))
                history = (str(row[0]) if boundary == 0 else '')+node['zero_history']
                identifier = len(nodes)
                nodes.append(dict(id=identifier, depth=depth, word=word,
                                  period=len(row), zero_history=history))
                edges.append(dict(parent=parent, child=identifier, boundary=boundary,
                                  neighbour=row[0]))
                following.append(identifier)
        assert len({nodes[i]['word'] for i in following}) == len(following)
        period_sum = sum(nodes[i]['period'] for i in following)
        levels.append(dict(depth=depth, rows=len(following), period_sum=period_sum,
                           distinct_zero_histories=len({nodes[i]['zero_history'] for i in following})))
        current = following
        if not current:
            reason = 'prehistory tree extinct'
            break
        if period_sum > limits['total_period']:
            reason = 'total period cap reached'
            break
    sys.path.insert(0, str(HERE.parent/'ladder-rung2'))
    from controls import rule90_control
    control = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in control)
    report = dict(evidence='M bounded tree shape; C exact preimages at visited nodes',
                  centre='01', target_right_row='0', target_phase=0, limits=limits,
                  stop_reason=reason, levels=levels, nodes=nodes, edges=edges,
                  inverse_maps=inverse_maps, frozen_forward_cells=forward_cells,
                  unchanged_rule90_control=control,
                  scope='Depth 12 only; no surviving infinite branch or all-length branching bound established.')
    path = HERE/'periodic-prehistory-tree.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(levels=levels, stop_reason=reason, frozen_forward_cells=forward_cells), indent=2))


if __name__ == '__main__':
    main()
