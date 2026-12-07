# Pre-registration: the corrected token set of charge inequality (12) at n = 17, 18

Date: 2026-09-16, written before the run. Script: `charge-injection/injection_tokens.py`
(new; `injection_probe.py` and its log are left untouched so the earlier record stays
reproducible). Independent checker: `crosscheck/charge-injection/`.

## Statement under test

`RESULTS-CHARGE-INJECTION-PROBE.md` section 2 matched forced steps `j < run_c(W)` to
positions `i` with `W_i = 2` and `i in D_j` (single-flip dependency, forced prefix held
fixed). At `n = 17` the tight word `1 22 (12)^7` has ten steps and nine `2`s, so that
matching cannot saturate; inequality (12) supplies one credit for `22` (`c = 2`) and three
credits (`c = 3`). The corrected statement is

```text
(R-universal)  m_2(W) >= run_2(W) - [22 occurs in W],   m_2(W) >= run_3(W) - 3,
```

where `m_2(W)` is the maximum matching of steps into `2`-positions of `D_j`, and the credits
are universal tokens (adjacent to every step), which is exactly the count in (12). A second
reading, weaker than (12) when `22` occurs more than once,

```text
(R-factor)     tokens = 2-positions  +  one token per occurrence of 22, adjacent to step j
               iff either position of that occurrence lies in D_j  (+ 3 universal at c = 3),
```

is reported alongside.

## Gate

At `n = 8..16` the new script reproduces `injection_probe_n8-16.log`: `min(m_2 - run)` is
`0` at every `n` for `c = 2` and `-1, -3, -1, 0, 0, 0, 0, 0, 0` for `c = 3`, and the mean
`|D_j|` agrees to one decimal. The checker in `crosscheck/charge-injection/` recomputes
`D_j` from its own triangle recurrence and its own matching routine and must agree with the
script on every word at `n = 8..18` before any sentence about `n = 17, 18` is trusted.

## Kill

Any hard-core `W` with `n <= 18` violating (R-universal). Then the single-flip dependency
graph cannot carry (12)'s charge even with its credits, (12)'s token set is wrong for a
matching proof, and the inequality needs a different proof shape. The kill is plausible:
the greedy rules fall short of the run by 3 at `n = 17` and 1 at `n = 18`, and the maximum
matching has not been computed there.

## Expected outputs

True: `min(m_2 + credit - run) >= 0` at `n = 17, 18`, both `c`; the list of words where the
credit is used (`m_2 < run`), with `run`, `m_2`, `#2`, number of `22` occurrences. (R-factor)
reported as a second column. Nothing here proves (12).

## Cost

`F(19) + F(20) = 4181 + 6765` words, each `run x n` single-flip endpoint rebuilds; about
15 min single-core, run with at most four worker processes.
