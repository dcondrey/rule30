<img src="./assets/logo.png" alt="Rule 30 research logo" width="120" align="left">

<h3>Rule 30 research</h3>
<p><strong>Manuscripts, exact certificates and experiments on the Rule 30 Prize Problems.</strong></p>

<br clear="left">

<!-- Badge palette: metadata #007ec6; standards #6a4c93; label #20232a. -->

<p align="center">
  <a href="https://orcid.org/0009-0003-1849-2963"><img src="https://img.shields.io/badge/ORCID-0009--0003--1849--2963-a6ce39?style=flat-square&amp;labelColor=20232a&amp;logo=orcid&amp;logoColor=white" alt="ORCID"></a>
  <a href="https://arxiv.org/abs/2609.09431"><img src="https://img.shields.io/badge/arXiv-2609.09431-b31b1b?style=flat-square&amp;labelColor=20232a&amp;logo=arxiv&amp;logoColor=white" alt="arXiv 2609.09431"></a>
  <a href="https://oeis.org/A400323"><img src="https://img.shields.io/badge/OEIS-A400323-6a4c93?style=flat-square&amp;labelColor=20232a" alt="OEIS A400323"></a>
  <img src="https://img.shields.io/badge/Lean-4-007ec6?style=flat-square&amp;labelColor=20232a" alt="Lean 4">
  <img src="https://img.shields.io/badge/Rule%2030%20Prize-no%20claim-007ec6?style=flat-square&amp;labelColor=20232a" alt="No claim on the Rule 30 Prize">
</p>

<p align="center">
  <a href="https://dcondrey.github.io/rule30/">Proof atlas</a> &middot;
  <a href="#results">Results</a> &middot;
  <a href="#reading-the-research">Reading the research</a> &middot;
  <a href="#oeis-entries">OEIS</a> &middot;
  <a href="#quick-reproduction">Reproduction</a> &middot;
  <a href="#authorship-and-tools">Authorship</a> &middot;
  <a href="#review-and-corrections">Review</a>
</p>

---

This repository holds manuscripts, counting programs, exact certificates and experimental results for Rule 30, whose local update is

```text
x(t+1,i) = x(t,i-1) XOR (x(t,i) OR x(t,i+1)).
```

The [Rule 30 Prize Problems](https://rule30prize.org/) concern the single-seed center column: its eventual periodicity, limiting color frequencies and computational complexity. This repository does not claim a solution to any of the three problems.

## Results

- **Constant trace.** *Finite Configurations Cannot Generate a Constant Trace in Rule 30* ([arXiv:2609.09431](https://arxiv.org/abs/2609.09431)) was accepted by the *Journal of Cellular Automata* on October 10, 2026. No nonzero finite Rule 30 orbit has an eventually constant column.
- **Excluded periods.** A follow-up manuscript collects excluded eventual periods for the center column: families of periodic words with written proofs, and 651 explicit necklaces excluded by checked certificates.
- **Certificates.** SAT refutations, RUP and DRUP traces and exhaustive enumerations are kept beside the programs that produced them.

## Reading the research

- [State of knowledge](RULE30-STATE-OF-KNOWLEDGE.md): current claims, hypotheses, evidence limits and open obligations.
- [Proof atlas](https://dcondrey.github.io/rule30/): interactive reduction ladders, claim records and evidence classes, each linked to its source ([notes on reading it](rule30-proof-atlas/README.md)).
- [Geometry lab](https://dcondrey.github.io/rule30/geometry.html): the pattern re-drawn as curves, tilings, lattices, surfaces and simple physical models, read from the left, the centre column or the right and compared side by side. The pictures are encodings of the bits, not results.
- [Manuscript guide](docs/papers/README.md): the accepted constant-trace paper and the follow-up.
- [Experiment index](experiments/README.md): routes to individual programs and result reports.
- [Findings table](findings/rule30-findings.jsonl): one JSON record per claim (statement, status, scope, source document and line, checker paths). Statuses are proved, conditional, conjectured, refuted and retracted; the source document gives the argument.

The state document and each result report give the scope of a claim. A complete argument, a solver result and a finite measurement are different kinds of evidence. An arbitrary-input theorem about Rule 30 does not by itself establish a property of the single-seed center column.

## OEIS entries

| Sequence | Status | Source and verification |
|---|---|---|
| [A400323](https://oeis.org/A400323) | Published | OEIS entry |
| A400892 | Draft | [Alternating-boundary trace counts, source and reproduction](experiments/rule30/oeis-a400892/README.md) |
| A400898 | Draft | [Wedge-restricted weight, parity proof and verification](experiments/rule30/oeis-a400898/README.md) |

For A400892, the [portable SAT-based counting program](experiments/rule30/oeis-a400892/a400892_sat.py.txt) is a self-contained copy of the original generator. It uses CaDiCaL through `python-sat`. The recorded computation reaches n = 60.

For A400898, the [proof attachment](experiments/rule30/oeis-a400898/a400898.txt) proves odd weight for every n >= 1. Its degree corollary includes the exception at n = 1: the unrestricted center function has degree 2 there, and degree 2n-1 for n >= 2.

## Quick reproduction

From the repository root, with Python and `uv` installed:

```sh
# A400892: portable generator, independent small-n checks and saved-data comparison.
uv run --no-project --with python-sat python -B \
  experiments/rule30/oeis-a400892/verify_submission.py

# A400898: check the self-similarity and parity identities used in the proof.
uv run --no-project python -B experiments/rule30/oeis-a400898/verify.py
```

These are bounded checks; neither command recomputes the large recorded experiments. The experiment directories document longer runs, dependencies and verification limits. Individual experiments may require a SAT solver, NumPy, a compiler or the pinned Lean toolchain.

## Authorship and tools

The research questions, the choice of problems and the conclusions drawn are the author's. Computational and editorial assistance from AI tools was used in parts of the work, and each manuscript states this where it applies. No tool is credited with mathematical responsibility. Exact claims name the script, certificate or enumeration that checks them, and the state document records which claims rest only on a finite measurement.

## Review and corrections

Corrections, counterexamples and reproduction failures are welcome as issues. Include the exact claim, file or commit, command, and observed result.

## Citing

[`CITATION.cff`](CITATION.cff) gives the citation for the constant-trace paper. For an individual claim, cite its record id from the findings table or the proof atlas together with the commit read.

## Author

David L. Condrey, [ORCID 0009-0003-1849-2963](https://orcid.org/0009-0003-1849-2963).
