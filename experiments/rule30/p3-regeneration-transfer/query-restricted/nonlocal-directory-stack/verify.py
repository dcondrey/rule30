"""Isolated pre-init directory/stack transport; no recursive consumer."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path('/Volumes/A/researchpapers/13-rule30')
HERE = ROOT / 'experiments/rule30/p3-regeneration-transfer/query-restricted/nonlocal-directory-stack'
BASE = HERE.parent
Key = tuple[str, int, int, int]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def step(row: set[int], rule: int) -> set[int]:
    if not row:
        return set()
    return {j for j in range(min(row) - 1, max(row) + 2)
            if (rule >> (4 * int(j - 1 in row) + 2 * int(j in row)
                         + int(j + 1 in row))) & 1}


def source_rows(end: int) -> list[set[int]]:
    rows = [{0}]
    for _ in range(end):
        rows.append(step(rows[-1], 30))
    return rows


def xor_keys(keys: list[Key]) -> set[Key]:
    result: set[Key] = set()
    for key in keys:
        result.symmetric_difference_update((key,))
    return result


def source_fact(key: Key) -> int | None:
    kind, a, m, j = key
    if kind == 'C' and abs(j) >= a:
        return int(abs(j) == a)
    if kind == 'D' and (m == 0 or j <= -(a + m) or j >= a + m - 1):
        return 0
    return None


def cold_stack(n: int, a: int, m: int) -> tuple[list[dict], dict[Key, int], dict]:
    assert n > 0 and n & (n - 1) == 0
    assert m > 1 and m & (m - 1) == 0
    assert n // 2 <= a and a + 2 * m <= n and a % (2 * m) == 0
    root = ('C', n, 0, 0)
    root_children = [('C', 0, 0, -n), ('C', 0, 0, 0),
                     ('C', 0, 0, n), ('D', 0, n, 0)]
    frames = [{'parent': root, 'children': root_children, 'next': root_children[-1]}]
    start, width = 0, n
    while True:
        parent = ('D', start, width, 0)
        half = width // 2
        children = [('D', start, half, -half), ('D', start, half, 0),
                    ('D', start, half, half), ('D', start + half, half, 0)]
        assert half >= m, 'This gate must not initialize a product leaf'
        if (start, width) == (a, 2 * m):
            frames.append({'parent': parent, 'children': children, 'next': None})
            break
        if a >= start + half:
            selected = children[3]
            start += half
        else:
            selected = children[1]
        frames.append({'parent': parent, 'children': children, 'next': selected})
        width = half
    keys = {tuple(f['parent']) for f in frames}
    keys.update(tuple(k) for f in frames for k in f['children'])
    directory = {key: value for key in sorted(keys)
                 if (value := source_fact(key)) is not None}
    metrics = {'input_bits': n.bit_length(), 'stack_frames_created': len(frames),
               'child_descriptors_created': sum(len(f['children']) for f in frames),
               'unique_descriptor_keys': len(keys), 'source_directory_writes': len(directory),
               'product_leaves_initialized': 0, 'recursive_consumer_calls': 0,
               'reference_values_in_directory': 0}
    return frames, directory, metrics


def reduce_target(equations: list[tuple[set[Key], int]], target: set[Key]) -> dict:
    basis: dict[Key, tuple[set[Key], int]] = {}
    xors = 0
    for support, bit in equations:
        support = set(support)
        while support:
            pivot = max(support)
            if pivot not in basis:
                basis[pivot] = support, bit
                break
            other, value = basis[pivot]
            support.symmetric_difference_update(other)
            bit ^= value
            xors += 1
        else:
            assert bit == 0, 'Inconsistent completed directory / stack equations'
    support, bit = set(target), 0
    while support and max(support) in basis:
        other, value = basis[max(support)]
        support.symmetric_difference_update(other)
        bit ^= value
        xors += 1
    return {'status': 'DETERMINED' if not support else 'UNRESOLVED',
            'outer_xor': bit if not support else None, 'rank': len(basis),
            'residual_keys': sorted(support), 'basis_xor_operations': xors}


def transport(frames: list[dict], directory: dict[Key, int], a: int, m: int) -> dict:
    wanted = [('R', a, m, 0), ('D', a, 2 * m, 0),
              ('D', a, m, -m), ('D', a, m, m),
              ('D', a, m, 0), ('D', a + m, m, 0)]
    reads = [{'key': key, 'value': directory.get(key),
              'status': 'HIT' if key in directory else 'MISS'} for key in wanted]
    equations = [(xor_keys([tuple(f['parent']), *map(tuple, f['children'])]), 0)
                 for f in frames]
    equations.extend(({key}, value) for key, value in sorted(directory.items()))
    outer = {('D', a, m, -m), ('D', a, m, m)}
    result = reduce_target(equations, outer)
    if wanted[0] in directory:
        result['status'] = 'DETERMINED'
        result['outer_xor'] = directory[wanted[0]]
    return {**result, 'directory_reads': reads,
            'completed_directory_entries_scanned': len(directory),
            'stack_frames_scanned': len(frames), 'equations_read': len(equations)}


def reference_context(rows: list[set[int]], a: int, m: int) -> dict:
    linear = rows[a]
    for _ in range(m):
        linear = step(linear, 150)
    shifted = {j - m for j in rows[a]} ^ rows[a] ^ {j + m for j in rows[a]}
    assert linear == shifted
    e, u, v = [int(j in rows[a + m]) ^ int(j in linear) for j in (0, -m, m)]
    parent_linear = linear
    for _ in range(m):
        parent_linear = step(parent_linear, 150)
    assert parent_linear == ({j - 2 * m for j in rows[a]} ^ rows[a]
                             ^ {j + 2 * m for j in rows[a]})
    late_linear = rows[a + m]
    for _ in range(m):
        late_linear = step(late_linear, 150)
    late = int(0 in rows[a + 2 * m]) ^ int(0 in late_linear)
    parent = int(0 in rows[a + 2 * m]) ^ int(0 in parent_linear)
    assert parent == e ^ u ^ v ^ late
    return {'E': e, 'U': u, 'V': v, 'Q': u * v, 'required_outer_xor': u ^ v,
            'late_correction': late, 'parent_defect': parent,
            'linear_parent_center': int(0 in parent_linear),
            'physical_center': int(0 in rows[a + 2 * m]),
            'center_if_unresolved_outer_is_erased': int(0 in parent_linear) ^ e ^ late,
            'complete_original_rule_rows': {str(t): sorted(rows[t]) for t in (a, a + m, a + 2 * m)},
            'rule150_shadow_rows': {'early': sorted(linear), 'parent': sorted(parent_linear),
                                    'late': sorted(late_linear)}}


def actual_value(rows: list[set[int]], key: Key) -> int:
    kind, a, m, j = key
    if kind == 'C':
        return int(j in rows[a])
    assert kind == 'D' and m > 0 and m & (m - 1) == 0
    return (int(j in rows[a + m]) ^ int(j - m in rows[a])
            ^ int(j in rows[a]) ^ int(j + m in rows[a]))


def ambiguity(frames: list[dict], directory: dict[Key, int], rows: list[set[int]],
              a: int, m: int, context: dict) -> dict:
    keys = {tuple(f['parent']) for f in frames}
    keys.update(tuple(k) for f in frames for k in f['children'])
    actual = {k: actual_value(rows, k) for k in keys}
    assert all(actual[k] == v for k, v in directory.items())
    outer_to_flip = ('D', a, m, -m if context['V'] == 0 else m)
    delta = {tuple(f['parent']) for f in frames} | {outer_to_flip}
    assert not delta.intersection(directory)
    alternate = {k: v ^ int(k in delta) for k, v in actual.items()}
    for f in frames:
        support = xor_keys([tuple(f['parent']), *map(tuple, f['children'])])
        assert sum(actual[k] for k in support) % 2 == 0
        assert len(support & delta) % 2 == 0
        assert sum(alternate[k] for k in support) % 2 == 0
    e, u, v, late = (('D', a, m, 0), ('D', a, m, -m),
                     ('D', a, m, m), ('D', a + m, m, 0))
    assert alternate[e] == actual[e] == context['E']
    assert alternate[late] == actual[late] == context['late_correction']
    assert alternate[u] * alternate[v] == actual[u] * actual[v] == context['Q']
    assert alternate[u] ^ alternate[v] != actual[u] ^ actual[v]
    equations = [(xor_keys([tuple(f['parent']), *map(tuple, f['children'])]), 0)
                 for f in frames]
    equations.extend(({key}, value) for key, value in directory.items())
    equations.extend(({key}, actual[key]) for key in (e, late))
    generous = reduce_target(equations, {u, v})
    assert generous['status'] == 'UNRESOLVED'
    return {'null_vector_changed_keys': sorted(delta),
            'completed_entries_fixed': True, 'all_stack_equations_fixed': True,
            'E_Q_and_late_fixed': True, 'actual_outer_xor': actual[u] ^ actual[v],
            'algebraic_completion_outer_xor': alternate[u] ^ alternate[v],
            'even_with_E_and_late_granted': generous,
            'actual_assignments': [{'key': k, 'value': actual[k]} for k in sorted(actual)],
            'scope': 'The alternate is an algebraic completion of the read interface, not a second singleton orbit'}


def protected_check() -> dict:
    baseline = json.loads((BASE / 'scale-dependent-five-state/protected_input.json').read_text())
    protected = {name: digest(ROOT / name) for name in baseline['protected_sha256']}
    assert protected == baseline['protected_sha256'] and len(protected) == 41
    d1 = digest(ROOT / 'docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md')
    assert d1 == baseline['canonical_D1_sha256']
    return {'protected_file_count': 41, 'protected_sha256': protected, 'canonical_D1_sha256': d1}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--first-only', action='store_true')
    parser.add_argument('--requested-control-only', action='store_true')
    args = parser.parse_args()
    assert args.first_only ^ args.requested_control_only, 'Select exactly one isolated directory/stack test'
    protection = protected_check()
    kills = [BASE / d / 'blocking_witnesses.json'
             for d in ('four-state-deferred-product', 'scale-dependent-five-state')]
    previous = [json.loads(p.read_text()) for p in kills]
    assert previous[0]['status'] == 'KILL' and previous[1]['attempt_status'] == 'KILL'
    spec_hash = digest(HERE / 'first_transport_spec.md')
    if args.first_only:
        a, m, name = 704, 32, 'first_child_verification.json'
    else:
        first = json.loads((HERE / 'first_child_verification.json').read_text())
        assert first['attempt_status'] == 'KILL' and first['spec_sha256'] == spec_hash
        a, m, name = 512, 16, 'requested_control_verification.json'
    frames, directory, metrics = cold_stack(1024, a, m)
    result = transport(frames, directory, a, m)
    assert result['status'] == 'UNRESOLVED', 'A determined first child needs a separate continuation; no constructor is implemented'
    kill_text = f'''B) KILL — NONLOCAL completed-directory / suspended-stack linear closure\n\nThe isolated cold directory/stack gate fails at n=1024,a={a},m={m},j=0,\nbefore any product leaf. It cannot determine U XOR V from the completed\ndirectory and every suspended ancestor equation. Backtrack immediately:\nno recursive consumer, missing-as-zero rule, or lookup exception is added.\n\nFull original-singleton and independent Rule150 witness certification is\nbeing completed in this same invocation. The frozen specification is\nfirst_transport_spec.md. This is a KILL of this preregistered linear reuse\nroute on the pending-first cold schedule, not all nonlocal consumers.\n'''
    if args.first_only:
        (HERE / 'attempt.md').write_text(kill_text)
        Path('/tmp/p3_attempt.md').write_text(kill_text)
    rows = source_rows(1024)
    context = reference_context(rows, a, m)
    assert context['required_outer_xor'] == 1 and context['physical_center'] == 0
    certificate = ambiguity(frames, directory, rows, a, m, context)
    report = {'status': 'PASS', 'attempt_status': 'KILL', 'perspective': 3,
              'scope': 'First uncertain directory/stack closure alone; no recursive consumer or universal impossibility',
              'root_clock': 1024, 'start': a, 'width': m, 'site': 0,
              'selected_clock': a + 2 * m, 'spec_sha256': spec_hash,
              'verifier_sha256': digest(Path(__file__)),
              'previous_kill_sha256': {str(p.relative_to(ROOT)): digest(p) for p in kills},
              'transport': result, 'cold_stack': frames,
              'completed_directory': [{'key': k, 'value': v} for k, v in sorted(directory.items())],
              'metrics': metrics, 'actual_singleton_context': context,
              'ambiguity_certificate': certificate,
              'immediate_backtrack': True, 'protected': protection}
    (HERE / name).write_text(json.dumps(report, indent=2) + '\n')
    if args.first_only:
        kill_text += f'''\nCertified actual context: (E,U,V,Q)=({context['E']},{context['U']},{context['V']},{context['Q']}),\nrequired outer XOR={context['required_outer_xor']}, late={context['late_correction']},\nparent defect={context['parent_defect']}, linear parent center={context['linear_parent_center']}.\nThe selected center at {a + 2 * m} is {context['physical_center']}; erasing the\nunresolved outer correction would give {context['center_if_unresolved_outer_is_erased']}.\nThe transport returns UNRESOLVED, not that wrong guessed bit.\n\nThe R({a},{m},0) read and D({a},{2 * m},0) read both MISS. The parent is\na suspended frame, not a completed entry. Both outer entries also MISS.\nAll {len(directory)} completed entries are explicit source facts. All\n{len(frames)} stack relations are read, including exact starts/sites.\nThe certificate lists a null vector that fixes every completed value,\nevery stack relation, E, Q, and late, but changes R from 1 to 0. Even\ngranting exact E and late does not resolve R. The actual assignment is\nindependently checked on the singleton; the second algebraic completion\nis not another actual orbit and gives no general P3 lower bound.\n\nCost: {metrics['child_descriptors_created']} growing child keys and\n{len(frames)} stack frames were created, six targeted directory reads\nplus the full directory/stack scan were charged, metadata width is\nO(log n), and zero product leaves were initialized. This small gate\ndoes not furnish a working dyadic consumer. Initializing missing\ncorrections is the unpassed step; no fewer-than-n/2 or total o(n) claim\nis made. The general elimination, copying, directory, stack, arithmetic\nand readout charges are in the frozen specification. Existing four-\nand five-state kills were read for certification only and not rerun.\n\nDurable certificate: {HERE / name}\nReproduce: uv run --offline --no-project python {HERE / 'verify.py'} --first-only\n'''
        (HERE / 'attempt.md').write_text(kill_text)
        Path('/tmp/p3_attempt.md').write_text(kill_text)
        (HERE / 'blocking_witnesses.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'attempt_status': 'KILL', 'start': a, 'width': m,
                      'selected_clock': a + 2 * m, 'transport': result['status'],
                      'required_outer_xor': context['required_outer_xor'],
                      'physical_center': context['physical_center'],
                      'initialized_product_leaves': 0, 'immediate_backtrack': True}, indent=2))


if __name__ == '__main__':
    main()
