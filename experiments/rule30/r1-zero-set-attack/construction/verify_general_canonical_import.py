"""Small exact conjugacy/import regression, including a mixed legacy pool."""
import itertools
import json
from pathlib import Path
import tempfile

from direct_dfa_check import HERE, check_gates, value
from direct_dfa_general_observation import GeneralSynthesis
from direct_dfa_general_resume import (checked_rename, import_original_and_collect_conjugates,
                                       import_broad_checkpoint)
from direct_dfa_lean_path_cegis import build_base, save_report
from direct_dfa_path_cegis import make_cut


def permute(model, order):
    inverse = {old:new for new,old in enumerate(order)}
    return dict(model,
                transitions=[[inverse[target] for target in model['transitions'][old]] for old in order],
                outputs=[[[word[old] for old in order] for word in row] for row in model['outputs']])


def run():
    source = json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    control = dict(period=4, spatial=14, transitions=source['transitions'],
                   outputs=[[source['outputs'][p%2][0] for _ in range(14)] for p in range(4)],
                   clock=[0,1,0,1])
    failure = dict(kind='gate', **check_gates(control, 30)['failures'][0])
    old = build_base(raw_output_prune=True)
    candidates, cuts = [], []
    scalar_checks = 0
    for remaining in itertools.permutations(range(1,5)):
        model = permute(control, (0,)+remaining)
        renamed, order = checked_rename(model)
        for t in range(32):
            for x in range(32):
                assert value(model,t,x) == value(renamed,t,x) == value(control,t,x)
                scalar_checks += 1
        candidates.append(dict(model=model))
        cuts.append(make_cut(old, model, failure, len(candidates)-1))
    cuts.insert(0, make_cut(old, candidates[0]['model'], dict(kind='centre',time=1), 0))
    assert any(abs(v)>381 for v in cuts[0]['clause'])
    old_report = dict(states=5,period=4,spatial=14,rule=30,candidate_count=24,
                      path_cut_count=25,observation_cut_count=1,
                      candidate_models=candidates,counterexamples=cuts,observation_cuts=[{'discard':True}])
    synth = GeneralSynthesis(5,4,14,30)
    initial = set(synth.cnf.clauses)
    with tempfile.TemporaryDirectory() as directory:
        legacy = Path(directory)/'legacy.json.gz'
        checkpoint = Path(directory)/'broad.json.gz'
        save_report(legacy, old_report)
        canonical, imported = import_original_and_collect_conjugates(synth, legacy)
        assert imported['imported_gate_records']==24 and imported['ignored_centre_records']==1
        assert imported['ignored_observation_records']==1
        assert synth.cnf.clauses == initial | {tuple(c['clause']) for c in cuts[1:]}
        model, order = checked_rename(candidates[0]['model'])
        broad_cut = make_cut(synth, model, failure, 0)
        expected = synth.cnf.clauses | {tuple(broad_cut['clause'])}
        save_report(checkpoint, dict(states=5,period=4,spatial=14,rule=30,sat=None,
                    arbitrary_eventual_centre_period=True,candidate_count=1,path_cut_count=1,
                    semantic_gate_import=dict(source_raw_sha256=imported['source_raw_sha256']),
                    clauses=len(expected),candidate_models=[dict(model=model)],counterexamples=[broad_cut]))
        broad = import_broad_checkpoint(synth, checkpoint, imported['source_raw_sha256'])
        assert synth.cnf.clauses == expected
        genuinely_new = canonical-synth.cnf.clauses
        assert tuple(broad_cut['clause']) not in genuinely_new
        assert all(abs(v)<=381 for clause in canonical for v in clause)
    report = dict(evidence='C exact conjugacy and mixed-pool regression',
                  root_preserving_permutations=24,scalar_coordinate_checks=scalar_checks,
                  transition_conjugacy_entries=24*20,output_conjugacy_entries=24*280,
                  original_gate_records=24,discarded_legacy_centre_records=1,
                  discarded_legacy_observation_records=1,
                  distinct_canonical_clauses=len(canonical),
                  fresh_canonical_clauses_after_entire_broad_pool=len(genuinely_new),
                  both_source_provenances_verified=True,
                  complete_earlier_clause_set_reconstructed=True,
                  every_same_coordinate_path_conjugacy_checked=True)
    (HERE/'direct-dfa-general-canonical-import-regression.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    run()
