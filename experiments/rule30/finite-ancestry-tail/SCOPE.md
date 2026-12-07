# Finite ancestry with a fixed right tail

Date: 2026-09-24.

The source atlas already gives finite injectivity, exact outward motion of
both support endpoints, and the maximal finite-ancestry criterion for the
singleton orbit. It also constructs nonseed rows with the seed's right half
and prescribed finite center futures. None of those computations is to be
rerun or extended.

The new question is the exact tradeoff between ancestry depth and a known
right suffix of the actual seed row. If two finite rows differ last at
coordinate b, left permutivity moves their last disagreement to b+1.
This should identify the whole inverse image of a prescribed right tail
after h updates, at every support width, without a census.

For rows with endpoints [-n,n], at least h finite predecessor steps,
and the actual seed's tail on [r,infinity), the proposed count is

```text
2^max(0,n+r-2h-1),        -n <= r <= n, 0 <= h <= n.
```

For r=0 this would give a sharp uniqueness threshold h=floor(n/2).
It should also make the next max(0,n-2h-1) center bits a bijective
parameterization of all these completions. This is a finite-origin
statement, not an assertion of periodicity, aperiodicity, or balance.

Frozen implementation controls: (n,h)=(8,2),(9,2),(18,7),(19,7) for the
new future-word bijection, plus the same n at h=floor(n/2) and at one
step below that threshold. A sharpness witness is obtained by flipping
the cell immediately inside the ancestor's left endpoint and evolving
h times. Its ancestor starts with 10, so it has no finite predecessor.

The all-length result rests on the disagreement-front proof and triangular
left-permutive coding. The small controls check the new formulas and
witnesses with separate packed and scalar implementations. They are not a
new center-column scan or an extension of the old finite-ancestry census.
