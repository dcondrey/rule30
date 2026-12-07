"""Mirror-only last step of the atlas build: list source paths the repository does not carry as git files,
so the page shows them as text instead of dead links, and drop them from the searchable coverage list.
A path counts as carried only if it exists in the tree and not a release artifact (artifacts/MANIFEST.tsv),
so the result is the same before and after `make fetch-artifacts`. Run from rule30-proof-atlas/.
The private tree carries every path and never runs this step.
"""
import json
import os
import re

ROOT = '..'
ATLAS = 'atlas-data.json'
PATHLIKE = re.compile(r"^(?:docs|experiments|contrib|data|scripts|runs|pipeline-evidence|rule30_pipeline|rule30_pipeline|rule30-proof-atlas)/[^\n]{1,300}$|^[A-Za-z0-9._-]+\.(?:md|json|jsonl|py|txt)$")

released = set()
manifest = os.path.join(ROOT, 'artifacts', 'MANIFEST.tsv')
if os.path.exists(manifest):
    with open(manifest) as fh:
        released = {line.split('\t', 1)[0] for line in fh if line.strip() and not line.startswith('path\t')}


def carried(path):
    return path not in released and os.path.exists(os.path.join(ROOT, path))


atlas = json.load(open(ATLAS))
seen = set()


def collect(v):
    if isinstance(v, str):
        if PATHLIKE.match(v):
            seen.add(v)
    elif isinstance(v, list):
        for x in v:
            collect(x)
    elif isinstance(v, dict):
        for k, x in v.items():
            collect(k)
            collect(x)


collect(atlas)
withheld = sorted(q for q in seen if not carried(q))
coverage = atlas.get('repository_coverage') or {}
if 'documents' in coverage:
    coverage['documents'] = [d for d in coverage['documents'] if carried(d['path'])]
atlas['meta']['withheld_sources'] = withheld
print('atlas: withheld source paths:', len(withheld), 'coverage documents kept:', len(coverage.get('documents', [])))
json.dump(atlas, open(ATLAS, 'w'), separators=(',', ':'))
