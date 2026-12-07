import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from guarded_rw_seam_audit import wedge, text, grammar  # independent (H,E) Boolean kernel
cases = [
 (16, 2, "1122212122122122222121222212122121", "wide"),
 (16, 3, "1111112122211122221212121212122121", "wide"),
 (16, 2, "1222212122122122122122121212122121", "narrow"),
 (16, 3, "1222122212212122212221212121212121", "narrow"),
 (7, 2, "1222121222122122", "narrow"),  # report's four-guard case, control
]
for n, c, ftxt, g in cases:
    f = tuple(map(int, ftxt)); W = f[:n]
    cut = wedge(f, n)
    lead = next((i for i, x in enumerate(cut) if x != c), len(cut))
    seams = {v: text(wedge((v,) + W, n - 1)) for v in (1, 2) if g == "wide" or grammar((v,) + W)}
    print(f"n={n} c={c} {g}: len={len(f)}={2*n+2} pull={f[-3:-1]==(1,2)} "
          f"suffix_hardcore={grammar(f[n:]) if g=='wide' else grammar(f)} cut={text(cut)} "
          f"leading_constant={lead} seams={seams} -> seam-pass={any(s==str(c)*2 for s in seams.values())}")
