# Mostra um lote para traduzir: python lote.py GRUPO INICIO QTD
import sys
g,a,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
L=open('texto/falas/%s.tsv'%g,encoding='utf-8').read().split('\n')
for i in range(a,min(a+n,len(L))):
    if not L[i]: continue
    c=L[i].split('\t'); print('%d\t%s\t%s\t%s'%(i,c[0].split('#')[0].replace(g,''),c[1],c[2]))
