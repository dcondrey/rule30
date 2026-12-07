import json,re,collections,hashlib,os
from datetime import datetime, timezone
U='../data/research-metadata/'
recs=[json.loads(l) for l in open(U+'rule30_research_db.jsonl')]
proj=json.load(open(U+'rule30_research_db_projection.json'))
atlas=json.load(open(U+'rule30_research_atlas.json'))

pt={p['id']:p for p in proj['points']}
byid={r['id']:r for r in recs}

# ---------- exclusion classification (keyword-derived, transparent) ----------
EX=re.compile(r'\b(exclud\w*|exclusion\w*|impossib\w*|nonexistence|non-existence|unrealizab\w*|forbidden|ruled out|rules out|cannot (?:occur|exist|be realized|be extended|certify)|no legal|is empty|are empty|varnothing|UNSAT|unsatisfiable|never occurs|does not occur|dies|mortal\w*|obstruction)\b',re.I)
PER=re.compile(r'\bperiod\w*|eventually constant|eventually periodic|quasi-?period',re.I)
METH=re.compile(r'\b(obstruction|scheme|certificate class|representation|cannot certify|insufficient|does not transfer|no .{0,24}(scheme|method|invariant|projection|quotient)|proof trap|limit for)\b',re.I)
NONCLAIM=re.compile(r'^\s*\d+[a-z]?\.\s|^(why|what|is |does |verdict|how )',re.I)
CATS=[('word',re.compile(r'\b(gap word|gap-set|gap words|necklace|factor|words?|seam|cylinder|prefix|suffix|subword|block)\b',re.I)),
      ('algebraic',re.compile(r'\b(rank|affine|degree|GF\(2\)|linear|polynomial|spectral|eigen|root of unity|monoid|congruence)\b',re.I)),
      ('mortality',re.compile(r'\b(mortal\w*|dies|lifetime|survival|horizon|repeat budget|capacity)\b',re.I)),
      ('certificate',re.compile(r'\b(UNSAT|unsatisfiable|SAT|certificate|exhaustive|census|empty)\b',re.I))]

def excl(r):
    t=(r.get('title') or '')+' '+(r.get('statement') or '')
    if not EX.search(t): return None
    flags=(r.get('catalog_review') or {}).get('flags') or []
    if 'non_claim_extraction' in flags or NONCLAIM.match((r.get('title') or '').strip()): return None
    return dict(periodic=bool(PER.search(t)),
                target='method' if METH.search(t) else 'object',
                cats=[n for n,p in CATS if p.search(t)] or ['other'])

# ---------- proof-mechanism classification (keyword-derived, transparent) ----------
# Groups records by the SHAPE of argument attempted, independent of subject matter,
# so a mechanism refuted in unrelated files shows up as one cross-cutting signal
# instead of N separate coincidences. Deliberately NOT embedding similarity: wording
# proximity tracks prose style, not proof shape (see the map view's own disclaimer).
MECH=[('bounded_state',re.compile(r'\b(bounded[- ]?(state|window|memory|lookahead)|finite[- ]?(state|automaton|quotient|nucleus)|fixed[- ]?(window|width)|sliding window|small[- ]?window)\b',re.I)),
      ('algebraic_degree',re.compile(r'\b(algebraic normal form|\bANF\b|polynomial degree|bounded[- ]?degree|F_?2[- ]?rank|linear[- ]?rank|full degree)\b',re.I)),
      ('monodromy_orbit',re.compile(r'\b(monodromy|orbit factor\w*|cycle structure|permutation order)\b',re.I)),
      ('counting_heuristic',re.compile(r'\b(independence (?:heuristic|model|assumption)|counting (?:argument|heuristic|model)|expected number of|null model)\b',re.I)),
      ('contraction_nucleus',re.compile(r'\b(contract\w*|nucleus|self[- ]?similar\w*)\b',re.I)),
      ('guarded_seam',re.compile(r'\b(guarded seam|local window|m[- ]?guarded|bounded[- ]?lookahead)\b',re.I))]

def mech(r):
    t=(r.get('title') or '')+' '+(r.get('statement') or '')+' '+(r.get('scope') or '')
    return [n for n,p in MECH if p.search(t)]

# ---------- artifact drift ----------
# certificate_sha256 is hashed from disk at every build, so it certifies whatever
# is there now. The sha256 a record stored is what its evidence was; a mismatch
# means the file was rewritten after the record was written.
# The public mirror keeps large data as release artifacts listed in artifacts/MANIFEST.tsv; an unfetched
# artifact counts as its recorded hash so a clean clone builds the same atlas as one with artifacts fetched.
_sha={}
_released={}
if os.path.exists('../artifacts/MANIFEST.tsv'):
    for _l in open('../artifacts/MANIFEST.tsv'):
        _f=_l.rstrip('\n').split('\t')
        if len(_f)>=3 and _f[0]!='path': _released['../'+_f[0]]=_f[2]
def artifact_state(a):
    p='../'+a['path']
    if p not in _sha:
        try: _sha[p]=hashlib.sha256(open(p,'rb').read()).hexdigest()
        except FileNotFoundError: _sha[p]=_released.get(p)
    return 'missing' if _sha[p] is None else 'match' if _sha[p]==a.get('sha256') else 'changed'
artifact_claims=[0]

