"""Right half of the lone-seed Rule 30 orbit at time T, as the seed of the alternating-drive cone, phase matched:
drive 01 if c(T)=0, drive 10 if c(T)=1 (the hypothesis 'c has tail w^inf from T' fixes the phase)."""
import subprocess, sys
def rule30_rows(Tmax):
    R = 1 << Tmax  # position i -> bit i+Tmax
    rows = []
    for t in range(Tmax + 1):
        rows.append(R)
        R = (R << 1) ^ (R | (R >> 1))
    return rows
Tmax = int(sys.argv[1]); H = int(sys.argv[2])
rows = rule30_rows(Tmax)
for T in range(1, Tmax + 1):
    R = rows[T]; off = Tmax
    c = (R >> off) & 1
    bits = ''.join(str((R >> (off + i)) & 1) for i in range(1, T + 1))
    drive = '01' if c == 0 else '10'
    out = subprocess.run(['./cone', '0', str(H), '2000', '20000', 'bits', bits, drive], capture_output=True, text=True).stdout.strip()
    fields = dict(kv.split('=') for kv in out.split()[1:9])
    print(f"T={T:3d} c(T)={c} drive={drive} ones={fields['ones']} period={fields['period']} onset={fields['onset']} seed={bits}")
