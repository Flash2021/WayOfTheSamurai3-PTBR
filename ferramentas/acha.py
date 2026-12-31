# acha.py TERMO [N]: mostra falas JP que contêm TERMO e a tradução PT
import sys,io,os,glob
t=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 4; n=0
for f in sorted(glob.glob('texto/falas/*.tsv')):
    g=os.path.basename(f); pf='texto/pt/'+g
    if not os.path.exists(pf): continue
    P={}
    for l in io.open(pf,encoding='utf-8').read().split('\n'):
        if '\t' in l: i,x=l.split('\t',1); P[int(i)]=x
    for i,l in enumerate(io.open(f,encoding='utf-8').read().split('\n')):
        c=l.split('\t')
        if len(c)>1 and t in c[1]:
            print(g,i,c[1][:50],'=>',P.get(i,'')[:70]); n+=1
            if n>=N: sys.exit()