# ---------- records payload ----------
out=[]
for r in recs:
    p=pt.get(r['id'],{})
    cr=r.get('catalog_review') or {}
    ev=r.get('evidence') or {}
    vb=r.get('verified_by') or {}
    pv=r.get('provenance') or {}
    e=excl(r)
    d=dict(id=r['id'],t=r.get('title') or '',s=r['status'],ty=r['type'],
           pr=r.get('problems') or [],st=r.get('statement') or '',
           sc=r.get('scope') or '',nt=r.get('notes') or '',
           ek=ev.get('kind') or '',eb=ev.get('basis') or '',ei=bool(ev.get('independently_reproduced')),
           vm=vb.get('method') or '',vs=vb.get('sample_size'),
           f=cr.get('flags') or [],el=cr.get('eligible',True),
           sf=(pv.get('path') or r.get('source_file','').split('13-rule30/')[-1]),sl=pv.get('line') or r.get('source_line'),
           dt=p.get('date'),x=p.get('x'),y=p.get('y'),cl=p.get('cluster'))
    if r.get('superseded_by'): d['sb']=r['superseded_by']
    if r.get('revision_history'): d['rv']=len(r['revision_history'])
    d['evidence_details'] = {k:r[k] for k in (
        'evidence','verified_by','provenance','artifact_fingerprints','citation','external','verification_level',
        'checker_fingerprints','replay','replays','remaining_obligations',
        'revision_history','correction_links','superseded_by','counterexample',
        'operator_contract','verification_history','session_sync','mathematical_contract',
        'proof_and_checker_artifacts','formalization','catalog_sync','depends_on',
        'source_context','refuted_claim','mathematical_dependencies','approach_supersession','evidence_relations') if k in r}
    if 'proof_and_checker_artifacts' in r:
        d['evidence_details']['proof_artifacts']=[a['path'] for a in r['proof_and_checker_artifacts'] if a.get('kind')=='saved_artifact']
        drift=[dict(path=a['path'],kind=a.get('kind'),state=artifact_state(a)) for a in r['proof_and_checker_artifacts']]
        drift=[x for x in drift if x['state']!='match']
        if drift: d['evidence_details']['artifact_drift']=drift; d['ad']=len(drift)
        artifact_claims[0]+=len(r['proof_and_checker_artifacts'])
    if e: d['ex']=e
    m=mech(r)
    if m: d['mech']=m
    out.append(d)

source_documents={}
for section in atlas['source_sections']:
    path=section['path']
    if not section['document_sha256']:
        continue
    doc=source_documents.setdefault(path,dict(path=path,sha256=section['document_sha256'],records=[],sections=[]))
    doc['records'].extend(i for i in section['record_ids'] if i not in doc['records'])
    doc['sections'].append(dict(heading=section['heading'],line=section['start_line'],
                                end_line=section['end_line'],records=section['record_ids']))
classes=json.load(open(U+'research_document_classes.json'))['non_claim_documents']
for path in atlas['source_coverage']['source_paths']:
    if path not in source_documents:
        _doc='../'+path
        source_documents[path]=dict(path=path,sha256=hashlib.sha256(open(_doc,'rb').read()).hexdigest() if os.path.exists(_doc) else None,records=[],sections=[])
for doc in source_documents.values():
    doc['disposition']='catalogued' if doc['records'] else 'non_claim' if doc['path'] in classes else 'source_index_only'

data=dict(
  meta=dict(generated=os.environ.get('ATLAS_GENERATED') or datetime.now(timezone.utc).date().isoformat(),n=len(out),model=proj['model'],reducer=proj['reducer'],
            n_clusters=proj['n_clusters'],db_sha256=proj['database_sha256'],
            interpretation=atlas['interpretation'],
            source_files=atlas['summary']['source_files'],
            sections=atlas['source_coverage']['sections'],
            files_wo_records=len(atlas['source_coverage']['files_without_claim_records']),
            unresolved=len(atlas['unresolved']),declared_deps=atlas['summary']['declared_dependencies'],
            certificates=atlas['certificate_sha256'],
            artifact_drift=dict(claims=artifact_claims[0],
                                changed=sum(1 for d in out for x in d['evidence_details'].get('artifact_drift',[]) if x['state']=='changed'),
                                missing=sum(1 for d in out for x in d['evidence_details'].get('artifact_drift',[]) if x['state']=='missing'),
                                records=sum(1 for d in out if d.get('ad'))),
            artifact_note=atlas['artifact_review']['access']),
  summary=atlas['summary'],
  by_problem=proj['by_problem'],
  timeline=proj['timeline'],
  clusters=proj['clusters'],
  records=out,
  edges=[dict(f=e['from'],t=e['to'],k=e.get('kind'),lv=e.get('logic_verified',False)) for e in proj['edges']],
  related=[dict(f=e['from'],t=e['to'],s=e.get('score')) for e in proj['related_edges']],
  synthesis=atlas['synthesis'],
  routes=atlas['routes'],
  operator_contracts=atlas['operator_contracts'],
  unresolved=atlas['unresolved'][:200],
  suggestions=atlas['suggestions'],
  repository_coverage=dict(documents=sorted(source_documents.values(),key=lambda d:d['path']),
                           interpretation='Every indexed source is discoverable here, including files and sections without atomic claim records. Indexing is not proof validation or complete claim extraction.'),
)
json.dump(data,open('atlas-data.json','w'),separators=(',',':'))
import os
print('bytes',os.path.getsize('atlas-data.json'))
ex=[d for d in out if 'ex' in d]
print('exclusions',len(ex))
print('  object/nonperiodic proved',sum(1 for d in ex if d['ex']['target']=='object' and not d['ex']['periodic'] and d['s']=='proved'))
print('  object/periodic proved',sum(1 for d in ex if d['ex']['target']=='object' and d['ex']['periodic'] and d['s']=='proved'))
print('  method proved',sum(1 for d in ex if d['ex']['target']=='method' and d['s']=='proved'))
print('status',collections.Counter(d['s'] for d in out))
print('synthesis nodes',len(atlas['synthesis']['nodes']),'edges',len(atlas['synthesis']['edges']),'controls',len(atlas['synthesis']['controls']))
print('routes',len(atlas['routes']))
