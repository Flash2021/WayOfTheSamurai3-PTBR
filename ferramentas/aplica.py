# Monta saida/US.bra com o PT-BR (não toca no jogo). Base: backup/US.bra (original).
import sys,os,io,re,glob,json,struct,zlib,collections
sys.path.insert(0,os.path.dirname(__file__))
import bra,trans,pack,sx,sx_func,listas
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); os.chdir(R)
JP=re.compile(r'[\u3040-\u30ff\u3400-\u9fff]')
JPL=re.compile('[\u3040-\u30ff\u3400-\u9fff\uff01-\uff5e]')
un=lambda s:s.replace('\\n','\n').replace('\\t','\t').replace('\\\\','\\')
AVISOS=collections.Counter(); EXEMPLOS=collections.defaultdict(list)
def aviso(t,ex):
    AVISOS[t]+=1
    if len(EXEMPLOS[t])<5: EXEMPLOS[t].append(ex)
# ---------- falas (Transition) ----------
def dic_falas():
    D={}
    for f in glob.glob('texto/falas/*.tsv'):
        g=os.path.basename(f)
        F=[l.split('\t') for l in io.open(f,encoding='utf-8').read().split('\n') if l]
        P={}
        for l in io.open('texto/pt/'+g,encoding='utf-8').read().split('\n'):
            if l: i,t=l.split('\t',1); P[int(i)]=t
        for i,c in enumerate(F):
            if i in P: D[un(c[1])]=un(P[i])
    return D
def extra(nome):
    P={}
    for l in io.open('texto/pt_extra/%s.tsv'%nome,encoding='utf-8').read().split('\n'):
        if l: i,t=l.split('\t',1); P[int(i)]=un(t)
    return P
def pt_trans(nome,dj,du,D):
    sj=trans.ler(dj)[2]; su=trans.ler(du)[2]
    if nome=='AsRonin_05':
        P=extra('AsRonin_05'); mapa=lambda i:i if i<3 else i+6
        PJ={sj[k]:v for k,v in P.items() if k<len(sj)}
        novo=[]
        for i,u in enumerate(su):
            j=mapa(i)
            if j in P: novo.append(P[j])
            elif j<len(sj) and sj[j] in PJ: novo.append(PJ[sj[j]])
            elif j<len(sj) and sj[j] in D: novo.append(D[sj[j]])
            elif j<len(sj) and JP.search(sj[j]): aviso('AsRonin_05 sem PT',sj[j]); novo.append(u)
            else: novo.append(u)
        return trans.gravar(du,novo)
    if len(sj)!=len(su): aviso('estrutura diferente',nome); return None
    novo=[];mud=False
    for j,u in zip(sj,su):
        if JP.search(j) and not JP.search(u):
            if j in D: novo.append(D[j]); mud=True
            else: aviso('fala sem PT',(nome,j)); novo.append(u)
        elif JP.search(u):
            # o inglês (e o francês) deixaram em japonês: conteúdo de teste/sem uso; traduz se tiver
            if u in D: novo.append(D[u]); mud=True
            else: AVISOS['(info) japonês deixado pelo inglês, mantido']+=1; novo.append(u)
        else: novo.append(u)
    return trans.gravar(du,novo) if mud else None
# ---------- DefinitionToseiString ----------
def pt_tosei(du):
    n,fl=struct.unpack_from('<HH',du,0); base=struct.unpack_from('<I',du,12)[0]
    a=du[base:]; pos=0; S=[]
    while pos<len(a):
        e=pos
        while e+1<len(a) and a[e:e+2]!=b'\0\0': e+=2
        S.append(a[pos:e].decode('utf-16le')); pos=e+2
    P=extra('DefinitionToseiString')
    novo=[P[2] if k==0 else P[k+34] for k in range(len(S))]
    # a tabela US aponta para 0 e 0x3a: mantém a 1ª string com 28 caracteres
    novo[0]=novo[0][:28].ljust(28)
    out=b''.join(s.encode('utf-16le')+b'\0\0' for s in novo)
    assert out[:0x3a][-2:]==b'\0\0' and len(novo[0])==28
    return du[:base]+out
