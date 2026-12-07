"""Independent finite soundness checks for phase-sensitive observation guards.

No production synthesis is changed. The new condition is necessary for
aperiodicity; it is deliberately not claimed equivalent to the old cut
away from its old full-core guard. Saved old cuts therefore remain valid.
"""
from functools import lru_cache
import itertools
import json
import sys

from direct_dfa_check import HERE
from direct_dfa_observation import observe

sys.path.insert(0, str(HERE.parents[1] / 'r1-isolated-column'))
from msb_automatic_period_bound import mismatch


def proposed_guard(delta, result, active, period):
    axis = result['reachable_axis_states']
    entries = {(q, a) for q in axis for a in (0, 2)}
    low = period.bit_length()-1
    for phase in active:
        for pair in result['endpoint_relation']['pairs']:
            if pair['left'] == pair['right']:
                continue
            for q in (pair['left'], pair['right']):
                for bit in range(low-1, 0, -1):
                    q = delta[q][2*((phase >> bit) & 1)]
                entries.add((q, 2*(phase & 1)+1))
    return tuple((q, a, delta[q][a]) for q, a in sorted(entries))


@lru_cache(None)
def independent_aper(axis, labels):
    return not mismatch(axis, labels)['eventually_periodic']


def folded_label(delta, outputs, phase, period):
    answer = []
    for start in range(len(delta)):
        q = start
        for bit in range(period.bit_length()-2, -1, -1):
            q = delta[q][2*((phase >> bit) & 1)+int(bit == 0)]
        answer.append(outputs[q])
    return tuple(answer)


def run():
    states, period = 2, 2
    cores = []
    labelings = list(itertools.product((0, 1), repeat=period*(states+1)))
    for rest in itertools.product(range(states), repeat=4*states-1):
        flat = (0,)+rest
        delta = tuple(tuple(flat[4*q:4*q+4]) for q in range(states))
        model = dict(period=period, spatial=1, transitions=delta,
                     outputs=[[[0]*states] for _ in range(period)], clock=[0]*period)
        result = observe(model)
        axis = tuple((row[0], row[2]) for row in delta)
        aper = []
        active = []
        for bits in labelings:
            clock, outputs = bits[:period], [bits[period+p*states:period+(p+1)*states] for p in range(period)]
            eligible = tuple(p for p in range(period) if not clock[p] and len(set(outputs[p])) > 1)
            actual = any(not clock[p] and independent_aper(axis, folded_label(delta, outputs[p], p, period))
                         for p in range(period))
            from_pairs = any(not clock[e['phase']] and outputs[e['phase']][e['left']] != outputs[e['phase']][e['right']]
                             for e in result['folded_edges'])
            assert actual == from_pairs
            aper.append(actual)
            active.append(eligible)
        cores.append((delta, result, aper, active))
    checks = aper_preserved = self_rejected = strict_extra_exclusions = 0
    strict_example = None
    for delta, result, source_aper, source_active in cores:
        for mask in range(1 << period):
            active = tuple(p for p in range(period) if mask >> p & 1)
            guard = proposed_guard(delta, result, active, period)
            oldguard = tuple((q, a, delta[q][a]) for q in result['reachable_axis_states']
                             for a in ((0, 2) if result['all_diagonal'] else range(4)))
            for changed, changed_result, changed_aper, changed_active in cores:
                if not all(changed[q][a] == v for q, a, v in guard):
                    continue
                oldguard_holds = all(changed[q][a] == v for q, a, v in oldguard)
                for j, bits in enumerate(labelings):
                    clock = bits[:period]
                    outputs = [bits[period+p*states:period+(p+1)*states] for p in range(period)]
                    permitted = any(p not in active for p in changed_active[j]) or any(
                        e['phase'] in active and not clock[e['phase']] and
                        outputs[e['phase']][e['left']] != outputs[e['phase']][e['right']]
                        for e in result['folded_edges'])
                    assert not changed_aper[j] or permitted
                    checks += 1
                    aper_preserved += changed_aper[j]
                    if changed == delta and not source_aper[j] and source_active[j] == active:
                        assert not permitted
                        self_rejected += 1
                    if not permitted and not oldguard_holds:
                        strict_extra_exclusions += 1
                        if (strict_example is None and active and any(clock)
                                and changed_active[j] == active and not source_aper[j]):
                            strict_example = dict(reference_delta=delta, changed_delta=changed,
                                                  active_phases=active, clock=clock, output=outputs,
                                                  old_guard=oldguard, reduced_guard=guard,
                                                  old_cut_disabled=True, reduced_cut_rejects=True,
                                                  actual_aperiodic=changed_aper[j])
    report = dict(evidence='C finite exhaustive cross-check; uniform implication requires the accompanying proof',
                  states=states, period=period, padded_cores=len(cores),
                  output_clock_labelings_per_core=len(labelings),
                  independently_classified_parameter_models=len(cores)*len(labelings),
                  reference_active_sets=1 << period,
                  guard_preserving_changed_core_label_checks=checks,
                  aperiodic_changed_models_preserved=aper_preserved,
                  actual_failed_source_models_rejected=self_rejected,
                  additional_exclusions_outside_old_guard=strict_extra_exclusions,
                  distinct_independent_MSB_classifier_calls=independent_aper.cache_info().currsize,
                  strict_extra_exclusion_example=strict_example)
    (HERE / 'direct-dfa-phase-sensitive-observation-regression.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
