import json,re,collections,math,random
U='../data/research-metadata/'
D=json.load(open('atlas-data.json'))
atlas=json.load(open(U+'rule30_research_atlas.json'))
recs=D['records']
existing_ids={r['id'] for r in recs}

# ---------- 1. session additions: results present in the repo but absent from the catalog ----------
SESSION=[
 dict(id='sess-constant-zero', t='The 41-symbol, 22-zero history class is empty', s='proved', ty='lemma', pr=['P1'],
   st='C_41(0^22) = the empty set. No legal original length-41 auxiliary frontier survives 22 consecutive updates emitting zero. '
      'The candidate counting inequality holds for this test case with exact left side zero. Prefix inclusion excludes every extension 0^22 beta at the same original length.',
   sc='One original length and one prescribed tape. Not mortality of every length-41 frontier, not an all-length repeat bound, not period-two exclusion, and no singleton-seed reachability is asserted.',
   nt='Parsimonious CNF encoding of 82 original bits with a_0=1, 4,465 variables and 15,372 clauses. UNSAT established by a DRUP proof whose 266 additions were all verified by an independent RUP checker without invoking a SAT solver. '
      'An earlier CaDiCaL export failed the final-empty-clause check and is explicitly excluded from the certificate.',
   ek='reported_solver_check', eb='session_document', ei=True, vm='SAT', vs=None,
   f=[], el=True, sf='docs/rule30/RESULTS-constant-zero-history-certificate.md', sl=1, dt='2026-09-13', new=True),
 dict(id='sess-suffix-merge-bound', t='Exact suffix-merging compression falls short on the width-three obstruction', s='refuted', ty='bound', pr=['P1'],
   st='The first exact suffix-mixture attempt stopped at 11 spatial transfers under a 4,096-state cap and supplied only |C_41(0^22)| <= 64,435 * 2^60, against a requested threshold of 2^60.',
   sc='One instance. The bound was valid but insufficient, and the true count is now known to be zero, so its slack on this instance is unbounded.',
   nt='Cited in the constant-zero certificate as the attempt the exact result supersedes. The compressor is lossless when uncapped, so its slack here came from the state cap rather than from the merging rule.',
   ek='reported_finite_check', eb='session_document', ei=False, vm='exhaustive', vs=None,
   f=[], el=True, sf='docs/rule30/RESULTS-guarded-history-mpo.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-shared-prefix-mps', t='Shared-prefix MPS improves the representation without settling the test case', s='refuted', ty='bound', pr=['P1'],
   st='The shared-prefix MPS attempt completed 13 spatial transfers under the same 4,096-state cap and supplied only |C_41(0^22)| <= 334,085 * 2^57, against a requested threshold of 2^60.',
   sc='Same single instance. Two more transfers than the suffix-merging attempt, and 0.63 bits off the certified bound.',
   nt='Largest tested message bond fell from 1,082 to 594 under genuine nonnegative MPS branching. Representation size improved; cumulative counting error is still uncontrolled.',
   ek='reported_finite_check', eb='session_document', ei=False, vm='exhaustive', vs=None,
   f=[], el=True, sf='docs/rule30/RESULTS-shared-prefix-mps.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-window-floor', t='The canonical window upper message cannot certify the width-three obstruction', s='proved', ty='bound', pr=['P1'],
   st='The canonical window upper message at this tape has a global floor of 2^-20 after 40 spatial transfers, while the desired probability threshold is 2^-21. That message scheme therefore provably cannot certify this case.',
   sc='A statement about the message scheme, not about the object. The true count on this instance is zero, so the scheme is arbitrarily loose here rather than one bit short.',
   nt='Recorded in the width-three obstruction audit and cited by the constant-zero certificate.',
   ek='reported_argument', eb='session_document', ei=False, vm='analytical', vs=None,
   f=[], el=True, sf='docs/rule30/RESULTS-coupled-message-depth-audit.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-reference-message', t='A small nonnegative MPS preserves two origin values at one stage only', s='proved', ty='lemma', pr=['P1'],
   st='A small nonnegative MPS can preserve the two origin values at a single stage. Its exact error identity shows why this alone does not preserve them through later transfers: errors at reachable intermediate columns contribute nonnegatively to the final count bound.',
   sc='Single-stage preservation with an exact error identity. The missing estimate concerns accumulated trajectory-weighted error, or the exact counts themselves.',
   nt='This is the tool in the MPS line that can survive a capacity wall, because it licenses lossy truncation that still overcounts.',
   ek='reported_argument', eb='session_document', ei=False, vm='analytical', vs=None,
   f=[], el=True, sf='docs/rule30/RESULTS-reference-message-compression.md', sl=None, dt='2026-09-13', new=True),
]

