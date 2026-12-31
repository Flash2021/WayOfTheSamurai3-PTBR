import os,re,sys,collections
pat=re.compile(rb'(?:[\x00-\xff][\x30\x4e-\x9f\xff]){3,}')
tot=collections.Counter()
for r,ds,fs in os.walk(sys.argv[1]):
    for f in fs:
        p=os.path.join(r,f); d=open(p,'rb').read()
        n=0
        for al in (0,1):
            for m in pat.finditer(d[al:]):
                s=m.group().decode('utf-16le','ignore')
                n+=sum(1 for c in s if '\u3040'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff')
        key=os.path.relpath(r,sys.argv[1])
        tot[key]+=n
for k,v in sorted(tot.items(),key=lambda x:-x[1]): print(v,k)
