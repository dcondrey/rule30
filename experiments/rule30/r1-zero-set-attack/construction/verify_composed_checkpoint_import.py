"""Small exact JSON round-trip checks for old and composed refinements."""
import json
import tempfile
from pathlib import Path

from direct_dfa_check import HERE
from direct_dfa_observation import add_observation_cut, observe
from direct_dfa_composed_observation import add_composed_base, add_composed_cut
from direct_dfa_composed_cadical import import_checkpoint, read_streamed_report
from direct_dfa_lean_path_cegis import build_base
from direct_dfa_path_cegis import make_cut


def run():
    control = json.loads((HERE / 'direct-dfa-rule90-control.json').read_text())['model']
    model = dict(period=4, spatial=14, transitions=control['transitions'],
                 outputs=[[[0]*5 for _ in range(14)] for _ in range(4)], clock=[0, 1, 0, 1])
    observation = observe(model)
    assert not observation['aperiodic']
    old = build_base(raw_output_prune=True)
    clauses = add_observation_cut(old, observation, model, 0, share_selectors=True)
    path = make_cut(old, model, dict(kind='centre', time=1), 0)
    old.cnf.add(*path['clause'])
    record = dict(states=5, period=4, spatial=14, rule=30,
                  shared_observation_selectors=True, raw_output_nonconstant_prune=True,
                  candidate_models=[dict(model=model, observation=observation)],
                  counterexamples=[path], observation_cuts=[dict(candidate=0, clauses=clauses, added_variables=0)],
                  refinement_order=[dict(kind='observation', index=0), dict(kind='path', index=0)])
    record = json.loads(json.dumps(record))
    rebuilt = build_base(raw_output_prune=True)
    composition_base = add_composed_base(rebuilt)
    candidates, paths, observations, composed, order = import_checkpoint(rebuilt, record)
    assert not composed
    assert all(rebuilt.cnf.variables[k] == v for k, v in old.cnf.variables.items())
    assert rebuilt.cnf.clauses == old.cnf.clauses | set(composition_base)
    composed.append(dict(candidate=0, **add_composed_cut(rebuilt, model, observation)))
    order.append(dict(kind='composed', index=0))
    future = dict(**record)
    future.update(composed_observation_cuts=composed, refinement_order=order)
    future = json.loads(json.dumps(future))
    future.update(seconds=0.125, caps=dict(seconds=180.0))
    future['candidate_models'][0]['seconds'] = 0.375
    future['arbitrary_precision_test'] = 1 << 200
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'synthetic-checkpoint.json'
        path.write_text(json.dumps(future))
        assert read_streamed_report(path) == future
    again = build_base(raw_output_prune=True)
    add_composed_base(again)
    imported = import_checkpoint(again, future)
    assert again.cnf.variables == rebuilt.cnf.variables
    assert again.cnf.clauses == rebuilt.cnf.clauses
    assert len(imported[3]) == 1
    diagonal = dict(period=4, spatial=14, transitions=[[0]*4 for _ in range(5)],
                    outputs=[[[0]*5 for _ in range(14)] for _ in range(4)], clock=[0, 1, 0, 1])
    diagonal_observation = observe(diagonal)
    assert diagonal_observation['all_diagonal']
    duplicate = build_base(raw_output_prune=True)
    add_composed_base(duplicate)
    old_diagonal = add_observation_cut(duplicate, diagonal_observation, diagonal, 0, share_selectors=True)
    assert old_diagonal
    duplicate_record = add_composed_cut(duplicate, diagonal, diagonal_observation)
    assert duplicate_record['clauses'] == []
    report = dict(evidence='C', old_checkpoint_JSON_round_trip=True,
                  composed_checkpoint_JSON_round_trip=True,
                  streamed_loader_exact_including_201_bit_integer=True,
                  duplicate_old_all_diagonal_clause_adds_zero_fresh_clauses=True,
                  old_variable_IDs_preserved=len(old.cnf.variables),
                  new_variables=len(again.cnf.variables), clauses=len(again.cnf.clauses),
                  exact_clause_set_equality=True)
    (HERE / 'direct-dfa-composed-checkpoint-import-regression.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
