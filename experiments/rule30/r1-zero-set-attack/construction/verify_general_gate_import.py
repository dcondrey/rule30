"""Mixed old-pool regression: import gates, discard centre/clock/observations."""
import json
from pathlib import Path
import tempfile

from direct_dfa_check import HERE, check_gates
from direct_dfa_observation import observe, add_observation_cut
from direct_dfa_lean_path_cegis import build_base, save_report
from direct_dfa_path_cegis import make_cut
from direct_dfa_general_observation import GeneralSynthesis
from direct_dfa_general_cadical import import_ordinary_gates


def run():
    source = json.loads((HERE / 'direct-dfa-rule90-control.json').read_text())['model']
    model = dict(period=4, spatial=14, transitions=source['transitions'],
                 outputs=[[source['outputs'][p % 2][0] for _ in range(14)] for p in range(4)],
                 clock=[0, 1, 0, 1])
    old = build_base(raw_output_prune=True)
    observed = observe(model)
    assert not observed['aperiodic']
    observation_cut = add_observation_cut(old, observed, model, 0, share_selectors=True)
    failed = check_gates(model, 30)
    assert not failed['valid']
    gate = make_cut(old, model, dict(kind='gate', **failed['failures'][0]), 0)
    centre = make_cut(old, model, dict(kind='centre', time=1), 0)
    assert any(abs(v) > 381 for v in centre['clause'])
    report = dict(states=5, period=4, spatial=14, rule=30,
                  candidate_count=1, path_cut_count=2, observation_cut_count=1,
                  candidate_models=[dict(model=model, observation=observed)],
                  counterexamples=[centre, gate],
                  observation_cuts=[dict(candidate=0, clauses=observation_cut, added_variables=0)],
                  refinement_order=[])
    fresh = GeneralSynthesis(5, 4, 14, 30)
    original = set(fresh.cnf.clauses)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'mixed-old-pool.json.gz'
        save_report(path, report)
        imported = import_ordinary_gates(fresh, path)
    assert imported['imported_gate_cuts'] == 1
    assert imported['ignored_centre_cuts'] == 1 and imported['ignored_observation_cuts'] == 1
    assert fresh.cnf.clauses == original | {tuple(gate['clause'])}
    assert all(abs(v) <= 381 for clause in fresh.cnf.clauses for v in clause)
    result = dict(evidence='C exact mixed-source semantic import', imported_gate_cuts=1,
                  centre_cuts_discarded=1, observation_cuts_discarded=1,
                  centre_cut_had_actual_legacy_clock_literal=True,
                  exact_final_clause_set_match=True, no_legacy_clock_literal_survives=True,
                  gate_failure=dict(time=gate['time'], space=gate['space']),
                  gate_clause=gate['clause'])
    (HERE / 'direct-dfa-general-gate-import-regression.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    run()
