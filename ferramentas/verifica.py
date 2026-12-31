# Confere texto/pt/<grupo>.tsv contra texto/falas/<grupo>.tsv
import sys,os,re,glob; sys.path.insert(0,os.path.dirname(__file__)); import largura as L
MAXW=520
COD=re.compile(r'%[a-z]\d*|%\d*[a-z]|~c[0-9a-fA-F]{6}|~n')
TU=re.compile(r'\b(tu|te|ti|contigo|teu|tua|teus|tuas|vós|vos)\b',re.I)
import json
OPC=set(x.replace('\n','\\n') for x in json.load(open(os.path.join(os.path.dirname(__file__),'..','analise','opcoes.json'),encoding='utf-8')))
def carregar(g):
    F=[l.split('\t') for l in open('texto/falas/%s.tsv'%g,encoding='utf-8').read().split('\n') if l]
    P={}
    p='texto/pt/%s.tsv'%g
    if os.path.exists(p):
        for l in open(p,encoding='utf-8').read().split('\n'):
            if not l.strip(): continue
            i,t=l.split('\t',1); P[int(i)]=t
    return F,P
def checar(g,quiet=False):
    F,P=carregar(g); probs=[]
    for i,t in P.items():
        if i>=len(F): probs.append((i,'indice fora')); continue
        jp=F[i][1]
        nj=jp.count('\\n'); nt=t.count('\\n')
        if jp in OPC:
            if nj!=nt: probs.append((i,'OPCOES linhas %d!=%d'%(nj,nt)))
        elif nt>max(2,nj): probs.append((i,'linhas demais %d'%(nt+1)))
        if sorted(COD.findall(jp))!=sorted(COD.findall(t)): probs.append((i,'codigos %s %s'%(COD.findall(jp),COD.findall(t))))
        w=max(L.linhas(t))
        if w>MAXW: probs.append((i,'largura %d'%w))
        if TU.search(t): probs.append((i,'tu/te? '+TU.search(t).group()))
        if re.search('[\u3040-\u30ff\u4e00-\u9fff]',t): probs.append((i,'japones no PT'))
    falta=[i for i in range(len(F)) if i not in P]
    if not quiet:
        for p in probs: print(g,p[0],p[1],'|',P.get(p[0],'')[:80])
    return len(F),len(P),falta,probs
if __name__=='__main__':
    gs=sys.argv[1:] or [os.path.basename(x)[:-4] for x in glob.glob('texto/pt/*.tsv')]
    T=N=0
    for g in gs:
        n,p,falta,probs=checar(g); T+=n; N+=p
        print('%s: %d/%d traduzidas, %d problemas'%(g,p,n,len(probs)))
