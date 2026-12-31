# Gera texto/sx/<grupo>.tsv: textos exibidos dos .sx (JP único por grupo), com EN de referência
# colunas: chave(arquivo#tokens) \t JP \t EN \t função
import sys,os,json,re,collections; sys.path.insert(0,os.path.dirname(__file__)); import sx_func
JP=re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')
DISP={'SetTelopTable','SetSelif','SetTalkSelect','InfoPlate'}
def grupo(f):
    p=f.split('/')
    if p[1]=='scenario': return 'sx_'+p[2]
    return 'sx_'+p[1]
def coletar():
    d=json.load(open('analise/sx_alinhado2.json',encoding='utf-8'))
    rows=[]
    for f,v in d.items():
        if 'Staff_Roll' in f: continue  # créditos não se traduzem
        fu=sx_func.funcoes(open('orig/US/'+f,'rb').read())
        for j,jp,us in v:
            n=fu.get(j)
            if n in DISP: rows.append((f,j,n,jp,us))
    e2j=collections.defaultdict(collections.Counter)
    for f,j,n,jp,us in rows:
        if jp and JP.search(jp) and not JP.search(us): e2j[us][jp]+=1
    out=[]
    for f,j,n,jp,us in rows:
        if jp and JP.search(jp): src=jp
        elif us in e2j: src=e2j[us].most_common(1)[0][0]
        elif JP.search(us): src=us
        else: src='EN:'+us
        out.append((f,j,n,src,us))
    return out
if __name__=='__main__':
    out=coletar(); G=collections.OrderedDict()
    for f,j,n,src,us in out:
        g=grupo(f); G.setdefault(g,collections.OrderedDict())
        if src not in G[g]: G[g][src]=(f+'#'+str(j),us,n)
    os.makedirs('texto/sx',exist_ok=True)
    # preserva traduções já feitas (por texto-fonte)
    velho={}
    for g in G:
        try:
            F=[l.split('\t') for l in open('texto/sx/%s.tsv'%g,encoding='utf-8').read().split('\n') if l]
            for l in open('texto/pt_sx/%s.tsv'%g,encoding='utf-8').read().split('\n'):
                if l.strip(): i,t=l.split('\t',1); velho[(g,F[int(i)][1])]=t
        except FileNotFoundError: pass
    for g,m in G.items():
        with open('texto/sx/%s.tsv'%g,'w',encoding='utf-8') as fo:
            for src,(k,us,n) in m.items():
                e=lambda s:s.replace('\n','\\n')
                fo.write('%s\t%s\t%s\t%s\n'%(k,e(src),e(us),n))
        pt=[(i,velho[(g,src.replace('\n','\\n'))]) for i,src in enumerate(m) if (g,src.replace('\n','\\n')) in velho]
        if pt: open('texto/pt_sx/%s.tsv'%g,'w',encoding='utf-8').write(''.join('%d\t%s\n'%x for x in pt))
        print(g,len(m),len(pt))