SESSION2=[
 dict(id='sess-rw-homogeneous', t='All-length RW exclusion for homogeneous sources', s='proved', ty='lemma', pr=['P1'],
   st='Both constant tails are excluded for every homogeneous source W=1^n and W=2^n, for every n>=1.',
   sc='Homogeneous sources only. Strictly narrower than RW: it fixes no mixed source and supplies no descent.',
   nt='The base case any normalization to 2^n would land on. 1^n is excluded directly rather than by reduction.',
   ek='uniform_computational_proof', eb='session_document', ei=True, vm='exhaustive', vs=None,
   f=[], el=True, sf='docs/rule30/RESULTS-rw-homogeneous-source-exclusion.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-rewrite-122', t='Exact guard-preserving prefix rewrite 122 to 222', s='proved', ty='lemma', pr=['P1'],
   st='F^3(122v) = F^3(222v) for every suffix v. The rewrite preserves the entire cut and stays inside the source language.',
   sc='Leftmost 1 at depth one. Proved for every suffix with the complete ordered action retained.',
   nt='Proved by the section machine, which retains the full ordered action rather than a summary.',
   ek='uniform_computational_proof', eb='session_document', ei=True, vm='exhaustive', vs=None,
   f=[], el=True, sf='experiments/rule30/p1-period2-invariant/RESULTS-ENDPOINT-SECTION-MACHINE.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-rewrite-2122', t='Exact guard-preserving prefix rewrite 2122 to 2222', s='proved', ty='lemma', pr=['P1'],
   st='F^3(2122v) = F^3(2222v) for every suffix v, preserving the entire cut and staying inside the source language.',
   sc='Leftmost 1 at depth two. Same fixed step count F^3 as the depth-one rule.',
   nt='Together with the depth-one rule this covers every source whose only 1 sits at depth at most two.',
   ek='uniform_computational_proof', eb='session_document', ei=True, vm='exhaustive', vs=None,
   f=[], el=True, sf='experiments/rule30/p1-period2-invariant/RESULTS-ENDPOINT-SECTION-MACHINE.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-mixed-families', t='Two mixed source families excluded by reduction to 2^n', s='proved', ty='lemma', pr=['P1'],
   st='Both constant tails are excluded for W=12^(n-1) with n>=3 and for W=212^(n-2) with n>=4, by the two exact rewrites reducing each to the homogeneous case.',
   sc='Two one-parameter families. Four covered families in total against 2^n binary sources of length n, so coverage per length is linear against exponential.',
   nt='These are the first mixed sources excluded at all lengths. They do not establish the separator.',
   ek='uniform_computational_proof', eb='session_document', ei=True, vm='exhaustive', vs=None,
   f=[], el=True, sf='docs/rule30/RESULTS-rw-homogeneous-source-exclusion.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-rewrite-22122-fails', t='The prefix rewrite 22122 to 22222 fails at F^3', s='refuted', ty='lemma', pr=['P1'],
   st='The next rewrite in the sequence, 22122 to 22222, fails even with the hard-core junction and the terminal 12a condition preserved. A counterexample is retained alongside the valid rules.',
   sc='Leftmost 1 at depth three, at the same fixed step count F^3. It blocks extending the normalization to all single-1 sources without a further argument.',
   nt='Both guards survive and the identity still fails, so the obstruction is in the ordered action rather than in the guards. The valid rules hold at depth one and two; the first failure is at depth three.',
   ek='counterexample', eb='session_document', ei=True, vm='exhaustive', vs=None,
   f=[], el=True, sf='experiments/rule30/p1-period2-invariant/RESULTS-ENDPOINT-SECTION-MACHINE.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-short-guard-fails', t='A four-cell constant cut is too short for a mixed-source descent', s='refuted', ty='lemma', pr=['P1'],
   st='A proposed descent for mixed sources fails when given only four initial constant-cut cells. Witnesses are retained showing exactly why the full guard cannot be shortened that way.',
   sc='One proposed shortening of the guard, refuted by explicit witnesses.',
   nt='Records why the full chronological guard has to be carried rather than summarized.',
   ek='counterexample', eb='session_document', ei=True, vm='exhaustive', vs=None,
   f=[], el=True, sf='docs/rule30/RESULTS-rw-homogeneous-source-exclusion.md', sl=None, dt='2026-09-13', new=True),
 dict(id='sess-restart-cycles', t='Restart-cycle certificates agree across two independent cone implementations', s='proved', ty='lemma', pr=['P1'],
   st='The closed restart cycles were verified independently by two cone implementations, and all three exact verifiers passed.',
   sc='Agreement between implementations of the same certificates. Not an independent derivation of the underlying dynamics.',
   nt='Cross-implementation agreement raises confidence in the cycle certificates; both still ground out in the same forward oracle.',
   ek='uniform_computational_proof', eb='session_document', ei=True, vm='exhaustive', vs=None,
   f=[], el=True, sf='experiments/rule30/p1-period2-invariant/RESULTS-ENDPOINT-SECTION-MACHINE.md', sl=None, dt='2026-09-13', new=True),
]
SESSION = SESSION + SESSION2
SESSION_IDS={r['id'] for r in SESSION}

