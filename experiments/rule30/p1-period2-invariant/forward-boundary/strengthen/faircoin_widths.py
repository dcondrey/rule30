"""Fair-coin expected maximum of the longest zero run over N independent samples of length M,
for the distinct-trace counts of the streaming census (census_scale_w{W}_M4096.log).
Run from P1: uv run --no-project --with numpy python forward-boundary/strengthen/faircoin_widths.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from faircoin import longest_run_cdf, max_law

F4096 = longest_run_cdf(4096, 65)
F1024 = longest_run_cdf(1024, 65)
# width 28 and 30: distinct-trace hashing is disabled above width 26 for memory
# (census_scale.py, "if W <= 26"), so N is the total seed count 2**width, not a measured
# distinct-trace count; this is an upper bound on N and hence on the expected maximum too.
for width, M, F, N, obs in [
    (16, 4096, F4096, 31779, 26),
    (22, 4096, F4096, 2022886, 30),
    (24, 4096, F4096, 8087019, 34),
    (26, 4096, F4096, 32341063, 44),
    (28, 4096, F4096, 1 << 28, 44),   # N is total seeds, not distinct (see above)
    (30, 1024, F1024, 1 << 30, 35),   # N is total seeds, not distinct (see above)
]:
    G, mean, mode = max_law(F, N)
    print(f"width {width} N={N} M={M}: mean max {mean:.2f}, mode {mode}, "
          f"P(max<={obs}) = {G[obs]:.4f}, P(max>={obs}) = {1.0 - G[obs - 1]:.4f}")
