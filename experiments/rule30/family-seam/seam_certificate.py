"""Independent frozen-cone certificate for the uniform seam word."""
from __future__ import annotations
import hashlib
import json
from diagnostic import HERE, query, canonical, check_proof


def main():
    word = '1' + '001'*9 + '00001'*2 + '001'*6
    result, clauses, proof = query(word, proof=True)
    assert result['sat'] is False
    directory = HERE / 'certificates'
    directory.mkdir(exist_ok=True)
    cnf, drup = directory / 'uniform-seam.cnf', directory / 'uniform-seam.drup'
    cnf.write_text(f"p cnf {result['variables']} {len(clauses)}\n" +
                  ''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
    drup.write_text('\n'.join(proof)+'\n')
    checked = check_proof([canonical(c) for c in clauses], proof)
    assert checked['checked'] and checked['empty_seen']
    out = dict(word=word, samples=len(word), **result, proof_check=checked,
               files={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in (cnf,drup)})
    (HERE / 'uniform-seam-certificate.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out),flush=True)

if __name__ == '__main__':
    main()