base=dict(x=None,y=None,cl=None)
for r in SESSION:
    for k,v in base.items(): r.setdefault(k,v)
    r.setdefault('new',True)
for r in recs:
    if r['id'] in SESSION_IDS:
        r['new']=True
SESSION = [r for r in SESSION if r['id'] not in existing_ids]
recs = recs + SESSION
byid={r['id']:r for r in recs}

# ---------- 2. graph structures ----------
E=D['edges']; REL=D['related']

# ---------- 1b. reviewed references: high/medium resolutions become declared dependency edges ----------
# Provenance: reference_resolutions.json is machine-read from the source documents (each verdict carries a
# quoted tie); low-confidence resolutions and ambiguous items stay candidates and add no edge.
RES=json.load(open(U+'reference_resolutions.json'))
import os
CLS=json.load(open(U+'doc_classification.json')) if os.path.exists(U+'doc_classification.json') else None
cls_by_doc={c['doc']:c for c in CLS['docs']} if CLS else {}
TAGFIX=json.load(open(U+'problem_tag_corrections.json')) if os.path.exists(U+'problem_tag_corrections.json') else None
_fix={c['doc']:c for c in (TAGFIX['corrections'] if TAGFIX else [])}
_fixed=0
for r in recs:
    c=_fix.get(r['sf'])
    if c and sorted(r['pr'])==sorted(c['original']):
        r['pr_original']=list(r['pr']); r['pr']=list(c['corrected']); _fixed+=1
for _p in D['by_problem']:
    _rs=[r for r in recs if _p in r['pr']]; _c=collections.Counter(r['s'] for r in _rs)
    D['by_problem'][_p]={**{k:_c.get(k,0) for k in ('proved','conditional','conjectured','refuted','retracted')},'total':len(_rs)}
_have={(e['f'],e['t']) for e in E}|{(e['t'],e['f']) for e in E}
ref_edges=0
for it in RES['items']:
    if it['verdict']=='resolved' and it['confidence'] in ('high','medium'):
        for t in it['target_ids']:
            f=it['from_id']
            if f in byid and t in byid and f!=t and (f,t) not in _have:
                E.append(dict(f=f,t=t,k='resolved_reference',lv=False)); _have.add((f,t)); _have.add((t,f)); ref_edges+=1
BR=json.load(open(U+'bridge_resolutions.json')) if os.path.exists(U+'bridge_resolutions.json') else dict(items=[])
_bdep={'restates','orphan_depends_on_ladder','ladder_depends_on_orphan'}
bridge_edges=0
for _it in BR['items']:
    _n,_f=_it['near'],_it['far']
    if _it['verdict'] in _bdep and _n in byid and _f in byid and (_n,_f) not in _have:
        E.append(dict(f=_f,t=_n,k='bridge_'+_it['verdict'],lv=False)); _have.add((_n,_f)); _have.add((_f,_n)); bridge_edges+=1
