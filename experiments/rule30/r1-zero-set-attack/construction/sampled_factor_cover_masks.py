"""Two fixed masks exclude particular full-binary sampled return covers."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def main():
    source=HERE.parents[1]/'terminal-period/core-factor-results.json'
    data=json.loads(source.read_text());factors=data['minimal_factors']
    burn=data['max_required_burn_in_rho_samples'];records=[]
    for stride,word in ((2,'10011'),(3,'1011')):
        mask=('?'*(stride-1)).join(word)
        holes=[i for i,b in enumerate(mask) if b=='?'];completions=[];counts={}
        for filling in itertools.product('01',repeat=len(holes)):
            completed=list(mask)
            for i,b in zip(holes,filling):completed[i]=b
            completed=''.join(completed)
            factor=next((f for f in factors if f in completed),None)
            assert factor is not None
            counts[factor]=counts.get(factor,0)+1
            completions.append(dict(word=completed,forbidden_factor=factor,offset=completed.index(factor)))
        records.append(dict(rho_stride=stride,sampled_word=word,mask=mask,
                            completions=completions,factor_counts=counts,
                            eventual_rho_burn_in=burn,
                            cover_operator_extinction_upper_bound=(burn+stride-1)//stride+len(word)))
    result=dict(evidence='C exact mask completions; U eventual fullshift-cover exclusion',
                source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                records=records,
                scope='Only the stated full binary sampled covers are excluded. No R1 proof or aperiodic-diagram exclusion.')
    (HERE/'sampled-factor-cover-masks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([{k:v for k,v in row.items() if k!='completions'} for row in records],indent=2))


if __name__=='__main__':main()
