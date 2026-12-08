# AGENTS.md

Guidance for automated agents reading or contributing to this repository.

## What this is

A catalog of results on the three Wolfram Rule 30 Prize Problems. Each record in
`data/research-metadata/rule30_research_db.jsonl` is one statement taken from a source document, with
`source_file`, `source_line`, a provenance hash, a status and the evidence that document reports. The
proof atlas (`rule30-proof-atlas/`, published at https://dcondrey.github.io/rule30/) renders the same data.
None of the three problems is closed here.

## Reading the catalog

- Status is what the source document reports, not an independent verdict. Check `evidence` and, for
  `external: true` records, `verification_level` before relying on a record.
- Cite a record by its `id` and the commit you read. Line numbers are absolute and move when a document is
  edited; the provenance `sha256` says which version of the document the line refers to.
- `RULE30-STATE-OF-KNOWLEDGE.md` is the prose summary; the catalog is the authority for individual claims.

## Reproducing

```
make fetch-artifacts   # large data files, verified against artifacts/MANIFEST.tsv
make verify            # the committed atlas equals a clean rebuild; artifacts match their sha256
```

Python 3.12, standard library only. A green run checks reproducibility of the published files, not the
mathematics they record.

## Contributing

- Corrections, counterexamples and reproduction failures go in an issue using its template. Name the record
  id, the command you ran and the observed result.
- Contributions go under `contrib/<name>/` as described in `CONTRIBUTING.md`. Pull requests that edit
  catalog data, documents or the atlas directly are not merged; the private source tree regenerates them.
- Do not describe any result here as a solution or a prize claim.
