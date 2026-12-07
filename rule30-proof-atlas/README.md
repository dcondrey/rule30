# Rule 30 Proof Atlas

An interactive guide to the results, evidence and open questions in this
repository. All three Wolfram Rule 30 prize problems remain open.

**Hosted copy: <https://dcondrey.github.io/rule30/>**

`geometry.html` is the [geometry lab](https://dcondrey.github.io/rule30/geometry.html):
Rule 30 computed in the browser and re-drawn through 44 mappings (curves, tilings,
lattices, surfaces, simple physical models), with the left, centre and right
readings side by side. Zoom, pan and rotation are shared by the three pictures,
any slider can be swept, and Rule 86, 90, 110, 150 or a fair coin can stand in
for Rule 30 as a control. For ten mappings the fourth panel is a joint
construction fed by Left and Right together, and every picture is ranked
against sixteen fair-coin streams under the same mapping. It is self-contained
and opens from disk. Its pictures
are encodings of the bit streams and are not evidence for any claim here.

Start with the **Proof Frontier** view for the reduction chains, **Records** for
individual claims, and **Audit** for evidence qualifications. The
[state of knowledge](../RULE30-STATE-OF-KNOWLEDGE.md) gives a written overview.

## Reading the evidence

Each record links to its source and, where retained, computational artifacts.
Read its hypotheses, scope, evidence method and remaining obligations together.

- **Status** records the source's claim. A label of `proved` alone is not an
  independent verification; the Audit view identifies numerical evidence,
  missing methods and missing or changed artifacts.
- **Reduction arrows** describe declared logical dependencies. A reduction to
  an open statement does not establish either statement.
- **Ladder reach** counts declared dependency hops, rather than mathematical
  relevance. Missing references make it a lower bound.
- **Catalog coverage** is limited to extracted records. A source document may
  contain additional claims, and inclusion does not mean its proof was checked.
- **Map distance** reflects similarity of record text, not logical implication.
  Exclusion categories are keyword classifications, rather than a curated theorem list.
- **Dates** are source-file first-commit dates where available, rather than
  dates of proof.

Document roles, failure patterns and object tags were assigned by automated
reading with a quoted source line and then spot-checked; the Leads view reports
their measured reliability. The Audit view retains known evidence gaps,
including unavailable archived artifacts.

## Navigation

Press `/` or Ctrl/Cmd-K to search records, documents, patterns and open questions.
Individual items have shareable hash links, including:

- `#problems/node/<node-id>` for a reduction node;
- `#map/rec/<record-id>` for a claim;
- `#next/target/<target-id>` for an open research target.

Source and artifact links on the hosted copy point to this repository. A record
whose source document is not part of the public repository shows the path as
text.

## View locally

From the repository root:

```sh
uv run --no-project python -m http.server 8000 --bind 127.0.0.1 --directory rule30-proof-atlas
```

Open <http://localhost:8000/>. The page loads `atlas-data.json` from the same
directory; opening `index.html` directly with `file://` blocks that request in
most browsers. Web fonts are optional and fall back to system fonts offline.

## Files

| File | Purpose |
|---|---|
| `index.html` | Interactive page |
| `atlas-data.json` | Catalog records and derived navigation data; `meta.n` gives the record count |
| `build/` | The scripts that derive `atlas-data.json` |

The build scripts read catalog inputs that are maintained with the research
tree and are not part of this repository, so they are here to be read rather
than run; this repository carries their output. The claims themselves are also
available as plain JSON lines in [`findings/rule30-findings.jsonl`](../findings/rule30-findings.jsonl).

For corrections or reproduction questions, see [Contributing](../CONTRIBUTING.md).
