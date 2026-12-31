# Tradução das listas: itens únicos por texto-fonte (JP; ou "EN:" se o JP não tem japonês)
# lv.py lote L INI QTD | lv.py corrige L (stdin i\ttexto) | lv.py verifica [L..] | lv.py auto L
import sys,os,io,re
sys.path.insert(0,os.path.dirname(__file__))
from largura import linhas,W
JPRE=re.compile('[\u3040-\u30ff\u3400-\u9fff\uff01-\uff5e]')
def unicos(L):
    U=[];vis={}
    for l in io.open('texto/listas/%s.tsv'%L,encoding='utf-8').read().split('\n'):
        if not l: continue
        k,j,e=l.split('\t')
        f=j if JPRE.search(j) else 'EN:'+e
        if f not in vis: vis[f]=len(U); U.append([f,e,j,[k]])
        else: U[vis[f]][3].append(k)
    return U
def carrega(L):
    p={}
    fn='texto/pt_listas/%s.tsv'%L
    if os.path.exists(fn):
        for l in io.open(fn,encoding='utf-8').read().split('\n'):
            if l: f,t=l.split('\t',1); p[f]=t
    return p
def grava(L,p):
    U=unicos(L); o=[]
    for f,e,j,ks in U:
        if f in p: o.append(f+'\t'+p[f])
    io.open('texto/pt_listas/%s.tsv'%L,'w',encoding='utf-8').write('\n'.join(o)+'\n')
COD=re.compile(r'%[a-z]\d?|\[%s\]|\\n')
def jpw(s): return [sum(31 if JPRE.search(c) else 16 for c in l) for l in s.replace('\\n','\n').split('\n')]
CAMPO={}
def campo_lim(L):
    if L=='GameText': return {}
    m={}
    for f,e,j,ks in unicos(L):
        for k in ks:
            c=k.split('#')[-1]; m[c]=max(m.get(c,0),max(linhas(e)),max(jpw(j)) if JPRE.search(j) else 0)
    return m
def probs(f,e,j,t,lim_c=None):
    P=[]
    if sorted(re.findall(r'%[a-z]\d?',t))!=sorted(re.findall(r'%[a-z]\d?',e)): P.append('códigos')
    if re.search(r'\b(tu|te|ti|contigo|teu|tua|teus|tuas)\b',t,re.I): P.append('tu/te?')
    sg=sorted(set(c for c in t if c not in W and c not in e))
    if sg: P.append('sem glifo '+''.join(sg))
    if t.count('\\n')>max(e.count('\\n'),j.count('\\n'))+0: P.append('linhas %d>%d'%(t.count('\\n'),max(e.count('\\n'),j.count('\\n'))))
    lt=max(linhas(t)); le=max(linhas(e)) ; lj=max(jpw(j)) if JPRE.search(j) else 0
    if lim_c is None:
        lim=max(le*1.3+20,lj*1.1+8)
    else: lim=lim_c*1.08+8
    if lt>lim and lt>40: P.append('largura %d>%d'%(lt,lim))
    return P
cmd=sys.argv[1]
if cmd=='lote':
    L=sys.argv[2]; a=int(sys.argv[3]); n=int(sys.argv[4]); U=unicos(L); p=carrega(L)
    for i in range(a,min(a+n,len(U))):
        f,e,j,ks=U[i]
        if f in p: continue
        print('%d\t%s\t%s\t%s'%(i,ks[0],j,e))
elif cmd=='corrige':
    L=sys.argv[2]; U=unicos(L); p=carrega(L)
    for l in sys.stdin.read().split('\n'):
        if not l.strip(): continue
        i,t=l.split('\t',1); p[U[int(i)][0]]=t
    grava(L,p)
elif cmd=='auto':  # sem letras: copia o EN
    L=sys.argv[2]; U=unicos(L); p=carrega(L); n=0
    for f,e,j,ks in U:
        if f not in p and not re.search('[A-Za-z\u3040-\u30ff\u3400-\u9fff]',j+e): p[f]=e; n+=1
    grava(L,p); print('auto',n)
elif cmd=='verifica':
    Ls=sys.argv[2:] or [x[:-4] for x in sorted(os.listdir('texto/listas')) if x.endswith('.tsv')]
    for L in Ls:
        U=unicos(L); p=carrega(L); n=0;c=0; CL=campo_lim(L)
        OK=set(io.open('texto/pt_listas/_ok_largura.txt',encoding='utf-8').read().split()) if os.path.exists('texto/pt_listas/_ok_largura.txt') else set()
        for i,(f,e,j,ks) in enumerate(U):
            if f not in p: continue
            c+=1
            lc=max(CL[k.split('#')[-1]] for k in ks) if CL else None
            for x in probs(f,e,j,p[f],lc):
                if x.startswith('largura') and '%s:%d'%(L,i) in OK: continue
                n+=1; print(L,i,x,'|',p[f][:90])
        print('%s: %d/%d, %d problemas'%(L,c,len(U),n))
