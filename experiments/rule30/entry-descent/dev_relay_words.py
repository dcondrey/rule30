"""Search all block words w of length l <= 16 with G(w + 2^l u) = w + 2^l G(u) for every even u
(locality: u < 2^8 decides it). Also the period-8 version with G^2 and u ranging over rows whose
zero-phase bit stays 0 for two blocks is not tested here."""
from dev_lib import G

res = {}
for l in range(1, 17):
    found = []
    for w in range(1 << l):
        if all(G(w + (u << l)) == w + (G(u) << l) for u in range(0, 256, 2)):
            found.append(format(w, f"0{l}b")[::-1])
    res[l] = found
    print(l, found)