# ---------- retângulos dos títulos (UI/UV/UIChipUVMT.l) ----------
def uv_titulos():
    """Cada registro tem 8 floats: largura, altura, u0, v0, u1, v1, x, y. Nos títulos (u0=v0=0, altura 64) o inglês
    mostra só parte da textura (u1<1 ou v1<1), ajustada ao texto em inglês: abre para a textura inteira."""
    d=bytearray(open('orig/US/UI/UV/UIChipUVMT.l','rb').read()); n=0
    for i in range(len(d)//32):
        w,h,u0,v0,u1,v1,x,y=struct.unpack_from('<8f',d,i*32)
        if u0==0 and v0==0 and h==64 and w>=128 and (u1<1 or v1==0.875) and round(w/u1) in (256,512):
            struct.pack_into('<8f',d,i*32,round(w/u1),h,0,0,1,1,x,y); n+=1
        elif u0==0 and v0==0 and h==64 and w==128 and u1==1 and v1==0.875:
            struct.pack_into('<8f',d,i*32,w,h,0,0,1,1,x,y); n+=1
    print('retângulos de título abertos:',n)
    return {'US\\UI\\UV\\UIChipUVMT.l':bytes(d)}
# ---------- listas ----------
def pt_listas():
    out={}
    for nome,c in listas.FORMATOS.items():
        base=nome.split('/')[-1].replace('.l','')
        P={}
        for l in io.open('texto/pt_listas/%s.tsv'%base,encoding='utf-8').read().split('\n'):
            if l: f,t=l.split('\t',1); P[f]=t
        T=[l.split('\t') for l in io.open('texto/listas/%s.tsv'%base,encoding='utf-8').read().split('\n') if l]
        M={}
        for k,j,e in T:
            f=j if JPL.search(j) else 'EN:'+e
            if 'ID:'+k in P: M[k]=un(P['ID:'+k])   # troca só desta entrada (texto japonês repetido em outras telas)
            elif f in P: M[k]=un(P[f])
            elif re.search('[A-Za-z\u3040-\u30ff\u3400-\u9fff]',j+e): aviso('lista sem PT',(base,k,e))
        U=c.ler(open('orig/US/'+nome,'rb').read())
        for r in U:
            for jx in range(len(r[1])):
                k='%s#%d'%(r[0],jx)
                if k in M: r[1][jx]=M[k]
        out['US\\'+nome.replace('/','\\')]=c.gravar(U)
    return out
# ---------- scripts .sx ----------
DISP={'SetTelopTable','SetSelif','SetTalkSelect','InfoPlate'}
def pt_sx():
    import extrai_sx_texto as X
    rows=X.coletar()  # (f,j,n,src,us)
    PT={}
    for f in glob.glob('texto/sx/*.tsv'):
        g=os.path.basename(f)[:-4]
        F=[l.split('\t') for l in io.open(f,encoding='utf-8').read().split('\n') if l]
        p='texto/pt_sx/%s.tsv'%g
        if not os.path.exists(p): continue
        for l in io.open(p,encoding='utf-8').read().split('\n'):
            if l.strip(): i,t=l.split('\t',1); PT[(g,F[int(i)][1])]=t
    porarq=collections.defaultdict(list)
    for f,j,n,src,us in rows: porarq[f].append((j,src,us))
    out={}
    for f,itens in porarq.items():
        d=open('orig/US/'+f,'rb').read(); L,h,mg=sx.analisar(d)
        assert sx.montar(L,h,mg)==d,f
        g=X.grupo(f); mud=False
        for j,src,us in itens:
            t=PT.get((g,src.replace('\n','\\n')))
            if t is None: aviso('sx sem PT',(f,src)); continue
            x=L[j]
            if x[0]!=0x22 or x[1]!='val': aviso('sx token inesperado',(f,j,x[:2])); continue
            if x[2]!=us: aviso('sx texto diferente',(f,j,x[2][:30],us[:30])); continue
            x[2]=un(t) if '\\n' in t else t; mud=True
        if mud: out['US\\'+f.replace('/','\\')]=sx.montar(L,h,mg)
    return out
# ---------- montagem ----------
def montar(saida='saida/US.bra'):
    D=dic_falas(); NOVO={}
    # fonte, interface
    NOVO['US\\Font\\FontTexture.nif']=open('fonte/FontTexture.nif','rb').read()
    NOVO['US\\Font\\FontDatabase.l']=open('fonte/FontDatabase.l','rb').read()
    NOVO['US\\UI\\NameInput.l']=open('saida_extra/NameInput.l','rb').read()
    for f in glob.glob('saida_img/UI/*.nif'): NOVO['US\\UI\\'+os.path.basename(f)]=open(f,'rb').read()
    NOVO.update(pt_listas())
    NOVO.update(uv_titulos())
    # falas soltas e do pacote
    def orig_jp(n):
        p='orig/JP/Transition/%s.l'%n
        return open(p,'rb').read() if os.path.exists(p) else JPK.get(n)
    JPK={n:b for n,b in pack.ler(open('orig/JP/Transition/AsPackFile.l','rb').read())[0]}
    for p in sorted(glob.glob('orig/US/Transition/*.l')):
        n=os.path.basename(p)[:-2]
        if n=='AsPackFile': continue
        du=open(p,'rb').read()
        if n=='DefinitionToseiString': NOVO['US\\Transition\\%s.l'%n]=pt_tosei(du); continue
        dj=orig_jp(n)
        if not dj or len(du)<16: continue
        r=pt_trans(n,dj,du,D)
        if r: NOVO['US\\Transition\\%s.l'%n]=r
    itens,hd,nomes=pack.ler(open('orig/US/Transition/AsPackFile.l','rb').read()); ni=[]
    for n,b in itens:
        k='US\\Transition\\%s.l'%n
        if k in NOVO: ni.append((n,NOVO[k])); continue
        dj=orig_jp(n); r=pt_trans(n,dj,b,D) if (dj and len(b)>=16) else None
        ni.append((n,r if r else b))
    NOVO['US\\Transition\\AsPackFile.l']=pack.gravar(ni,hd,nomes)
    NOVO.update(pt_sx())
    usados=grava_bra('backup/US.bra',saida,NOVO)
    falt=set(NOVO)-usados
    print('arquivos trocados:',len(usados),'| sem lugar no .bra:',sorted(falt))
    for t,n in AVISOS.items(): print('AVISO',t,n,EXEMPLOS[t])
    # GL.bra (pacote só da versão PC): menu do título, modo de tela e idioma em imagem
    gl={'US\\LangSprites.nif':open('saida_extra/GL/US/LangSprites.nif','rb').read()}
    u=grava_bra('backup/GL.bra',os.path.join(os.path.dirname(saida),'GL.bra'),gl)
    assert u==set(gl),u
    # executável: textos dos menus de PC (opções, sair, salvar/carregar)
    import exe_pt
    exe_pt.main('backup/WayOfTheSamurai3.exe',os.path.join(os.path.dirname(saida),'WayOfTheSamurai3.exe'))
def grava_bra(src,saida,NOVO):
    """Grava o .bra: o original fica intacto (byte a byte) e os arquivos trocados + o índice novo
    vão no fim; o cabeçalho passa a apontar para o índice novo. Assim o instalador só leva a cauda
    (<nome>_remendo.bin = u64 tamanho original + 16 bytes de cabeçalho + cauda)."""
    ents,_,_=bra.ler_toc(src); TAM=os.path.getsize(src)
    os.makedirs(os.path.dirname(saida) or '.',exist_ok=True)
    cauda=bytearray(); toc=bytearray(); usados=set()
    for e in ents:
        off,cs,us=e['off'],e['cs'],e['us']
        if e['name'] in NOVO:
            d=NOVO[e['name']]; usados.add(e['name'])
            c=zlib.compressobj(6,zlib.DEFLATED,-15); z=c.compress(d)+c.flush()
            off=TAM+len(cauda); cauda+=struct.pack('<IIII',len(d),len(z),0,6)+z; cs,us=len(z),len(d)
        nb=e['name'].encode('cp932')
        toc+=struct.pack('<IIIIHHI',e['a'],e['b'],cs,us,len(nb),e['fl'],off)+nb
    tp=TAM+len(cauda); cauda+=toc
    cab=struct.pack('<4sIII',b'PDA\0',2,tp,len(ents))
    rem=saida[:-4]+'_remendo.bin'
    open(rem,'wb').write(struct.pack('<Q',TAM)+cab+bytes(cauda))
    import shutil
    shutil.copyfile(src,saida+'.tmp')
    with open(saida+'.tmp','r+b') as fo:
        fo.write(cab); fo.seek(TAM); fo.write(cauda)
    if os.path.exists(saida): os.remove(saida)
    os.rename(saida+'.tmp',saida)
    print(os.path.basename(saida),'remendo: %.1f MB'%(len(cauda)/1e6))
    return usados
if __name__=='__main__': montar()
