# Textos dos .sx:  python sxv.py lote G INI QTD | corrige G (stdin "i<TAB>texto") | verifica [G...]
import sys,os,re,glob; sys.path.insert(0,os.path.dirname(__file__)); import largura as L
LIM={'SetTelopTable':900,'SetSelif':600,'SetTalkSelect':600,'InfoPlate':400}
COD=re.compile(r'%[a-z]\d*|%\d*[a-z]|~c[0-9a-fA-F]{6}')
TU=re.compile(r'\b(tu|te|ti|contigo|teu|tua|teus|tuas|vós|vos)\b',re.I)
JP=re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
def F(g): return [l.split('\t') for l in open('texto/sx/%s.tsv'%g,encoding='utf-8').read().split('\n') if l]
def P(g):
    p='texto/pt_sx/%s.tsv'%g; r={}
    if os.path.exists(p):
        for l in open(p,encoding='utf-8').read().split('\n'):
            if l.strip(): i,t=l.split('\t',1); r[int(i)]=t
    return r
def nl(s): return len(re.findall(r'~n|\\n',s))
def lin(s): return re.split(r'~n|\\n',s)
def checar(g):
    f=F(g); p=P(g); pr=[]
    for i,t in p.items():
        k,src,en,fn=f[i]
        if sorted(COD.findall(src.replace('EN:','')))!=sorted(COD.findall(t)) and sorted(COD.findall(en))!=sorted(COD.findall(t)): pr.append((i,'codigos'))
        if ('~n' in t) and ('\\n' in t): pr.append((i,'mistura ~n e \\n'))
        sep_src='~n' if ('~n' in src or '~n' in en or (fn=='SetTelopTable' and '\\n' not in src+en)) else '\\n'
        if nl(t) and (sep_src not in t): pr.append((i,'quebra deve ser '+sep_src))
        w=max(L.larg(x) for x in lin(t))
        if w>LIM[fn]: pr.append((i,'largura %d>%d'%(w,LIM[fn])))
        if fn=='SetTalkSelect' and nl(t)>nl(en): pr.append((i,'opcao com quebra'))
        if nl(t)>max(2,nl(src),nl(en)): pr.append((i,'linhas demais'))
        if TU.search(t): pr.append((i,'tu/te? '+TU.search(t).group()))
        if JP.search(t): pr.append((i,'japones'))
        if re.search(r'~(?!n|c[0-9a-fA-F]{6})',t): pr.append((i,'~ solto'))
    return f,p,pr
c=sys.argv[1]
if c=='lote':
    g,a,n=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); f=F(g)
    for i in range(a,min(a+n,len(f))):
        k,src,en,fn=f[i]; print('%d\t%s\t%s\t%s\t%s'%(i,k.split('/')[-1].split('#')[0][:-3],fn[3:8],src,en))
elif c=='corrige':
    g=sys.argv[2]; p=P(g)
    for l in sys.stdin.read().split('\n'):
        if l.strip(): i,t=l.split('\t',1); p[int(i)]=t
    os.makedirs('texto/pt_sx',exist_ok=True)
    open('texto/pt_sx/%s.tsv'%g,'w',encoding='utf-8').write(''.join('%d\t%s\n'%(i,p[i]) for i in sorted(p)))
elif c=='verifica':
    gs=sys.argv[2:] or [os.path.basename(x)[:-4] for x in sorted(glob.glob('texto/sx/*.tsv'))]
    for g in gs:
        f,p,pr=checar(g)
        for i,m in pr: print(g,i,m,'|',p[i][:90])
        print('%s: %d/%d, %d problemas'%(g,len(p),len(f),len(pr)))
if c=='reusa':
    # preenche lacunas de G com traduções do mesmo texto-fonte em outros grupos
    M={}
    for x in sorted(glob.glob('texto/sx/*.tsv')):
        h=os.path.basename(x)[:-4]; f=F(h); p=P(h)
        for i,t in p.items(): M.setdefault(f[i][1],t)
    for g in sys.argv[2:]:
        f=F(g); p=P(g); n=0
        for i,r in enumerate(f):
            if i not in p and r[1] in M: p[i]=M[r[1]]; n+=1
        open('texto/pt_sx/%s.tsv'%g,'w',encoding='utf-8').write(''.join('%d\t%s\n'%(i,p[i]) for i in sorted(p)))
        print(g,'reaproveitadas',n)
