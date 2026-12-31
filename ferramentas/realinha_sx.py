# Corrige o alinhamento JP<->US nos trechos com lacunas (US tem ramos duplicados por idioma de voz)
import sys,os,json; sys.path.insert(0,os.path.dirname(__file__)); import sx,sx_func
DISP={'SetTelopTable','SetSelif','SetTalkSelect','InfoPlate'}
def jp_lista(f):
    p='orig/JP/'+f
    if not os.path.exists(p): return []
    d=open(p,'rb').read(); L,_,_=sx.analisar(d); fu=sx_func.funcoes(d)
    return [(i,L[i][2],fu[i]) for i in sorted(fu) if fu[i] in DISP]
def realinhar(f,v):
    fu=sx_func.funcoes(open('orig/US/'+f,'rb').read())
    S=[r for r in v if fu.get(r[0]) in DISP]
    if not any(r[1] is None for r in S): return v,0,[]
    J=jp_lista(f); jidx={}
    # índice JP de cada texto: usamos a posição pela ordem (texto pode repetir: guardamos a lista)
    # canônico: duplicata de ramo = mesmo EN nos 6 slots anteriores
    can={}
    for a,r in enumerate(S):
        can[a]=a
        for b in range(max(0,a-14),a):
            if S[b][2]==r[2] and can[b]==b: can[a]=b; break
    D=[a for a in range(len(S)) if can[a]==a]
    # mapeamento atual de cada D -> posição em J (pelo texto, em ordem crescente)
    pos=[None]*len(D); last=-1
    for k,a in enumerate(D):
        t=S[a][1]
        if t is None: continue
        for q in range(last+1,len(J)):
            if J[q][1]==t: pos[k]=q; last=q; break
    novo={}; falhas=[]
    k=0
    while k<len(D):
        if pos[k] is not None: k+=1; continue
        e=k
        while e<len(D) and pos[e] is None: e+=1
        l,r=k-1,e   # âncoras
        ok=False
        for _ in range(30):
            jl=pos[l] if l>=0 else -1; jr=pos[r] if r<len(D) else len(J)
            nd=r-l-1; nj=jr-jl-1
            if nd==nj and all(S[D[l+1+t]][3] if False else True for t in range(nd)):
                for t in range(nd): pos[l+1+t]=jl+1+t
                ok=True; break
            # expande para o lado mais curto
            if nj<nd: 
                if l>=0: l-=1
                elif r<len(D): r+=1
                else: break
            else:
                if r<len(D): r+=1
                elif l>=0: l-=1
                else: break
            if l>=0 and pos[l] is None: l-=1
        if not ok: falhas.append((S[D[k]][0],S[D[k]][2]))
        k=e
    m={}
    for k,a in enumerate(D):
        if pos[k] is not None: m[a]=J[pos[k]][1]
    out=[];sx_i={r[0]:a for a,r in enumerate(S)}; mud=0
    for r in v:
        if r[0] in sx_i:
            a=sx_i[r[0]]; jp=m.get(can[a])
            if jp is not None and jp!=r[1]: mud+=1; r=[r[0],jp,r[2]]
        out.append(r)
    return out,mud,falhas
if __name__=='__main__':
    d=json.load(open('analise/sx_alinhado.json',encoding='utf-8'))
    tot=0
    for f in list(d):
        if 'Staff' in f: continue
        o,m,fl=realinhar(f,d[f]); d[f]=o; tot+=m
        if m or fl: print(f,'mudou',m,'falhas',len(fl),fl[:2])
    json.dump(d,open('analise/sx_alinhado2.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print('total',tot)
