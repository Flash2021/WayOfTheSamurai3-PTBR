# Extrai as listas .l (JP e US) para texto/listas/<nome>.tsv: chave \t JP \t EN  (uma linha por string)
import sys,os,io
sys.path.insert(0,os.path.dirname(__file__))
from listas import FORMATOS
def esc(s): return s.replace('\\','\\\\').replace('\r','\\r').replace('\n','\\n').replace('\t','\\t')
for nome,c in FORMATOS.items():
    J=c.ler(open('orig/JP/'+nome,'rb').read()); U=c.ler(open('orig/US/'+nome,'rb').read())
    out=[]
    mj={str(r[0]):r[1] for r in J}
    for r in U:
        k=str(r[0]); js=mj.get(k,['']*len(r[1]))
        for j,s in enumerate(r[1]):
            out.append('%s#%d\t%s\t%s'%(k,j,esc(js[j] if j<len(js) else ''),esc(s)))
    base=nome.split('/')[-1].replace('.l','')
    io.open('texto/listas/%s.tsv'%base,'w',encoding='utf-8').write('\n'.join(out)+'\n')
    print(base,len(J),len(U),len(out))
