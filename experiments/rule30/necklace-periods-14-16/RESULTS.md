# Retained right-cone certificates at periods 14 through 17

Coverage review: 2026-10-17. This report indexes the completed sweep and
certificate receipts already on disk. No SAT search or proof replay was run
for this documentation update. All three prize problems remain open.

## 1. Completed period receipts

| Period | Primitive necklaces | Open inputs to sweep | Fully forced and certified | Previously marked by receipt | Reported new | Residue certificates |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 1161 | 1147 | 18 | 3 | 15 | 177 |
| 15 | 2182 | 2161 | 34 | 3 | 31 | 342 |
| 16 | 4080 | 4058 | 52 | 3 | 49 | 509 |
| 17 | 7710 | 7687 | 91 | 4 | 87 | 867 |

The complete word lists, residue depths and values are in
`certify-14.json`, `certify-15.json`, `certify-16.json` and `certify-17.json`.
These contain 195 distinct word certificates and 1895 residue certificates.
The 182 reported new exclusions are relative to `certify_words.py`'s retained
prior-word filter; they are not a count of independent theorems across the
whole catalog. The input counts use the sweep's separate prior-exclusion
filter, so the two prior counts have different meanings.

## 2. Certificate scope

Each receipt reports `status: pass`, a successful Route B periodic left-column
recursion, one retained RUP replay count for each forced zero-phase residue,
and rejection of the Rule 90, flipped-value and removed-empty-clause controls.
Compressed traces are stored under `certificates/<word>/r<residue>.drup.gz`.
The producer and checker wiring are documented in `certify_words.py`:
cone generation uses the existing cone formula; replay uses the separately
implemented formula builder and RUP checker.

With the established per-word bridge, these certificates exclude the listed
necklaces as eventual center words, at arbitrary onset and for nonzero finite
initial configurations. They do not exclude every necklace of any listed
period. A scan of receipt consistency and artifact existence is not a fresh
independent replay of all proof additions.

## 3. Registration and unfinished work

The directory and initial preregistration name periods 14 through 16; the
retained completed run also includes period 17. The completed summary files
are `cones-r30-14.json` through `cones-r30-17.json`, with matching control-rule
summaries. The period-18 JSONL file has no matching completed summary or
certificate receipt and is not counted as a result. An empty stop marker or
partial producer output supplies no period-18 exclusion.