_reviewed_pairs={tuple(sorted((_i['near'],_i['far']))) for _i in BR['items']}
adj=collections.defaultdict(set)
for e in E: adj[e['f']].add(e['t']); adj[e['t']].add(e['f'])

anchors=set()
for n in atlas['synthesis']['nodes']: anchors.update(n.get('records') or [])
for rt in atlas['routes']: anchors.update(rt.get('support') or []); anchors.update(rt.get('obstacles') or [])
for c in atlas['synthesis']['controls']: anchors.update(c.get('records') or [])
RW_NEW=['sess-rw-homogeneous','sess-rewrite-122','sess-rewrite-2122','sess-mixed-families',
        'sess-rewrite-22122-fails','sess-short-guard-fails','sess-restart-cycles']
# Once a legacy result is cataloged, the curated attachment is authoritative.
# Re-appending it here can promote unscored context back into ladder evidence.
RW_FALLBACK=[rid for rid in RW_NEW if rid not in existing_ids]
for n in atlas['synthesis']['nodes']:
    if n['id']=='rw': n['records']=list(dict.fromkeys((n.get('records') or [])+RW_FALLBACK))
for rt in atlas['routes']:
    if rt['id']=='p1-sep':
        rt['support']=list(dict.fromkeys((rt.get('support') or [])+[rid for rid in RW_NEW[:4] if rid in RW_FALLBACK]))
        rt['obstacles']=list(dict.fromkeys((rt.get('obstacles') or [])+[rid for rid in RW_NEW[4:6] if rid in RW_FALLBACK]))
D['synthesis']=atlas['synthesis']; D['routes']=atlas['routes']
anchors.update(RW_FALLBACK)
anchors={a for a in anchors if a in byid}
# the constant-zero certificate discharges the same test case the MPS route stalled on: anchor it
anchors.add('sess-constant-zero')

dist={a:0 for a in anchors}; q=collections.deque(sorted(anchors))
while q:
    n=q.popleft()
    for m in sorted(adj[n]):
        if m not in dist: dist[m]=dist[n]+1; q.append(m)
for r in recs: r['hop']=dist.get(r['id'])

# components
comp={}; cid=0
for r in recs:
    i=r['id']
    if i in comp: continue
    cid+=1; comp[i]=cid; st=[i]
    while st:
        n=st.pop()
        for m in adj[n]:
            if m not in comp: comp[m]=cid; st.append(m)
sizes=collections.Counter(comp.values())
for r in recs: r['cmp']=comp[r['id']]; r['cmpn']=sizes[comp[r['id']]]

# ---------- 3. leads ----------
def pair_key(a,b): return tuple(sorted((a,b)))
seen=set()
dupes=[]; bridges=[]
for e in REL:
    a,b=e['f'],e['t']
    if a not in byid or b not in byid: continue
    k=pair_key(a,b)
    if k in seen: continue
    seen.add(k)
    A,B=byid[a],byid[b]
    connected = comp[a]==comp[b] and sizes[comp[a]]>1
    if e['s']>=0.75 and A['sf']!=B['sf'] and not connected:
        dupes.append(dict(s=e['s'],a=a,b=b))
    ra,rb=(a in dist),(b in dist)
    if ra!=rb and e['s']>=0.62 and k not in _reviewed_pairs:
        near,far=(a,b) if ra else (b,a)
        bridges.append(dict(s=e['s'],near=near,far=far,hop=dist[near]))
dupes.sort(key=lambda d:-d['s'])
bridges.sort(key=lambda d:(-d['s']))
bridges_total=len(bridges)
bridges=bridges[:60]

indeg=collections.Counter()
for e in E: indeg[e['t']]+=1
WEAK={'proved_label_with_numerical_evidence','proved_label_without_evidence_method','source_changed_since_snapshot','negative_prerequisite_needs_review'}
loadbearing=sorted(
  [dict(id=r['id'],deg=indeg[r['id']],flags=[f for f in r['f'] if f in WEAK]) for r in recs
   if indeg[r['id']]>=1 and set(r['f'])&WEAK],
  key=lambda d:-d['deg'])

