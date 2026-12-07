"""Finite diagnostics for the broad run and its earlier gate source."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

import ijson
from direct_dfa_check import check_centre


def axis_order(model):
    order = [0]
    seen = {0}
    for q in order:
        for symbol in (0, 2):
            r = model['transitions'][q][symbol]
            if r not in seen:
                seen.add(r)
                order.append(r)
    return order


def run(args):
    counts, axis_sizes = Counter(), Counter()
    examples = []
    with gzip.open(args.source, 'rb') as stream:
        for index, candidate in enumerate(ijson.items(stream, 'candidate_models.item')):
            model, observation = candidate['model'], candidate['observation']
            counts['candidate_records_read'] += 1
            if args.mode == 'old':
                if not observation['aperiodic']:
                    counts['old_observation_failed'] += 1
                elif not check_centre(model)['valid']:
                    counts['old_centre_check_failed'] += 1
                else:
                    counts['old_gate_candidate'] += 1
                    order = axis_order(model)
                    canonical = order == list(range(len(order)))
                    counts['axis_names_already_canonical' if canonical else 'axis_renaming_changes_core'] += 1
                    axis_sizes[len(order)] += 1
                    if not canonical and len(examples) < 3:
                        examples.append(dict(source_candidate=index, axis_order=order,
                                             transitions=model['transitions']))
            else:
                assert observation['R1_countermodel_observation']
                order = observation['reachable_axis_states']
                states = {pair['left'] for pair in observation['endpoint_relation']['pairs']}
                centre_bits = set()
                for phase in range(model['period']):
                    for local in states:
                        q = order[local]
                        for bit in range(model['period'].bit_length()-2, -1, -1):
                            q = model['transitions'][q][2*((phase >> bit) & 1)]
                        centre_bits.add(model['outputs'][phase][0][q])
                assert centre_bits in ({0}, {0, 1})
                counts['eventually_zero_centre' if centre_bits == {0} else 'nonconstant_eventual_centre'] += 1
                axis_sizes[len(order)] += 1
                if centre_bits == {0} and len(examples) < 3:
                    examples.append(dict(source_candidate=index, onset_bound=observation['onset_bound'],
                                         centre_period_bound=observation['centre_period_bound'],
                                         transitions=model['transitions']))
            if index+1 == args.count:
                break
    assert counts['candidate_records_read'] == args.count
    report = dict(evidence='M finite candidate diagnostic, not a realization or class exclusion',
                  source=str(args.source), mode=args.mode, counts=dict(counts),
                  relevant_axis_size_histogram=dict(axis_sizes), examples=examples)
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'examples'}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--mode', choices=['old', 'general'], required=True)
    parser.add_argument('--count', type=int, required=True)
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args())
