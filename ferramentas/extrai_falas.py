# Gera texto/falas/<grupo>.tsv : id \t JP \t EN \t PT  (só falas que a versão inglesa traduziu)
import sys,os,re,json,collections; sys.path.insert(0,os.path.dirname(__file__)); import trans,pack
jpre=re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
def grupo(n): return n if n.startswith('AsEv') else re.sub(r'_\w*$','',n)
def carregar():
    it={n:b for n,b in pack.ler(open('orig/JP/Transition/AsPackFile.l','rb').read())[0]}
    itu={n:b for n,b in pack.ler(open('orig/US/Transition/AsPackFile.l','rb').read())[0]}
    def get(L,name):
        p='orig/%s/Transition/%s.l'%(L,name)
        if os.path.exists(p): return open(p,'rb').read()
        return (it if L=='JP' else itu).get(name)
    nomes=(set(f[:-2] for f in os.listdir('orig/US/Transition'))|set(itu))-{'AsPackFile','DefinitionToseiString'}
    R={}
    for n in sorted(nomes):
        a=get('JP',n); b=get('US',n)
        if not b or len(b)<16 or not a: continue
        sj=trans.ler(a)[2]; su=trans.ler(b)[2]
        R[n]=(sj,su)
    return R
if __name__=='__main__':
    R=carregar(); vistos=set(); G=collections.OrderedDict()
    ordem=sorted(R, key=lambda n:(grupo(n),n))
    for n in ordem:
        sj,su=R[n]
        if len(sj)!=len(su): print('estrutura diferente:',n); continue
        for j,u in zip(sj,su):
            if not jpre.search(j) or jpre.search(u) or j in vistos: continue
            vistos.add(j); G.setdefault(grupo(n),[]).append((j,u,n))
    tot=0
    for g,L in G.items():
        with open('texto/falas/%s.tsv'%g,'w',encoding='utf-8') as f:
            for i,(j,u,n) in enumerate(L):
                esc=lambda s:s.replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t')
                f.write('%s#%d\t%s\t%s\t\n'%(n,i,esc(j),esc(u)))
        tot+=len(L)
    print(len(G),'grupos',tot,'falas')
