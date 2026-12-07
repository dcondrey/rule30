"""Complete short-code grammar obstruction for the two specified19-bit words."""
import hashlib
import json
from pathlib import Path

from coded_nineteen_cones import HERE,CODES,certify,numeric_rho
from fibonacci_gap_cones import query
from controls import rule90_control


def main():
    source=HERE/'coded-nineteen-cones.json';original=json.loads(source.read_text())
    certificates={item['code']:item for item in original['certificates']}
    forbidden=[];allowed=[];controls=[]
    for record in original['records']:
        if len(record['code'])!=3:continue
        if record['sat']:
            allowed.append(record['code']);continue
        code=record['code'];forbidden.append(code)
        if code not in certificates:certificates[code]=dict(code=code,**certify(code,record['word']))
        control=query('01',record['word'],90,60)
        assert control['sat']
        seed=sum(int(b)<<i for i,b in enumerate(control['initial_right_row']))
        assert numeric_rho(seed,len(record['word']),False)==record['word']
        controls.append(dict(code=code,**control,frozen_numeric_rho90_verified=True))
    assert sorted(allowed)==['AAB','BAB']
    edges=[(word[:2],word[1:]) for word in allowed]
    assert edges==[('AA','AB'),('BA','AB')]
    assert not any(a==b or b==c for a,b in edges for c,d in edges)
    project=rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in project)
    result=dict(evidence='C six frozen-cone DRUPs; U acyclic grammar excludes every infinite concatenation',
                codes=CODES,source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                allowed_triples=allowed,forbidden_triples=forbidden,graph_edges=edges,
                longest_graph_path_edges=1,max_possible_consecutive_codes=3,
                certificates=list(certificates.values()),rule90_same_words=controls,
                unchanged_rule90_control=project,
                scope='These two exact19-sample codes admit no infinite concatenation. Other codes, proper temporal quotients andR1remainopen.')
    (HERE/'coded-nineteen-grammar.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(allowed_triples=allowed,forbidden_triples=forbidden,
                          shortest_prefixes={code:certificate['shortest_prefix'] for code,certificate in certificates.items()},
                          graph_edges=edges,max_codes=3),indent=2))


if __name__=='__main__':main()
