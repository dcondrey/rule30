"""Check the complete five-state certificate; do not replay Rule 30 censuses."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path


BASE = Path(__file__).resolve().parent


def verify(cert: dict) -> dict:
    assert cert['schema'] == 'rule30-primitive-lag-reset-v1'
    assert cert['forbidden_words'] == ['11', '00000']
    # Construct legal next symbols independently from the run lengths.
    expected = set()
    for run in range(5):
        for bit in (0, 1):
            if bit == 1 and run > 0:
                expected.add((run, 0))
            if bit == 0 and run < 4:
                expected.add((run, run + 1))
    edges = [tuple(e) for e in cert['edges']]
    assert len(edges) == len(set(edges)) and set(edges) == expected
    flip = lambda a, b: int((a == 0) != (b == 0))
    weight, charge = cert['flip_weight'], cert['step_charge']
    assert (weight, charge) == (5, 2)
    h = cert['potential']
    assert len(h) == 5 and all(isinstance(v, int) for v in h)
    for a, b in edges:
        assert weight * flip(a, b) - charge >= h[b] - h[a]
    assert max(h) - min(h) == 6

    # Following a flip, enumerate every path through non-flip edges until
    # the next flip. A repeated state would invalidate a uniform gap bound.
    gaps = set()
    def walk(state: int, elapsed: int, visited: frozenset) -> None:
        assert state not in visited
        for a, b in edges:
            if a != state:
                continue
            if flip(a, b):
                gaps.add(elapsed + 1)
            else:
                walk(b, elapsed + 1, visited | {state})
    for a, b in edges:
        if flip(a, b):
            walk(b, 0, frozenset())
    assert gaps == {1, 2, 3, 4}
    assert max(gaps) == cert['max_flip_gap_samples']
    assert 2 * max(gaps) == cert['max_reset_ordinary_steps']

    cycle = cert['sharp_cycle']
    assert cycle[0] == cycle[-1]
    assert len(cycle) == 6
    pairs = list(zip(cycle, cycle[1:]))
    assert all(edge in expected for edge in pairs)
    assert sum(flip(a, b) for a, b in pairs) == 2
    assert all(weight * flip(a,b)-charge == h[b]-h[a] for a,b in pairs)
    return dict(edges_checked=len(edges), sample_gaps=sorted(gaps),
                ordinary_resets=[2*g for g in sorted(gaps)],
                weighted_potential_verified=True, sharp_cycle_verified=True)


def main() -> None:
    path = BASE / 'primitive_lag_reset_certificate.json'
    cert = json.loads(path.read_text())
    result = verify(cert)
    bad = copy.deepcopy(cert)
    bad['potential'][1] += 1
    rejected = False
    try:
        verify(bad)
    except AssertionError:
        rejected = True
    assert rejected
    result.update(verified=True, corrupt_potential_rejected=rejected,
                  certificate_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  scope='Complete abstract run-graph check; imported Rule 30 theorems not rerun')
    (BASE / 'primitive_lag_reset_verification.json').write_text(
        json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
