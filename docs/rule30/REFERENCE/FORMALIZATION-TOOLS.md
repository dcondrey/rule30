# Formalization tool choices

Date: 2026-09-13.

Lean 4 is the primary proof assistant for this repository. It is already used by `experiments/rule30/Rule30ZeroTail.lean`, and the current local toolchain checks that file with Lean 4.33.1. The repository pins this version in `lean-toolchain` so future sessions use the same kernel and standard library behavior.

Run the current Lean check from the repository root:

```sh
lean experiments/rule30/Rule30ZeroTail.lean
```

The next useful Lean work is not to formalize the large finite computations. Those should remain external certificates with independent checkers. The Lean target is the small logical chain that makes those certificates matter: mortality to period-two exclusion, SEP to period-two exclusion, RW/DLP to SEP, BWH+ to RW/DLP, capacity or repeat-budget bounds to mortality, and the P2 ordered-energy bridge.

## Other proof assistants considered

| Tool | Usefulness here | Recommendation |
|---|---|---|
| Lean 4 | Best fit for the existing repository, executable small definitions, finite Boolean arguments, and readable theorem statements. Existing file already checks. | Use as primary. Formalize reduction edges and small kernels here. |
| Rocq / Coq | Mature, excellent for small inductive/logical proofs. Homebrew now exposes the package as `rocq`; `coq` is an old name. | Keep as a fallback if a collaborator has Coq libraries or if a reduction is easier in Coq. Do not split the current formalization across Lean and Rocq without a specific theorem. |
| Isabelle/HOL | Strong automation for classical HOL and relation reasoning; good for readable math documents. | Useful for an independent audit of a finished reduction, but heavier than needed for the current Lean-first workflow. |
| HOL family | Very small trusted kernels and good fit for simple higher-order logic. | Interesting for ultra-small kernel replay, but ecosystem overhead is not justified yet. |
| Agda | Strong dependent type theory and constructive programming. | Not a good first choice for these finite classical reductions unless a dependently typed encoding becomes central. |
| Idris 2 | Good dependently typed programming language. | Better for certified programs than this proof-audit chain; not recommended now. |

The practical rule is: use Lean for reduction theorems; use Python/C++ checkers for finite certificates; use the witness bank before proposing any new conjecture; consider another assistant only when a concrete theorem or collaborator makes the benefit clear.
