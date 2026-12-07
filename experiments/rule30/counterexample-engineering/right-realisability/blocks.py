"""Block grammar of the one-sided response language (phase 0, n = 64). Writing e = 1^a (0 1^g1) (0 1^g2) ...,
lists the leading-run lengths a and, for each a, the block pairs (g1, g2) absent as the first pair, and the pairs
absent at every later position. Usage: blocks.py"""
import json, collections
import os
d=json.load(open(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','proof-sprint-20261009','track-a','period2','logs','response_language_sat_n64.json'))))
W=d['P']['64']
first=collections.defaultdict(set); later=set(); lead=collections.Counter()
for hw in W:
    e=[1-int(c) for c in hw]
    z=[i for i,x in enumerate(e) if x==0]
    if not z: continue
    a=z[0]; lead[a]+=1
    g=[z[i+1]-z[i]-1 for i in range(len(z)-1)]
    if len(g)>=2: first[a].add((g[0],g[1]))
    for i in range(1,len(g)-1): later.add((g[i],g[i+1]))
print('leading-run lengths',sorted(lead))
allp={(x,y) for x in range(1,5) for y in range(1,5)}
print('pairs never seen anywhere:',sorted(allp-later-set().union(*first.values())))
print('pairs absent after the first block:',sorted(allp-later))
for a in sorted(first): print('lead',a,'first-pair absent:',sorted(allp-first[a]))