fw=atlas['source_coverage']['files_without_claim_records']
silent=[f for f in fw if 'RESULTS' in f.upper()]

reach={}
# Tiers for records with no declared dependency path to a ladder record, first match wins:
#  dep = declared path; neg = refuted/retracted (recorded as ruled out, not a rung);
#  src = shares a source document with something the ladders, routes or controls cite (provenance link, not a dependency);
#  unc = unclassified, split by why: detached dependency cluster / unresolved reference left / no declared dependency.
ladder_docs={byid[a]['sf'] for a in anchors if a in byid}
for e in atlas['synthesis']['edges']: ladder_docs.update(e.get('sources') or [])
for c in atlas['synthesis']['controls']: ladder_docs.update(c.get('sources') or [])
for rt in atlas['routes']: ladder_docs.update(rt.get('sources') or [])
_resolved_pairs={(i['from_id'],i['reference']) for i in RES['items'] if i['verdict']=='resolved' and i['confidence'] in ('high','medium')}
_unres_left=collections.Counter(u['from'] for u in atlas['unresolved'] if (u['from'],u['reference']) not in _resolved_pairs)
for p in ['P1','P2','P3']:
    tot=[r for r in recs if p in r['pr']]
    t=dict(dep=0,neg=0,src=0,cls={},cls_attached=0,unc=dict(detached_cluster=0,unresolved_ref=0,isolated=0))
    docs=collections.Counter()
    for r in tot:
        if r['hop'] is not None: r['tier']='dep'; t['dep']+=1
        elif r['s'] in ('refuted','retracted'): r['tier']='neg'; t['neg']+=1
        elif r['sf'] in ladder_docs: r['tier']='src'; t['src']+=1
        elif r['sf'] in cls_by_doc:
            c=cls_by_doc[r['sf']]; r['tier']='cls:'+c['role']; t['cls'][c['role']]=t['cls'].get(c['role'],0)+1
            if c.get('attached'): t['cls_attached']+=1
        else:
            k='detached_cluster' if r['cmpn']>1 else ('unresolved_ref' if _unres_left[r['id']] else 'isolated')
            r['tier']='unc:'+k; t['unc'][k]+=1; docs[r['sf']]+=1
    reach[p]=dict(total=len(tot), on=t['dep'], tiers=t, top_unclassified_docs=docs.most_common(8))

