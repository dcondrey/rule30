"""Exact spatial return languages of S at six specified microtimes.

This is not a search over temporal Markov extensions.  Each permitted
spatial word is computed from the actual Rule30 cone.  The finite graph
then characterizes all spatial tails that satisfy the return constraint.
"""
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cantor_branch_gate import FWD, FROZEN


def bits_value(bits):
    return sum(bit << i for i, bit in enumerate(bits))


def components(size, edges):
    graph = [[] for _ in range(size)]
    reverse = [[] for _ in range(size)]
    for a, b in edges:
        graph[a].append(b)
        reverse[b].append(a)
    seen, finish = set(), []
    def visit(v):
        seen.add(v)
        for w in graph[v]:
            if w not in seen:
                visit(w)
        finish.append(v)
    for v in range(size):
        if v not in seen:
            visit(v)
    seen, result = set(), []
    def collect(v, out):
        seen.add(v)
        out.add(v)
        for w in reverse[v]:
            if w not in seen:
                collect(w, out)
    for v in reversed(finish):
        if v not in seen:
            block = set()
            collect(v, block)
            result.append(block)
    # Independent transitive-closure check of every SCC equivalence.
    reach = [(1 << v) | sum(1 << w for w in set(graph[v])) for v in range(size)]
    for pivot in range(size):
        mask = 1 << pivot
        for v in range(size):
            if reach[v] & mask:
                reach[v] |= reach[pivot]
    for block in result:
        for v in block:
            assert block == {w for w in range(size) if (reach[v] >> w) & 1 and (reach[w] >> v) & 1}
    return graph, result


def record(t):
    low, high = (-t)//3, (t+2)//3
    width = high-low+1
    accepted, cells = [], 0
    for data in itertools.product((0, 1), repeat=width):
        row = [(data[x//3-low], 1-data[x//3-low], 0)[x % 3]
               for x in range(-t, t+3)]
        scalar = row[:]
        for _ in range(t):
            row = [FWD[30](*row[i:i+3]) for i in range(len(row)-2)]
            scalar = [scalar[i] ^ (scalar[i+1] | scalar[i+2]) for i in range(len(scalar)-2)]
            assert row == scalar
            cells += len(row)
        if row[2] == 0 and row[0] != row[1]:
            accepted.append(dict(data=''.join(map(str, data)),
                                 source=bits_value(data[:-1]), target=bits_value(data[1:]),
                                 output_data=row[0]))
    edges = [(item['source'], item['target']) for item in accepted]
    graph, sccs = components(1 << (width-1), edges)
    recurrent = []
    for block in sccs:
        internal = [(a, b) for a, b in edges if a in block and b in block]
        if len(block) == 1 and not internal:
            continue
        assert len(internal) == len(block)
        assert all(sum(a == v for a, b in internal) == 1 for v in block)
        start = min(block)
        q, cycle = start, []
        while not cycle or q != start:
            cycle.append(q)
            q = next(b for a, b in internal if a == q)
        assert set(cycle) == block
        recurrent.append(dict(vertices=cycle, edges=internal,
                              periodic_data=''.join(str(q & 1) for q in cycle)))
    return dict(microtime=t, data_window_width=width, input_block_offsets=[low, high],
                assignments=1 << width, allowed_window_count=len(accepted),
                allowed_windows=accepted, recurrent_components=recurrent,
                recurrent_vertices=sum(len(c['vertices']) for c in recurrent),
                recurrent_edges=sum(len(c['edges']) for c in recurrent),
                every_recurrent_component_is_a_simple_cycle=True,
                frozen_forward_cells=cells)


def main():
    records = [record(t) for t in range(2, 13, 2)]
    assert [r['allowed_window_count'] for r in records] == [4, 0, 14, 40, 104, 170]
    assert [r['recurrent_vertices'] for r in records] == [2, 0, 4, 4, 0, 0]
    rule90_languages = []
    for t in range(2, 13, 2):
        low, high = (-t)//3, (t+2)//3
        width = high-low+1
        edges = []
        for data in itertools.product((0, 1), repeat=width):
            row = [(data[x//3-low], 1-data[x//3-low], 0)[x % 3]
                   for x in range(-t, t+3)]
            for _ in range(t):
                row = [FWD[90](*row[i:i+3]) for i in range(len(row)-2)]
            if row[2] == 0 and row[0] != row[1]:
                edges.append((bits_value(data[:-1]), bits_value(data[1:])))
        _, blocks = components(1 << (width-1), edges)
        recurrent = [(len(block), sum(a in block and b in block for a, b in edges))
                     for block in blocks if any(a in block and b in block for a, b in edges)]
        assert recurrent == [(2, 2)]
        rule90_languages.append(dict(microtime=t, allowed_windows=len(edges),
                                     recurrent_vertices=2, recurrent_edges=2))
    sys.path.insert(0, str(HERE.parent/'ladder-rung2'))
    from controls import rule90_control
    controls = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    report = dict(evidence='C exact six return languages; U countability implication at each certified time',
                  source_blocks=['010', '100'], microtimes=list(range(2, 13, 2)),
                  records=records, frozen_ladder_sha256=FROZEN,
                  rule90_same_source_languages=rule90_languages,
                  unchanged_rule90_control=controls,
                  scope='No Cantor invariant return subset inside S at these six times. No claim for longer returns, other source languages, or R1.')
    report = json.loads(json.dumps(report))
    path = HERE/'cantor-return-languages.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps([{k: v for k, v in item.items() if k != 'allowed_windows'} for item in records], indent=2))


if __name__ == '__main__':
    main()
