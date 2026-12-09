import collections
import re

NEGATIVE = 'negative_result'
OPEN_TARGET_KINDS_EXCLUDED = {'prize', 'control', 'consequence'}
CONSTRAINTS = (
    "CONSTRAINTS\n"
    "- Read retained arguments and certificates and verify their artifact fingerprints before relying on them. Reuse completed checks; rerun only when a changed dependency, failed check or specific unresolved concern requires it. Do not repeat or extend frozen censuses.\n"
    "- Keep results in a directory of their own, experiments/rule30/{slug}/ (RESULTS-{slug}.md plus scripts and logs), so the catalog can cite them by path.\n"
    "- A claim is 'proved' only with an exhaustive or machine-checked certificate and a control that fails when the claim is false. Otherwise say conjectured or computed.\n"
    "- Finite data is not a uniform proof: state the range checked and never extrapolate past it.\n"
    "- Report what is proved, what is refuted, what is still open, and which ladder statement changed."
)


def _full(s):
    """An instruction the reader has to execute. Never cut."""
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def _short(s, n):
    # A context field may be cut, but the cut says so: a bare '…' gave a reader
    # no way to tell a field that ended from one that ran three times as long,
    # and the kill scopes and DO FIRST lines were being read as complete.
    s = _full(s)
    if len(s) <= n:
        return s
    cut = s[:n].rstrip()
    return f"{cut}… [+{len(s) - len(cut)} characters not shown, read the source]"


def _killed_claim(r):
    return _full((r.get('evidence_details') or {}).get('refuted_claim'))


def _cascade(nodes, edges, seed_ids):
    base = {n['id'] for n in nodes if n['status'] == 'proved'}
    proved = set(base) | set(seed_ids)
    joint = collections.defaultdict(list)
    for e in edges:
        if e['kind'] == 'joint_component_of':
            joint[e['to_id']].append(e['from_id'])
    changed = True
    while changed:
        changed = False
        for e in edges:
            a, b, k = e['from_id'], e['to_id'], e['kind']
            if k == 'sufficient_for' and a in proved and b not in proved:
                proved.add(b); changed = True
            elif k == 'equivalent_to':
                if a in proved and b not in proved:
                    proved.add(b); changed = True
                if b in proved and a not in proved:
                    proved.add(a); changed = True
        for b, comps in joint.items():
            if b not in proved and all(c in proved for c in comps):
                proved.add(b); changed = True
    return proved - base - set(seed_ids)