# ---------- 4. layouts ----------
random.seed(7)
# (a) dependency force layout over connected nodes; isolates parked in an outer band
conn=[r['id'] for r in recs if sizes[comp[r['id']]]>1]
pos={}
groups=collections.defaultdict(list)
for i in conn: groups[comp[i]].append(i)
order=sorted(groups.items(), key=lambda kv:-len(kv[1]))
cols=math.ceil(math.sqrt(len(order)))
for gi,(c,members) in enumerate(order):
    gx=(gi%cols)-cols/2; gy=(gi//cols)-cols/2
    n=len(members)
    for j,mid in enumerate(members):
        a=2*math.pi*j/n
        rr=0.16+0.03*n
        pos[mid]=[gx*1.15+rr*math.cos(a), gy*1.15+rr*math.sin(a)]
for _ in range(220):
    for c,members in order:
        for mid in members:
            fx=fy=0.0
            # sorted, not set order: the sum below is float addition, so an
            # unsorted set of ids reorders it per PYTHONHASHSEED and the 220
            # iterations amplify the ULP difference into a different artifact
            # on every rebuild, which is what made atlas-data.json undiffable.
            nb=sorted(adj[mid])
            for o in nb:
                if o not in pos: continue
                dx=pos[o][0]-pos[mid][0]; dy=pos[o][1]-pos[mid][1]
                d=math.hypot(dx,dy) or 1e-6
                # divided by degree: the pull is unbounded in d and was applied
                # at full step, so a node of degree k moved ~0.1*k*d per pass
                # and overshot past k=10. The layout diverged to 1e26, which
                # put span and the whole isolate ring there too.
                f=(d-0.22)*0.10/max(1,len(nb))
                fx+=dx/d*f; fy+=dy/d*f
            for o in members:
                if o==mid: continue
                dx=pos[mid][0]-pos[o][0]; dy=pos[mid][1]-pos[o][1]
                d=math.hypot(dx,dy) or 1e-6
                if d<0.30:
                    f=(0.30-d)*0.16
                    fx+=dx/d*f; fy+=dy/d*f
            pos[mid][0]+=fx; pos[mid][1]+=fy
xs=[p[0] for p in pos.values()] or [0]; ys=[p[1] for p in pos.values()] or [0]
span=max(max(xs)-min(xs), max(ys)-min(ys)) or 1
R_INNER=span*0.62
iso=[r['id'] for r in recs if sizes[comp[r['id']]]==1]
cx=(max(xs)+min(xs))/2; cy=(max(ys)+min(ys))/2
for k,mid in enumerate(iso):
    a=2*math.pi*k/len(iso); ring=R_INNER+0.06*span*(1+(k%7)/7)
    pos[mid]=[cx+ring*math.cos(a), cy+ring*math.sin(a)]
for r in recs:
    p=pos.get(r['id'],[cx,cy]); r['dx']=round(p[0],3); r['dy']=round(p[1],3)

# (b) ladder-distance rings; angle carries the semantic cluster so topics stay together
nclu=len(D['clusters']) or 1
ringR={0:0.55,1:1.30,2:1.95,3:2.45}
buckets=collections.defaultdict(list)
for r in recs:
    h=r['hop']
    buckets['u' if h is None else min(h,3)].append(r)
for key,arr in buckets.items():
    arr.sort(key=lambda r:(r['cl'] if r['cl'] is not None else nclu, r['id']))
    n=len(arr)
    for j,r in enumerate(arr):
        if key=='u':
            base_a=2*math.pi*((r['cl'] if r['cl'] is not None else nclu)/(nclu+1))
            a=base_a+ (j%37)/37*(2*math.pi/(nclu+1))*0.95
            rad=2.95+ (j%9)/9*0.85
        else:
            a=2*math.pi*j/max(n,1)
            rad=ringR.get(key,2.45)
        r['lx']=round(rad*math.cos(a),3); r['ly']=round(rad*math.sin(a),3)

# ---------- 5. emit ----------
D['records']=recs
D['anchors']=sorted(anchors)
_items=RES['items']
_gap_re=re.compile(r'no (?:catalog )?record|has no record|no valid record|not in the catalog|no catalog', re.I)
_residual=[i for i in _items if i['verdict'] in ('ambiguous','vague') or (i['verdict']=='resolved' and i['confidence']=='low')]
D['reference_review']=dict(
    reviewed=RES.get('reviewed'), method=RES.get('method'), n=len(_items), edges_added=ref_edges,
    verdicts=dict(collections.Counter(i['verdict'] for i in _items)),
    assumptions=[dict(f=i['from_id'],ref=i['reference'],st=i.get('statement'),note=i['note'],
                      ante=bool(re.search(r'antecedent|hypothesis (?:of|for)|for contradiction|premise of|hypothetical',i['note'] or '',re.I)))
                 for i in _items if i['verdict']=='unproved_assumption'],
    external=[dict(f=i['from_id'],ref=i['reference'],cite=i.get('citation')) for i in _items if i['verdict']=='external'],
    gaps=[dict(f=i['from_id'],ref=i['reference'],note=i['note']) for i in _items if _gap_re.search(i['note'] or '')],
    residual=[dict(f=i['from_id'],ref=i['reference'],v=i['verdict'],conf=i['confidence'],note=i['note'],cand=i['target_ids']) for i in _residual])
if CLS:
    _cnt={}
    for r in recs: _cnt[r['sf']]=_cnt.get(r['sf'],0)+1
    D['doc_classes']=[dict(d=c['doc'],role=c['role'],att=[dict(t=a['target'],rel=a['relation'],tie=a.get('tie'),ln=a.get('line')) for a in (c.get('attached') or [])],
                           obj=c.get('objects') or [],lf=c.get('logical_forms') or [],sup=c.get('superseded_by'),conf=c.get('confidence'),note=c.get('note'),n=_cnt.get(c['doc'],0)) for c in CLS['docs']]
    _reg={}
    for c in D['doc_classes']:
        for o in c['obj']:
            k=' '.join((t[:-1] if len(t)>3 and t.endswith('s') and not t.endswith('ss') else t) for t in re.findall(r'[a-z0-9]+',o.lower()))
            e=_reg.setdefault(k,dict(name=o.strip(),docs=0,records=0,forms=collections.Counter(),roles=collections.Counter()))
            e['docs']+=1; e['records']+=c['n']; e['forms'].update(c['lf']); e['roles'][c['role']]+=1
    D['objects']=sorted([dict(name=e['name'],docs=e['docs'],records=e['records'],forms=dict(e['forms']),roles=dict(e['roles'])) for e in _reg.values()],key=lambda e:(-e['docs'],-e['records']))[:400]
    D['meta']['docs_classified']=len(CLS['docs'])
    if os.path.exists(U+'classification_reliability.json'):
        _cr=json.load(open(U+'classification_reliability.json')); _cr.pop('sample',None); D['classification_reliability']=_cr
_PT=U+'pattern_taxonomy.json'; _PA=U+'pattern_assignments.json'
if os.path.exists(_PT) and os.path.exists(_PA):
    _tax=json.load(open(_PT)); _asg=json.load(open(_PA))
    _byd=collections.defaultdict(list)
    for r in recs: _byd[r['sf']].append(r)
    _att={c['d']:[a['t'] for a in c['att']] for c in D.get('doc_classes',[])}
    _tid={t['id'] for t in _tax['patterns']}
    _pd=[]
    for a in _asg:
        rs=_byd.get(a['d'],[])
        _pd.append(dict(d=a['d'],role=a['role'],pat=[p for p in a['pat'] if p['id'] in _tid],lesson=a['lesson'],conf=a['conf'],nov=a['nov'],
                        att=_att.get(a['d'],[]),probs=sorted({p for r in rs for p in r['pr']}),n=len(rs),
                        st=dict(collections.Counter(r['s'] for r in rs))))
    _co=collections.Counter(); _one=collections.Counter()
    for d in _pd:
        ids=sorted({p['id'] for p in d['pat']})
        for i in ids: _one[i]+=1
        for i in range(len(ids)):
            for j in range(i+1,len(ids)): _co[(ids[i],ids[j])]+=1
    _N=len(_pd)
    _pairs=[dict(a=a,b=b,n=n,lift=round(n*_N/(_one[a]*_one[b]),2)) for (a,b),n in _co.items() if n>=4]
    _pairs.sort(key=lambda x:(-x['n'],-x['lift']))
    D['patterns']=dict(taxonomy=_tax['patterns'],candidates=_tax['candidates'],docs=_pd,pairs=_pairs[:60])
    D['meta']['pattern_docs']=len(_pd)
D['bridge_review']=dict(reviewed=BR.get('reviewed'),method=BR.get('method'),n=len(BR['items']),edges_added=bridge_edges,remaining=bridges_total,
    verdicts=dict(collections.Counter(i['verdict'] for i in BR['items'])),
    items=[dict(n=i['near'],f=i['far'],v=i['verdict'],s=i['similarity'],c=i['confidence'],note=i['note'],dir=i.get('direction_note'),
                ev=(i['evidence'][0] if i['evidence'] else None)) for i in BR['items']])
D['leads']=dict(bridges=bridges,bridges_total=bridges_total, dupes=dupes[:80], loadbearing=loadbearing,
                silent_files=silent, files_without_records=len(fw),
                unresolved=[dict(**{'from':i['from_id']},reference=i['reference'],reason=i['verdict']+' review') for i in _residual],
                suggestions=atlas['suggestions'])
D['reach']=dict(per_problem=reach,
                hist={str(k):v for k,v in sorted(collections.Counter(
                    ('u' if r['hop'] is None else min(r['hop'],3)) for r in recs).items(), key=lambda kv:str(kv[0]))},
                anchors=len(anchors), total=len(recs))
D['graph']=dict(components=len(sizes), singletons=sum(1 for v in sizes.values() if v==1),
                largest=max(sizes.values()), edges=len(E), mean_degree=round(2*len(E)/len(recs),3))
D['meta']['n']=len(recs)
D['meta']['session_added']=sum(1 for r in recs if r['id'] in SESSION_IDS)
D['meta']['problem_tags_corrected']=dict(records=_fixed,documents=len(_fix))
D['meta']['references_reviewed']=len(_items)
D['meta']['unresolved_after_review']=len(_residual)
_GA=U+'grid_annotations.json'
if os.path.exists(_GA):
    _g=json.load(open(_GA)); _nodeprob={n['id']:n['problem'] for n in D['synthesis']['nodes']}
    _rp={r['id']:r['pr'] for r in recs}
    for a in _g['annotations']:
        ps={p for i in a.get('records',[]) for p in _rp.get(i,[])}
        if a.get('ladder_target') in _nodeprob: ps.add(_nodeprob[a['ladder_target']])
        a['probs']=sorted(ps)
    _gv=U+'grid_verification.json'; _vmap={}
    if os.path.exists(_gv):
        _vmap={(i['doc'],i['label']):i for i in json.load(open(_gv))['items']}
    for a in _g['annotations']:
        v=_vmap.get((a['doc'],a['label']))
        if v: a['verified']=dict(result=v['result'],observed=v['observed'],through=v['through_t'])
    D['grid']=dict(annotations=_g['annotations'],stats=dict(docs_read=_g['docs_read'],docs_with=_g['docs_with'],skipped=_g['skipped'],
        verified=sum(1 for a in _g['annotations'] if a.get('verified')),mismatched=sum(1 for a in _g['annotations'] if a.get('verified',{}).get('result')=='MISMATCH')))
_UI=U+'uniform_invariants.json'
if os.path.exists(_UI):
    _ui=json.load(open(_UI)); _byid={r['id']:r for r in recs}
    _extra=('quantifier','relation','transfer','note','range')
    _seen=set()
    def _urow(e):
        r=_byid.get(e['id'])
        if r is None:
            # A curated id that no longer resolves is exactly the silent-drop failure this tab
            # exists to surface, so it fails the build rather than vanishing from the view.
            raise SystemExit('uniform_invariants.json cites a record not in the catalog: '+e['id'])
        _seen.add(e['id'])
        return dict(id=e['id'],t=r['t'],s=r['s'],vm=r['vm'],ek=r['ek'],pr=r['pr'],sf=r['sf'],sl=r['sl'],
                    st=r['st'],sc=r['sc'],**{k:e[k] for k in _extra if k in e})
    _bands=[]
    for b in _ui['bands']:
        _gs=[dict(id=g['id'],title=g['title'],blurb=g.get('blurb'),
                  entries=[_urow(e) for e in g['entries']]) for g in b['groups']]
        _cmp=[]
        for c in b.get('comparison',[]):
            _c=dict(c)
            for side in ('rule90','rule30'):
                v=c.get(side)
                if isinstance(v,str) and v in _byid: _c[side+'_title']=_byid[v]['t']
            _cmp.append(_c)
        _bands.append(dict(id=b['id'],title=b['title'],blurb=b['blurb'],comparison=_cmp,groups=_gs,
                           n=sum(len(g['entries']) for g in _gs)))
    _over=[]
    for o in _ui['overclaims']:
        r=_byid.get(o['id'])
        if r is None: raise SystemExit('uniform_invariants.json overclaim id not in catalog: '+o['id'])
        _over.append(dict(o,t=r['t'],s=r['s'],vm=r['vm'],ek=r['ek'],sf=r['sf'],sl=r['sl'],sc=r['sc']))
    D['uniform']=dict(title=_ui['title'],question=_ui['question'],why=_ui['why'],gate=_ui['gate'],
                      curated_by=_ui['curated_by'],review_date=_ui['review_date'],
                      bands=_bands,overclaims=_over,ratio=_ui['ratio'],
                      curated=len(_seen),records=len(recs))
    D['meta']['uniform_curated']=len(_seen)
    print('uniform: %d curated records across %d bands, %d overclaims'%(
        len(_seen),len(_bands),len(_over)))
import sys; sys.path.insert(0,'build'); import next_moves
D['next']=next_moves.build(D)
json.dump(D,open('atlas-data.json','w'),separators=(',',':'))
import os
print('bytes',os.path.getsize('atlas-data.json'))
print('records',len(recs),'anchors',len(anchors))
print('reach',reach)
print('hop hist',D['reach']['hist'])
print('bridges',len(bridges),'dupes',len(dupes),'loadbearing',len(loadbearing),'silent RESULTS files',len(silent))
print('graph',D['graph'])
