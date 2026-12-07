import glob
null={}
for f in glob.glob("out/lz_null_*.txt"):
    for l in open(f):
        n,c=map(int,l.split()); null.setdefault(n,[]).append(c)
def ld(p): return {int(a):int(b) for a,b in (l.split() for l in open(p))}
cen=ld("out/lz_centre.txt"); per=ld("out/lz_centre_perm.txt"); out=0
print("N        centre   perm  null_mean   sd   min    max")
for n in sorted(cen):
    v=null[n]; m=sum(v)/len(v); sd=(sum((x-m)**2 for x in v)/(len(v)-1))**.5
    o=cen[n]<min(v) or cen[n]>max(v); out+=o
    print(f"{n:9d} {cen[n]:8d} {per[n]:7d} {m:10.1f} {sd:5.1f} {min(v):7d} {max(v):7d} {'OUT' if o else ''}")
print("outside null range:",out,"of",len(cen),"; null sequences",len(null[1024]))
