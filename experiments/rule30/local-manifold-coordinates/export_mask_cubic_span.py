"""Export saved formulas for the independent C++ checker; do not refit."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
source=BASE/'mask_cubic_span.json'
data=json.loads(source.read_text())
assert data['all_centers_completed'] and data['first_obstruction'] is None
results=sorted(data['results'],key=lambda r:r['center_code'])
assert [r['center_code'] for r in results]==list(range(4096))
lines=['12 4096']
for r in results:
    assert r['status']=='fits'
    terms=r['formula_terms']
    assert len(set(terms))==len(terms) and all(0<=m<4096 and m.bit_count()<=3 for m in terms)
    lines.append(' '.join(map(str,[r['center_code'],len(terms),r['realizable_masks'],*terms])))
target=BASE/'mask_cubic_span_certificates.txt'
target.write_text('\n'.join(lines)+'\n')
print(json.dumps(dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                     certificate_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                     center_formulas=len(results))))