def build(D):
    syn = D['synthesis']
    nodes = {n['id']: n for n in syn['nodes']}
    edges = syn['edges']
    routes = {r['id']: r for r in D['routes']}
    route_node = collections.defaultdict(list)
    for n in syn['nodes']:
        if n.get('route'):
            route_node[n['route']].append(n['id'])
    recs = {r['id']: r for r in D['records']}
    P = D.get('patterns') or {}
    tax = {t['id']: t for t in P.get('taxonomy', [])}
    pdocs = P.get('docs', [])
    doc_by = {d['d']: d for d in pdocs}
    cls_by = {c['d']: c for c in D.get('doc_classes', [])}

    def att_ids(d):
        out = set()
        for t in d['att']:
            out.add(t)
            for nid in route_node.get(t, []):
                out.add(nid)
        return out

    prizes = {n['id'] for n in nodes.values() if n['kind'] == 'prize'}

    # ---- group open statements into targets (one per route, else one per node)
    groups = collections.OrderedDict()
    for n in syn['nodes']:
        if n['status'] == 'proved' or n['kind'] in OPEN_TARGET_KINDS_EXCLUDED:
            continue
        key = n['route'] if n.get('route') else n['id']
        groups.setdefault(key, []).append(n['id'])

    targets = []
    for key, ids in groups.items():
        rt = routes.get(key)
        casc = {i: _cascade(syn['nodes'], edges, {i}) for i in ids}
        rep = max(ids, key=lambda i: (len(casc[i] & prizes), len(casc[i])))
        n = nodes[rep]
        closes = casc[rep]
        hits_prize = sorted(closes & prizes) or ([rep] if rep in prizes else [])
        partial_to = sorted({e['to_id'] for i in ids for e in edges if e['from_id'] == i and e['kind'] == 'partial_case'})
        closes_list = [nodes[c]['title'] for c in sorted(closes) if nodes[c]['kind'] not in ('control',)]
        payoff = (12 if hits_prize else 0) + 2 * len(closes_list) + len(partial_to)

        idset = set(ids) | ({key} if rt else set())
        tried = [d for d in pdocs if att_ids(d) & idset or (att_ids(d) & set(ids))]
        node_recs = [recs[r] for i in ids for r in nodes[i].get('records', []) if r in recs]
        for r in node_recs:
            d = doc_by.get(r['sf'])
            if d and d not in tried:
                tried.append(d)
        neg = [d for d in tried if d['role'] == NEGATIVE]
        # A dead lever attached to the node is one whatever role its document
        # carries: doc roles missed every refutation landed against an
        # already-classified results file, which is where they mostly land. This
        # repo spells a dead lever three ways and all three are field-derived. A
        # record can be 'refuted'; a record carrying a counterexample is 'proved'
        # when the counterexample IS the result; and a proved negative written as
        # a finite or solver check is indistinguishable from a positive one by any
        # field the extractor fills, so it declares the lever it kills in
        # refuted_claim and that declaration is the third spelling.
        killed = sorted((r for r in node_recs
                         if r['s'] == 'refuted' or r.get('ek') == 'counterexample' or _killed_claim(r)),
                        key=lambda r: r.get('dt') or '', reverse=True)
        # Counted per document, not per tagged quote: one results file that names
        # the same failure six times is one attempt that failed that way, and the
        # quote count let a single long document dominate a target's tags.
        def _per_doc(kind):
            return collections.Counter(pid for d in tried
                                       for pid in {p['id'] for p in d['pat'] if tax.get(p['id'], {}).get('kind') == kind})
        killers = _per_doc('failure_mode')
        methods = _per_doc('method')
        active = [(k, c) for k, c in killers.most_common() if c >= 2][:5]

        support_ids = list(rt['support']) if rt else []
        proved_support = [recs[r] for r in support_ids if r in recs and recs[r]['s'] == 'proved']
        proved_support += [r for r in node_recs if r['s'] == 'proved' and r not in proved_support]
        # A node target scored closure 0 whatever it carried, because only a route
        # was read here. That floored tractability for all 24 of them, kept every
        # one in the front lane, and made a success criterion landed on a node
        # invisible to the ordering the campaign runs by. The three components are
        # the same ones the route supplies, read off the ladder instead: the node's
        # own criterion, a declared negative control into it, and a closure
        # certificate offered as the method for it.
        if rt:
            closure = bool(rt.get('success')) + bool(rt.get('controls')) + bool(rt.get('closure_certificate'))
        else:
            into = [e for e in edges if e['to_id'] in idset]
            closure = (bool(n.get('success'))
                       + any(e['kind'] == 'negative_control' for e in into)
                       + any(e['from_id'] == 'closure_certificates' for e in into))
        ps = len(proved_support)
        traction = 0 if ps == 0 else 1 if ps <= 2 else 2 if ps <= 5 else 3
        kill = min(3, len(active))
        tract = closure + traction - kill
        score = max(0, tract + 1) * (1 + payoff)
        lane = 'route' if (rt and closure >= 2) else 'front'

        target = dict(
            id=key, node=rep, nodes=ids, problem=n['problem'], route=bool(rt),
            title=(rt['title'] if rt else n['title']), status=n['status'], kind=n['kind'],
            payoff=dict(prize=hits_prize, closes=closes_list, partial=[nodes[p]['title'] for p in partial_to], points=payoff),
            feas=dict(closure=closure, closure_of=3, traction=traction, proved_support=ps, kill=kill,
                      tried=len(tried), negative=len(neg), killed=len(killed)),
            killers=[dict(id=k, n=c) for k, c in active],
            score=score, tractability=tract, lane=lane, untried=(len(tried) == 0), tried_docs=[d['d'] for d in tried],
        )
        target['prompt'] = _target_prompt(target, n, rt, nodes, edges, tried, neg, active, tax, node_recs, killed, closes_list, partial_to, hits_prize)
        targets.append(target)

    # Lane is whether a statement belongs to a route, not whether it has a
    # success criterion, so sorting on it first put a score-5 route above a
    # score-105 node that carries one. The score already contains closure.
    targets.sort(key=lambda t: (-t['score'], -t['payoff']['points'], t['lane'] != 'route'))
    lane_n = collections.Counter()
    for i, t in enumerate(targets):
        t['rank'] = i + 1
        lane_n[t['lane']] += 1
        t['lane_rank'] = lane_n[t['lane']]

    ideas = dict(
        transfer=_transfer(targets, pdocs, tax, cls_by),
        bridges=_bridges(D, nodes, route_node),
        survivors=_survivors(pdocs, tax, nodes, route_node, targets),
        untried=[dict(id=t['id'], title=t['title'], problem=t['problem'], rank=t['rank']) for t in targets if t['untried']],
        candidates=_candidates(P, tax),
    )
    tests = _tests(pdocs, tax)
    return dict(targets=targets, ideas=ideas, tests=tests, constraints=CONSTRAINTS)


