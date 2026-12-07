import glob,os
MX=46  # null maximum at 2^18 (1110 runs)
P={}
for R in (30,86,135,149,45,75,89,101,90,150,110,22):
    f=f"out/rules/M_{R}.txt"
    if not os.path.exists(f): continue
    d={}
    for l in open(f):
        j,m=l.split(); d[int(j)-32]=(m if m=="TIMEOUT" else int(m))
    P[R]=d
def refl(a,b):
    bad=[j for j in range(-32,33) if P[a].get(j)!=P[b].get(-j)]
    return bad
print("mirror controls: rule 86 vs reflected 30 differing lines:",refl(86,30)," | 149 vs reflected 135:",refl(149,135))
for R,d in P.items():
    n=len(d); st=[j for j,m in d.items() if m=="TIMEOUT" or m>MX]; to=[j for j,m in d.items() if m=="TIMEOUT"]
    inner=[j for j in d if abs(j)<31]
    sti=[j for j in inner if d[j]=="TIMEOUT" or d[j]>MX]
    print(f"rule {R:3d}: lines {n}, structured {len(st)} (timeouts {len(to)}), interior structured {len(sti)}/{len(inner)}")
    print("    M by j step 2:"," ".join(f"{j}:{d[j]}" for j in range(-32,33,2) if j in d))
