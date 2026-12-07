"""Independent check of the untwisted position-4 fake failure found by r0_recurrent.py 4: lower word W = 1..111..
(period 8, four T'1 toggles, z = 1 exactly at the toggles, v = 0), rho'(0) = 1.  Lap A reads y = rho', lap B reads
y = 1 + rho'; both laps are 8-periodic.  Verified here from the raw track recurrence of PERIOD4_PROOF.md section 2
(mu_j = 0, nu_j = 1, mu_(j-1) = nu_(j-1) = y, mu_(j-2) = nu_(j-2) = z; off T both tracks advance by
d_k(t+1) = d_k(t) + (d_(k-1)(t) OR d_(k-2)(t)); on T they advance and swap), not from gap_automaton.advance:
(a) every step on both laps obeys the recurrence; (b) freeze equality at level j+4 holds at every time on both laps;
(c) (L1) and T'0 -> T'1 hold for W; (d) lap B is not lap A shifted by 4 (so this is not an h-periodic single history),
although e^A_(j+1) + e^B_(j+1) alternates (the first two-lap correlation is satisfied)."""
W = '1..111..'; q = len(W); R = 4
rho = [1]
for t in range(q): rho.append(rho[-1] ^ (W[t] != '.'))
assert rho[q] == rho[0], "even number of toggles"
z = [1 if W[t] == '1' else 0 for t in range(q)]; v = [1 if W[t] == '0' else 0 for t in range(q)]
assert all(not (v[t] and not z[(t + 1) % q]) for t in range(q)) and all(z[t] <= (rho[t] ^ rho[t + 1]) for t in range(q)), "(L1), T'0 -> T'1"
# columns from the printed cycle (levels j+1..j+4, left to right), start state t = 0
A = [("1010", "1110"), ("0001", "0101"), ("0001", "1010"), ("0001", "0101"), ("1010", "0001"), ("1101", "0101"), ("1010", "1010"), ("0101", "0101")]
B = [("1110", "0110"), ("1001", "1001"), ("0111", "0111"), ("1000", "1100"), ("0011", "0110"), ("1001", "0010"), ("1111", "0111"), ("1000", "1000")]
def step(mu, nu, y, zz):
    """one time step of the two tracks over the gap letter (y, z): full columns (levels j-2..j+R) then swap on T."""
    cm = [zz, y, 0] + [int(c) for c in mu]; cn = [zz, y, 1] + [int(c) for c in nu]
    nm = [cm[i] ^ (cm[i - 1] | cm[i - 2]) for i in range(3, 3 + R)]; nn = [cn[i] ^ (cn[i - 1] | cn[i - 2]) for i in range(3, 3 + R)]
    if y or zz: nm, nn = nn, nm
    return ''.join(map(str, nm)), ''.join(map(str, nn))
frz = lambda col: int(col[R - 1] == '0' and col[R - 2] == '0')
for name, lap, ysel in (("A", A, lambda t: rho[t]), ("B", B, lambda t: 1 - rho[t])):
    for t in range(q):
        y = ysel(t); mu, nu = lap[t]
        assert step(mu, nu, y, z[t]) == lap[(t + 1) % q], (name, t)
        assert frz(mu) == frz(nu), (name, t, "freeze inequality")
print(f"lap A gap word {''.join('1' if rho[t] else ('0' if z[t] else '.') for t in range(q))}, lap B gap word {''.join('1' if not rho[t] else ('0' if z[t] else '.') for t in range(q))}: both laps obey the recurrence and freeze equality at level j+4 at every t (untwisted failure-ok cycle)")
eA = [int(A[t][0][0]) ^ int(A[t][1][0]) for t in range(q)]; eB = [int(B[t][0][0]) ^ int(B[t][1][0]) for t in range(q)]
print("e^A_(j+1) + e^B_(j+1) =", ''.join(str(a ^ b) for a, b in zip(eA, eB)), "(alternating: two-lap correlation holds)")
print("lap B == lap A shifted by q/2 = 4:", all(B[t] == A[(t + 4) % q] for t in range(q)), "; lap B == lap A at any shift:", any(all(B[t] == A[(t + s) % q] for t in range(q)) for s in range(q)))