def _target_prompt(t, n, rt, nodes, edges, tried, neg, active, tax, node_recs, killed, closes_list, partial_to, hits_prize):
    slug = re.sub(r'[^a-z0-9]+', '-', t['title'].lower()).strip('-')[:40]
    L = [f"TASK: {t['title']} ({t['problem']}, ladder statement '{n['title']}', currently {n['status']})", ""]
    L.append("TARGET: " + (rt['target'] if rt else n['statement']))
    if rt and rt.get('unlocks'):
        L.append("WHAT IT UNLOCKS: " + _short(rt['unlocks'], 500))
    if hits_prize:
        L.append("IF IT HOLDS: it establishes " + ', '.join(nodes[p]['title'] for p in hits_prize) + " by declared sufficiency or equivalence.")
    elif closes_list:
        L.append("IF IT HOLDS: it also closes " + ', '.join(closes_list) + " (declared sufficiency or equivalence). It does not by itself settle the prize.")
    elif partial_to:
        L.append("IF IT HOLDS: it is a partial case of " + ', '.join(nodes[p]['title'] for p in partial_to) + ", not a proof of it.")
    L.append("")
    if rt:
        if rt.get('known'):
            L.append("ESTABLISHED (re-verify before relying): " + _short(rt['known'], 900))
        if rt.get('missing'):
            L.append("STILL MISSING: " + _short(rt['missing'], 700))
        if rt.get('next_action'):
            L.append("DO FIRST: " + _full(rt['next_action']))
        if rt.get('success'):
            L.append("SUCCESS MEANS: " + _full(rt['success']))
        # A route target renders route fields only, so the closure condition on
        # each rung the route covers reached no prompt. t['nodes'] is exactly
        # the rungs this route groups, and a rung's criterion is narrower than
        # the route's target: print each one alongside it.
        for i in t['nodes']:
            rung = nodes[i]
            if rung.get('success') and rung['success'] != rt.get('success'):
                L.append(f"SUCCESS MEANS FOR THE RUNG '{rung['title']}' ({rung['status']}): " + _full(rung['success']))
        if rt.get('controls'):
            L.append("CONTROLS TO REPRODUCE BEFORE ANY CLAIM: " + _full(rt['controls']))
    else:
        L.append("STATEMENT: " + _short(n['statement'], 700))
        if n.get('scope'):
            L.append("SCOPE: " + _short(n['scope'], 400))
        if n.get('missing'):
            L.append("STILL MISSING: " + _short(n['missing'], 700))
        if n.get('next_action'):
            L.append("DO FIRST: " + _full(n['next_action']))
        preds = [(e['kind'], nodes[e['from_id']]['title'], nodes[e['from_id']]['status']) for e in edges if e['to_id'] == n['id']]
        if preds:
            L.append("DECLARED INPUTS: " + '; '.join(f"{k.replace('_', ' ')} from '{ti}' ({st})" for k, ti, st in preds))
        if n.get('success'):
            L.append("SUCCESS MEANS: " + _full(n['success']))
        else:
            L.append("NO SUCCESS CRITERION IS RECORDED. First write one that a finite certificate or a control can falsify, then attack it.")
    L.append("")
    if t['untried']:
        L.append("HISTORY: no pattern-classified document is tied to this statement. Start by finding the nearest proved statement in the ladder and the tool that produced it; do not assume the problem is hard or easy.")
    else:
        # Both numbers are narrower than they sound and were read as totals. `tried`
        # ranges over the pattern-classified documents only, and the negative count
        # is the document's role, which a refutation landed in a file classified for
        # something else does not move. READ FIRST below is the unrestricted list.
        line = (f"HISTORY: pattern-classified documents on this statement: {t['feas']['tried']}, "
                f"of them negative results by document role: {t['feas']['negative']}")
        if killed:
            line += f"; attached records killing a lever whatever their document's role: {len(killed)}"
        L.append(line + ".")
        for d in neg[:5]:
            L.append(f"- {d['d']}: {_short(d['lesson'], 260)}")
    if killed:
        L.append("")
        L.append("LEVERS ALREADY KILLED ON THIS STATEMENT. If your approach reduces to one of these it is already dead; read the kill's own scope before deciding it does not:")
        for r in killed[:6]:
            L.append(f"- {r['t']} ({r.get('dt') or 'undated'}). {_short(r['st'], 300)}")
            # The record names the dead lever itself where it has one; the
            # statement is the proof and can run hundreds of words before saying
            # what stopped working.
            claim = _killed_claim(r)
            if claim:
                L.append(f"  WHAT IS DEAD: {claim}")
            if r.get('sc'):
                # Uncapped: the line above tells the reader to read this scope
                # before deciding their approach is not the dead one, and a
                # quarter of a scope cannot settle that.
                L.append(f"  SCOPE OF THE KILL: {_full(r['sc'])}")
    if active:
        L.append("")
        L.append("APPROACHES HERE HAVE DIED TO THESE MECHANISMS. Before writing any proof, state for your approach whether each test fires; if one does, change the approach or stop:")
        for k, c in active:
            tt = tax[k]
            L.append(f"- {tt['name']} ({c} documents). TEST: {_full(tt['test'])} EVADED ONLY BY: {_full(tt['evades_or_limits'])}")
    files = []
    if rt:
        files += rt.get('sources', [])
    # Newest first: the old slice took catalog order and capped at three, which
    # dropped every source added after a node's first three records.
    files += [r['sf'] for r in killed]
    files += [r['sf'] for r in sorted(node_recs, key=lambda r: r.get('dt') or '', reverse=True)]
    files += [d['d'] for d in neg[:4]]
    seen = []
    for f in files:
        if f and f not in seen:
            seen.append(f)
    if seen:
        L.append("")
        L.append("READ FIRST (paths from the repository root 13-rule30):")
        L += [f"- {f}" for f in seen[:8]]
    if node_recs:
        # The short reading list cannot carry every newly attached result.
        # Keep a complete, deduplicated evidence index in the generated prompt
        # so an update never disappears behind the eight-document preview.
        L.append("")
        L.append("ATTACHED CATALOG EVIDENCE (read each record's scope; these are not all proofs of the target):")
        indexed = set()
        for r in node_recs:
            if r['id'] in indexed:
                continue
            indexed.add(r['id'])
            L.append(f"- [{r['id']}] {r['t']} ({r.get('s', 'status in catalog')}); {r['sf']}")
    L.append("")
    L.append(CONSTRAINTS.format(slug=slug))
    return '\n'.join(L)


