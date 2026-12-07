# Control-rule filter protocol (2026-09-29)

Repo: the repository root. The filter run reads the repository instructions first and edits no file outside
experiments/rule30/rule90-filter/, writing inside it only the files named for the run. It runs no
appliers, chain scripts, or git commands other than read-only ones, and uses `uv run --no-project python`.
Every computation runs under a timeout; at most 2 processes; nothing over 20 minutes unless backgrounded
with a log in this directory. Total wall-clock under 2.5 hours.

## The filter

Rule 30 is p XOR (q OR r). control_family.json lists every radius-one rule p XOR g(q,r) with a
quiescent zero background (g(0,0)=0) and a speed-one left edge (g(0,1)=1). There are four: Rule 90
(g = r), Rule 150 (g = q XOR r), Rule 210 (g = NOT q AND r, nonlinear) and Rule 30. All four are
left-permutive, preserve finite support, and move the left edge one cell per step. Their singleton
centre columns: Rule 90 is 1 then all zeros, Rule 210 is 1 then all zeros, Rule 150 is all ones.
So for the three controls: P1 is FALSE (centre eventually periodic), P2 is FALSE (density 0 or 1),
and P3 is FALSE (the centre is computable in O(log n) or O(1)).

Consequence. Any lemma whose proof uses only left-permutivity, finite support, the speed-one left
edge, surjectivity, or generic symbolic-dynamics facts holds for all three controls verbatim. Such a
lemma is COLUMN-BLIND: it can be a true and useful component, but it cannot be the step that
separates Rule 30 from a rule whose prize statement is false. A proof route closes a prize statement
only if some step in it FAILS for every control, and that step must be where the OR (specifically
g(1,0)=g(1,1)=1 with g(0,0)=0: the absorbing 1 in the middle-or-right input) is used.

## Classification of a record or step

- HOLDS-VERBATIM: the written argument goes through for Rule 90, 150 and 210 with no change
  (quote the argument's actual hypotheses to justify). Column-blind.
- HOLDS-FOR-SOME: goes through for some controls, fails for others; say which and why (e.g. uses
  nonlinearity but not the absorbing OR: then it holds for 210, fails for 90/150).
- USES-OR: the argument invokes a property that fails for all three controls. Quote the exact
  sentence or line of the source where it enters, and name the property (absorption q OR r = 1
  when q = 1; the no-00000 / no-11 right-trace facts; the specific fold identities; etc.).
- FINITE-ONLY: the record is a finite computation about Rule 30's actual orbit (a census, table,
  certificate). Classify instead whether the SAME computation on Rule 210 would return a
  qualitatively different answer, and if cheap (< 5 minutes), run it: many repository scripts take
  the rule as a table or can be patched by replacing the update line. Report the control result.
- UNCLEAR: say what would decide it.

Evidence standard. Read the source section the record cites (source_file:source_line in the
catalog), not only the catalog text. A classification of USES-OR without a quoted line is not
allowed. If a record's own scope already says it holds for Rule 90, cite that and mark HOLDS-VERBATIM.

## Deliverable format

A Markdown file, impersonal dated third-person prose, no session narration, with: a header stating
the target; a table with one row per record/step (id, classification, where the OR enters or why it
does not, control replay result if any); a section "OR entry point" naming the first step of the
route's intended chain that is USES-OR, or stating that no step is; a section "Verdict" with one of:
  - COLUMN-BLIND ROUTE: no step uses the OR; the route as constituted cannot close its target.
  - OR ENTERS AT <step>: everything before it is column-blind support; the open obligation must
    be attacked at or after this step.
  - OR ENTERS ONLY IN CENSUSES: every all-n statement is column-blind, and the OR appears only in
    finite Rule 30 computations; the route has no candidate all-n mechanism.
Closing summary (<= 400 words): the verdict, the entry-point step with its record id and quoted line,
counts per classification, control replays run with their results, files written.
