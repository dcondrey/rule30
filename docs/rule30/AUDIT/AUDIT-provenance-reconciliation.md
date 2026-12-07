# Provenance reconciliation, 2026-10-05

Four consistency checks over the catalog and its recorded artifacts, with what was found and what was done. None changes a mathematical statement or a status.

## 1. Recorded artifact digests

At the start of the pass 159 recorded artifact entries, in 53 files, carried a digest that differed from the file in the tree. Of those, 118 entries belonged to documents and receipts edited editorially in this pass (wording and relative links, no mathematical change) and were restamped together with the source digests embedded in 43 receipts. The remaining entries, in 14 files, had mismatched since before the pass and were each traced to a historical version of the file and restamped for these reasons:

- eleven JSON files (`experiments/rule30/p3-actual-orbit-decoder-causality.json`, `p3-aggregate-affine-blocks.json`, `p3-b-two-channel-block.json`, `p3-chaotic-query-control.json`, `p3-conjugated-defects.json`, `p3-core-decimation-pairs.json`, `p3-decimation-window.json`, `p3-digit-action-obstruction.json`, `p3-digit-pair-renormalization.json`, `p3-dyadic-sections.json`, `p3-global-newton.json`): each record matched the version of 2026-09-17 (commit 404307ce); a later commit of the same day reformatted the files to canonical JSON, and the parsed content of the current files equals the parsed content of the version each record matched;
- `p3-newton-error-wedge.json`: the same reformatting plus one renamed key in `source_hashes` (the document moved to `docs/rule30/RESULTS-p3/`);
- `p3_rise_chain_transparency.py`: document path constants updated for the 2026-09-17 reorganisation;
- `experiments/rule30/singleton-secant-observability/RESULTS.md`: section 12 appended on 2026-10-04.

## 2. Run evidence whose artifacts are not retained

Seven `run_evidence` entries (renamed from `pipeline_evidence`) name result files under `runs/pipeline-release-recovery/` that are not present in the tree: `b9cafb0e27086145` (results/ce2662ba...), `r30-cap18-joint-three-closed` (results/d4a12c5d...), `r30-cap18-joint-four-open` (results/7f69b3f0...), `r30-rw-defect-exact-correction` (gates/f12ca376...), and `r30-rw-run-erasure-padding` (results/7dde47ac..., results/1a0df372...). The entries carry the file digests, so a retrieved copy can be checked; the claims they support rest on the cited documents and exact finite computations, not on these files alone. Entries naming `rule30_pipeline/` modules refer to the verification code that produced the run output; that code is not part of the published tree.

## 3. Pattern-view anchors

`data/research-metadata/pattern_assignments.json` quotes source text at a recorded line. 1,310 of its quotes were checked; 1,195 sat on their recorded line, most of the rest are quotes that wrap across lines (valid, since the quote begins on the recorded line), and the few that had moved were relocated by `experiments/rule30/repair_pattern_anchors.py`. Two quotes join excerpts with an ellipsis or drop bold markers and keep their correct line. One entry whose document no longer exists was removed.

## 4. Links

665 relative links in Markdown pointed at documents moved by the 2026-09-15 and 2026-09-17 reorganisations. Each was rewritten to the unique file of that name; the 71 ambiguous and 33 absent targets (mostly mathematics inside parentheses) were left unchanged.