def _open_target_of(doc, targets_by_node):
    return [targets_by_node[a] for a in doc['att'] if a in targets_by_node]


_OBJ_NORM = lambda o: ' '.join((t[:-1] if len(t) > 3 and t.endswith('s') and not t.endswith('ss') else t) for t in re.findall(r'[a-z0-9]+', o.lower()))
_GENERIC_OBJ = re.compile(r'rule ?(30|90)|left.permutiv|cent(er|re) column|cellular automat|lone seed|single seed|eca\b')


def _doc_objs(cls_by, path):
    c = cls_by.get(path)
    return {_OBJ_NORM(o) for o in (c.get('obj') or [])} if c else set()


def _transfer(targets, pdocs, tax, cls_by):
    method_docs = collections.defaultdict(list)
    method_rungs = collections.defaultdict(set)
    for d in pdocs:
        if d['st'].get('proved', 0) < 1:
            continue
        for p in d['pat']:
            if tax.get(p['id'], {}).get('kind') == 'method':
                method_docs[p['id']].append(d)
                method_rungs[p['id']].update(d['att'])
    used = {t['id']: {p['id'] for d in pdocs if d['d'] in set(t['tried_docs']) for p in d['pat']} for t in targets}
    out = []
    for m, docs in method_docs.items():
        breadth = len(method_rungs[m])
        if breadth < 3 or breadth > 12 or len(docs) < 3:
            continue
        m_objs = set().union(*[_doc_objs(cls_by, d['d']) for d in docs]) - {''}
        m_objs = {o for o in m_objs if not _GENERIC_OBJ.search(o)}
        for t in targets:
            if m in used[t['id']] or t['untried']:
                continue
            t_objs = set().union(*[_doc_objs(cls_by, x) for x in t['tried_docs']]) - {''}
            shared = sorted(m_objs & t_objs)
            if not shared:
                continue
            best = max(docs, key=lambda d: d['st'].get('proved', 0))
            out.append(dict(method=m, name=tax[m]['name'], target=t['id'], target_title=t['title'], problem=t['problem'],
                            breadth=breadth, wins=len(docs), shared=shared[:4], example=best['d'],
                            example_lesson=_short(best['lesson'], 240), test=_short(tax[m]['test'], 240), rank=t['rank']))
    out.sort(key=lambda x: (-len(x['shared']), -x['breadth'], x['rank']))
    per = collections.Counter(); pm = collections.Counter(); res = []
    for x in out:
        if per[x['target']] >= 2 or pm[x['method']] >= 2:
            continue
        per[x['target']] += 1; pm[x['method']] += 1
        res.append(x)
    return res[:14]


