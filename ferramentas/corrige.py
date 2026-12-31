# Uso: python corrige.py GRUPO < linhas "i<TAB>texto"   (substitui/adiciona)
import sys
g=sys.argv[1]; p='texto/pt/%s.tsv'%g
P={}
try:
    for l in open(p,encoding='utf-8').read().split('\n'):
        if l.strip(): i,t=l.split('\t',1); P[int(i)]=t
except FileNotFoundError: pass
for l in sys.stdin.read().split('\n'):
    if l.strip(): i,t=l.split('\t',1); P[int(i)]=t
open(p,'w',encoding='utf-8').write(''.join('%d\t%s\n'%(i,P[i]) for i in sorted(P)))
