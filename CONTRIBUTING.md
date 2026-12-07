# Contributing

Corrections, counterexamples, reproduction failures and questions are welcome. No agreement is needed to report
an error or discuss a result. Open an issue with one of the templates; each asks for the record id or file path,
the commit you read, the command you ran and what you observed.

## What a report needs

- **Where:** a catalog record id (`r30-...`), a file path, or a proof-atlas link. Give the commit hash: files
  change, and a claim is judged against the version you read.
- **What:** the exact statement at issue, quoted.
- **Evidence:** a counterexample, a failing command with its output, or a reference that contradicts the claim.

## Correction policy

Records are never deleted. A wrong claim is corrected in place of being removed, so earlier citations stay
resolvable:

1. The record's status changes (for example `proved` to `refuted` or `retracted`) and a correction record cites
   it, states what was wrong and who reported it.
2. The source document gains a dated correction note at the affected section. The original wording stays
   visible where it was cited in a published manuscript.
3. Reporters are credited by name in the correction record unless they ask not to be.
4. Corrections to a submitted or published manuscript go to the journal as an erratum. The repository records
   the erratum; it does not silently change the submitted text.

Material corrections are listed in the release notes of the next tagged release.

## Generated files

`findings/rule30-findings.jsonl`, `RULE30-STATE-OF-KNOWLEDGE.md` and `rule30-proof-atlas/atlas-data.json` are
generated. Propose changes against the source document a record cites; `make atlas` rebuilds the atlas and
`make verify` checks that the committed copy matches a rebuild.

## Large data

Certificates and enumerations over 256 KB are release artifacts, listed with their sha256 in
`artifacts/MANIFEST.tsv`. `make fetch-artifacts` downloads and verifies them.

## Evidence standards

A finite check establishes its stated finite scope. A solver result names its solver and certificate. A
measurement or extrapolation is not a theorem. Say which of these a contribution is.

Code is licensed under Apache-2.0 and documents and data under CC BY 4.0 (`LICENSE`, `LICENSE-docs`).
Contributions are accepted under the same terms.