def _bridges(D, nodes, route_node):
    doc_prob = {}
    for c in D.get('doc_classes', []):
        ps = set()
        for a in c['att']:
            nid = a['t'] if a['t'] in nodes else (route_node.get(a['t']) or [None])[0]
            if nid:
                ps.add(nodes[nid]['problem'])
        doc_prob[c['d']] = ps
    out = []
    for o in D.get('objects', []):
        pass
    reg = collections.defaultdict(lambda: collections.defaultdict(set))
    norm = lambda s: ' '.join((t[:-1] if len(t) > 3 and t.endswith('s') and not t.endswith('ss') else t) for t in re.findall(r'[a-z0-9]+', s.lower()))
    names = {}
    for c in D.get('doc_classes', []):
        for o in c.get('obj') or []:
            k = norm(o)
            names.setdefault(k, o)
            for p in doc_prob.get(c['d'], ()):
                reg[k][p].add(c['d'])
    for k, byp in reg.items():
        if len(byp) >= 2:
            total = len(set().union(*byp.values()))
            if total < 3 or total > 30 or _GENERIC_OBJ.search(k):
                continue
            out.append(dict(object=names[k], problems={p: sorted(ds)[:4] for p, ds in sorted(byp.items())},
                            counts={p: len(ds) for p, ds in sorted(byp.items())}, total=total))
    out.sort(key=lambda x: -min(x['counts'].values()) * 10 - x['total'])
    return out[:12]


def _survivors(pdocs, tax, nodes, route_node, targets):
    open_nodes = {i for t in targets for i in t['nodes']}
    open_nodes |= {t['id'] for t in targets}
    out = []
    for d in pdocs:
        if d['n'] < 1 or not d['pat']:
            continue
        tie = [a for a in d['att'] if a in open_nodes]
        if not tie:
            continue
        if any(tax.get(p['id'], {}).get('kind') == 'failure_mode' for p in d['pat']):
            continue
        st = d['st']
        if st.get('proved', 0) < 1 or st.get('refuted', 0) or st.get('retracted', 0):
            continue
        out.append(dict(doc=d['d'], role=d['role'], lesson=_short(d['lesson'], 260), bears_on=tie[:3],
                        proved=st.get('proved', 0), other=sum(v for k, v in st.items() if k != 'proved'),
                        methods=[p['id'] for p in d['pat']][:3]))
    out.sort(key=lambda x: (-x['proved'], x['other']))
    return out[:14]


def _candidates(P, tax):
    out = []
    for c in P.get('candidates', []):
        out.append(dict(id=c['id'], name=c['name'], kind=c['kind'], definition=_short(c['definition'], 420),
                        docs=[e['doc'] for e in c['examples']], n=len(c['examples'])))
    out.sort(key=lambda x: -x['n'])
    return out


def _tests(pdocs, tax):
    tot = collections.Counter()
    for d in pdocs:
        for k, v in d['st'].items():
            tot[k] += v
    allr = sum(tot.values()) or 1
    bad = lambda st: st.get('refuted', 0) + st.get('retracted', 0)
    base_bad = (tot['refuted'] + tot['retracted']) / allr
    rows = []
    for tid, t in tax.items():
        ds = [d for d in pdocs if any(p['id'] == tid for p in d['pat'])]
        n = sum(d['n'] for d in ds) or 1
        rows.append(dict(id=tid, name=t['name'], kind=t['kind'], docs=len(ds),
                         bad=round(sum(bad(d['st']) for d in ds) / n, 3),
                         proved=round(sum(d['st'].get('proved', 0) for d in ds) / n, 3)))
    rows.sort(key=lambda r: -r['bad'])
    return dict(rows=rows, base_bad=round(base_bad, 3), base_proved=round(tot['proved'] / allr, 3), n_records=allr)
