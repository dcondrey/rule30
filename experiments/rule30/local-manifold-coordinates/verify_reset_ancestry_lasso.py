"""Check the saved two-state block orbit using numeric Rule 30 inversion."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
LASSO=BASE/'reset_ancestry_lasso.json'
SOURCE=BASE.parent/'p1-period2-invariant/paired_front_return.json'
SAMPLES=BASE/'cross_reset_ancestry.json'


def gate(a,b,c):
    return (30>>(4*a+2*b+c))&1


def step(state, output):
    new=[]
    for code in state:
        b,c=divmod(code,2)
        candidates=[a for a in (0,1) if gate(a,b,c)==output]
        assert len(candidates)==1
        output=candidates[0]
        new.append(2*output+b)
    return new


def feed(state, word):
    for output in word:
        state=step(state,int(output))
    return state


def inverse(word):
    width=word.bit_length()
    parent=set()
    for i in range(width-1,-1,-1):
        matches=[a for a in (0,1) if gate(a,int(i in parent),int(i+1 in parent))==(word>>i)&1]
        assert len(matches)==1
        if matches[0]:
            parent.add(i-1)
    # A finite parent must start one cell to the right of the output's left edge.
    if not parent or min(parent)!=1 or max(parent)!=width-2:
        return None
    forward={i for i in range(0,width) if gate(int(i-1 in parent),int(i in parent),int(i+1 in parent))}
    assert forward=={i for i in range(width) if (word>>i)&1}
    return sum(1<<(i-1) for i in parent)


def check(certificate,source):
    left=source['left_completion']
    right=source['shield']['seed']
    prefix=''.join(str((right>>(i-1))&1) for i in range(9,0,-1))+'0'+left['initial_left_prefix']
    block=left['initial_left_period']
    assert certificate['prefix']==prefix
    assert certificate['block']==block
    assert certificate['inverse_layers']==3
    assert certificate['states']==[[1,2,2],[0,0,3]]
    assert certificate['cycle_start']==0 and certificate['cycle_length']==2
    assert feed([0,0,0],prefix)==certificate['states'][0]
    for i,state in enumerate(certificate['states']):
        assert feed(state,block)==certificate['states'][1-i]
        assert next((j for j,v in enumerate(state) if v),3)==certificate['depth_by_state'][i]
    # A zero-output tail cannot erase a nonzero first-layer inverse state.
    zero_transitions=[step([s],0)[0] for s in range(4)]
    assert zero_transitions==[0,2,3,3]
    return prefix,block,zero_transitions


def run():
    certificate=json.loads(LASSO.read_text())
    source=json.loads(SOURCE.read_text())
    samples=json.loads(SAMPLES.read_text())
    prefix,block,zero_transitions=check(certificate,source)
    for saved,sample in zip(source['family_controls'],samples['results']):
        k=saved['k']
        word=int(prefix+block*(k+2),2)
        assert word==int(saved['seed_packed_origin_minus_depth'])
        chain=[word]
        while True:
            prev=inverse(chain[-1])
            if prev is None:
                break
            chain.append(prev)
        assert len(chain)-1==2*(k%2)==sample['finite_ancestry_depth']
        assert [hex(w) for w in chain]==sample['chain_hex']
    corrupted=json.loads(json.dumps(certificate))
    corrupted['states'][0][0]^=1
    rejected=False
    try:
        check(corrupted,source)
    except AssertionError:
        rejected=True
    assert rejected
    out=dict(verified=True,block_orbit_states=2,inverse_layers=3,
             finite_ancestry_depth='0 for k even; 2 for k odd, M=25+7k',
             zero_output_inverse_transition=zero_transitions,
             independent_saved_row_checks=5,corrupt_cycle_rejected=True,
             sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in (LASSO,SOURCE,SAMPLES,Path(__file__))},
             scope='All-k ancestry follows from exact block closure and finite-tail acceptance. No new forward trace census.')
    BASE.joinpath('reset_ancestry_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    run()
