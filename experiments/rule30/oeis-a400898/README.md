# A400898: odd weight of the wedge-restricted middle cell

[a400898.txt](a400898.txt) is the self-contained proof note prepared for
the OEIS supporting-file attachment. It defines the wedge restriction and
proves `a(n) == 1 (mod 2)` for every `n>=1`, using a two-to-one triangular
map to obtain `a(n) == a(n-1) (mod 2)`.

The note also proves the degree corollary for the **unrestricted** Rule 30
middle-cell Boolean function: degree `2n-1` for `n>=2`, with degree **2**
at `n=1`. This exception must also appear in the sequence's COMMENTS.
Neither result establishes a claim about eventual periodicity of the
single-seed middle column A051023.

From the repository root, run the dependency-free finite checks:

```sh
uv run --no-project python experiments/rule30/oeis-a400898/verify.py
```

The command checks the pointwise wedge identities, recursion and two-to-one
fibres through `n=10`; compares the submitted program through `n=7`; and
checks unrestricted algebraic normal forms through `n=6`. It also compares
all 32 submitted terms with the retained table, without recomputing its
larger terms. Results and input hashes are written to
[verification.json](verification.json).

These are finite checks of the proof's identities. The all-index theorem
is established by the argument in the attachment, not by extrapolating
the computations. [RESULTS.txt](RESULTS.txt) records the source argument,
editorial history and submission corrections.
