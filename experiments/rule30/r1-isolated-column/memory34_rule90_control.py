"""Frozen truth-table and unchanged Rule90 controls for the memory barrier."""
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ladder=HERE.parent/'ladder'/'ladder.py'
digest=hashlib.sha256(ladder.read_bytes()).hexdigest()
assert digest=='589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
sys.path.insert(0,str(ladder.parent))
from ladder import FWD
sys.path.insert(0,str(HERE.parent/'ladder-rung2'))
from controls import rule90_control

counts={}
for memory in(3,4):
    for rule in(30,90):
        count=0
        for phase in(0,1):
            for bits in itertools.product((0,1),repeat=memory+1):
                if all(any(FWD[rule]((phase+i)%2,bits[i],d)==bits[i+1] for d in(0,1))
                       for i in range(memory)):
                    count+=1
        counts[f'm{memory}_rule{rule}']=count
assert counts=={'m3_rule30':14,'m3_rule90':32,'m4_rule30':22,'m4_rule90':64}
control=rule90_control(6)
assert all(r['L90_bijective'] and r['torus_ok'] for r in control)
report=dict(evidence='U+C',frozen_ladder_sha256=digest,legal_observed_edges=counts,
            rule90_extension='For arbitrary temporal pair(L,M), choose N_t=L_t XOR M_(t+1); the full graph extends right exactly.',
            unchanged_rule90_control=control)
(HERE/'memory34-rule90-control.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
