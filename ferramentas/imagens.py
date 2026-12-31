# Texturas da interface: ler/gravar (DXT5 com mipmaps) e gerar rótulos em PT no estilo do original
import sys,os,io,struct,numpy as np
sys.path.insert(0,os.path.dirname(__file__)); import nifimg
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
FONTE=os.path.join(R,'ferramentas/fontes_img/CormorantGaramond.ttf')
def fonte(tam,peso=700):
    f=ImageFont.truetype(FONTE,tam); f.set_variation_by_axes([peso]); return f
def ler(nif,k):
    b=open(nif,'rb').read(); T=nifimg.achar(b); t=T[k]
    return b,T,t,nifimg.decodifica(b,t).convert('RGBA')
def dxt(im,fmt):
    w,h=im.size; pw,ph=max(4,(w+3)//4*4),max(4,(h+3)//4*4)
    if (pw,ph)!=(w,h):
        c=Image.new('RGBA',(pw,ph),(0,0,0,0)); c.paste(im,(0,0)); im=c
    bb=io.BytesIO(); im.save(bb,'DDS',pixel_format=fmt); d=bb.getvalue()
    assert d[84:88] in (b'DXT5',b'DXT1'),d[84:88]
    return d[128:]
def gravar(b,t,img,fmt='DXT5'):
    b=bytearray(b); M=t['mips']; W,H=M[0][0],M[0][1]
    assert img.size==(W,H)
    for i,(w,h,o) in enumerate(M):
        m=img if i==0 else img.resize((w,h),Image.LANCZOS)
        if fmt=='DXT1': m=m.convert('RGB').convert('RGBA')
        d=dxt(m,fmt)
        fim=M[i+1][2] if i+1<len(M) else t['tot']
        if len(d)!=fim-o: d=d[:fim-o] if len(d)>fim-o else d+b'\0'*(fim-o-len(d))
        b[t['data']+o:t['data']+fim]=d
    return bytes(b)
# ---------- estilo ----------
def estilo(orig,caixa,so_claro=None):
    """Mede o estilo do texto original dentro da caixa: cor do miolo por linha, cor do contorno, espessura."""
    x0,y0,x1,y1=caixa; a=np.asarray(orig.crop(caixa)).astype(np.float32)
    A=a[...,3]; amax=float(A.max()) if A.size else 255.
    esc_alfa=1.0
    if amax<200:   # texto apagado (semitransparente): mede com limiar relativo e guarda a transparência
        M=A>amax*0.8; esc_alfa=amax/255.
    else: M=A>200
    if so_claro=='vermelho': M=M&((a[...,0]-np.maximum(a[...,1],a[...,2]))>50)
    elif so_claro: M=M&(a[...,:3].mean(-1)>so_claro)
    from scipy import ndimage as nd
    er=nd.binary_erosion(M,iterations=2)
    borda=M&~er
    lum=a[...,:3].mean(-1)
    # miolo = pixels opacos e mais claros que o contorno
    mio=er
    cores=[]
    for y in range(a.shape[0]):
        r=M[y]
        if r.sum()>2:
            px=a[y][r][:,:3]; lu=px.mean(1); px=px[lu>=np.percentile(lu,70)]
            cores.append(px.mean(0))
        else: cores.append(None)
    # preenche linhas vazias
    ult=None
    for i in range(len(cores)):
        if cores[i] is None: cores[i]=ult
        else: ult=cores[i]
    ult=None
    for i in range(len(cores)-1,-1,-1):
        if cores[i] is None: cores[i]=ult
        else: ult=cores[i]
    cb=a[borda][:,:3]; cb=cb[cb.mean(1)<np.median(cb.mean(1))+1] if len(cb) else np.zeros((1,3))
    cor_borda=cb.mean(0) if len(cb) else np.array([20,15,10.])
    # espessura do contorno: distância média do miolo claro até a borda
    claro=M&(lum>lum[M].mean()*0.8) if M.any() else M
    lin=np.where(M.any(1))[0]; col=np.where(M.any(0))[0]
    bb=(int(col.min())+x0,int(lin.min())+y0,int(col.max())+x0+1,int(lin.max())+y0+1) if M.any() else caixa
    sombra=(A>10)&(A<=200)
    fora=sombra&~nd.binary_dilation(M,iterations=1)
    fa=fora&(A>40)
    if fa.sum()>5:
        px=a[fa][:,:3]; lu=px.mean(1); cor_brilho=px[lu>=np.percentile(lu,60)].mean(0)
    else: cor_brilho=np.array([0,0,0.])
    C=np.array([c if c is not None else [128,128,128] for c in cores],np.float32)
    C=nd.gaussian_filter1d(C,1.5,axis=0); cores=list(C)
    # linha de base: última linha com cobertura forte (descendentes são finos)
    rs=M.sum(1); forte=np.where(rs>rs.max()*0.3)[0]
    base=int(forte.max())+y0+1 if len(forte) else bb[3]
    return dict(esc_alfa=esc_alfa,cores=cores,cor_borda=cor_borda,cor_brilho=cor_brilho,bbox=bb,y0=y0,base=base,tem_sombra=bool(sombra.sum()>M.sum()*0.15))
def rotulo(tam_img,texto,est,altura=None,alinha='esq',larg_max=None,peso=700,contorno=2,engrossa=0,x=None,cor_fixa=None,sombra=True,cor_borda=None,aperto_min=0.82,brilho=0,forca_brilho=2.6,clareia=1.0,limite_y=None):
    """Desenha o texto com degradê por linha copiado do original, contorno escuro e sombra."""
    W,H=tam_img; bx0,by0,bx1,by1=est['bbox']
    capo=(est['base']-by0) if altura is None else altura   # altura de maiúscula do original
    tam=int(capo*2)
    for _ in range(80):
        f=fonte(tam,peso); hb=f.getbbox('H',stroke_width=engrossa)
        if hb[3]-hb[1]<=capo: break
        tam-=1
    lm=larg_max or (tam_img[0]-8)
    for _ in range(40):   # se precisar apertar demais, diminui a letra
        l,t,r,bm=f.getbbox(texto,stroke_width=engrossa); hh=f.getbbox('H',stroke_width=engrossa)
        if ((r-l)*aperto_min<=lm and (limite_y is None or by0+bm-hh[1]<=limite_y)) or tam<8: break
        tam-=1; f=fonte(tam,peso)
    hb=f.getbbox('H',stroke_width=engrossa)
    tw,th=r-l,bm-t
    camada=Image.new('L',(tw+4*contorno+8,th+4*contorno+8),0)
    ImageDraw.Draw(camada).text((2*contorno+4-l,2*contorno+4-t),texto,font=f,fill=255,stroke_width=engrossa,stroke_fill=255)
    if camada.width-4*contorno-8>lm:  # estreita
        nw=int(lm)+4*contorno+8; camada=camada.resize((nw,camada.height),Image.LANCZOS)
    m=np.asarray(camada).astype(np.float32)/255
    from scipy import ndimage as nd
    bord=nd.grey_dilation(m,size=(2*contorno+1,2*contorno+1)) if contorno else m
    ox=(bx0 if alinha=='esq' else ((bx0+bx1)//2-(camada.width)//2+0) if alinha=='centro' else bx1-camada.width+2*contorno+4) if x is None else x
    if alinha=='esq': ox=bx0-2*contorno-4+contorno
    oy=by0-(hb[1]-t)-2*contorno-4   # topo da maiúscula alinhado ao topo do original
    out=np.zeros((H,W,4),np.float32)
    def cola(arr,cor_fn,alfa):
        h,w=arr.shape
        for yy in range(h):
            Y=oy+yy
            if not(0<=Y<H): continue
            xs=max(0,ox); xe=min(W,ox+w)
            if xe<=xs: continue
            seg=arr[yy,xs-ox:xe-ox]*alfa
            c=cor_fn(Y)
            base=out[Y,xs:xe]
            a0=base[:,3:4]; a1=seg[:,None]
            na=a1+a0*(1-a1)
            base[:,:3]=np.where(na>0,(c*a1+base[:,:3]*a0*(1-a1))/np.maximum(na,1e-6),base[:,:3])
            base[:,3:4]=na
    if brilho:
        gl=np.clip(nd.gaussian_filter(nd.grey_dilation(m,size=(2*contorno+3,2*contorno+3)),brilho)*forca_brilho,0,1)
        cola(gl,lambda Y:est['cor_brilho'],1.0)
    if sombra:
        sh=nd.gaussian_filter(nd.shift(bord,(2,2),order=0),1.2)
        cola(sh,lambda Y:np.array([0,0,0.]),0.6)
    if contorno: cola(bord,lambda Y:(np.array(cor_borda,np.float32) if cor_borda is not None else est['cor_borda']),1.0)
    def cor(Y):
        if cor_fixa is not None: return np.array(cor_fixa,np.float32)
        i=Y-est['y0']; i=min(max(i,0),len(est['cores'])-1); return np.clip(est['cores'][i]*clareia,0,255)
    cola(m,cor,1.0)
    out[...,3]*=255*est.get('esc_alfa',1.0)
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA')
def apaga_letras(img,caixa,limiar=110,cresce=1):
    # tira só as letras claras de cima de um fundo escuro, pintando com a cor do fundo
    from scipy import ndimage as nd
    a=np.asarray(img).astype(np.float32).copy(); x0,y0,x1,y1=caixa; r=a[y0:y1,x0:x1]
    lum=r[...,:3].mean(-1); L=(lum>limiar)&(r[...,3]>100); L=nd.binary_dilation(L,iterations=cresce)
    fundo=np.median(r[~L&(r[...,3]>200)],axis=0) if (~L&(r[...,3]>200)).sum() else np.array([0,0,0,255.])
    r[L]=fundo; a[y0:y1,x0:x1]=r
    return Image.fromarray(a.astype(np.uint8),'RGBA')
def apaga(img,caixa):
    img=img.copy(); ImageDraw.Draw(img).rectangle(caixa,fill=(0,0,0,0)); return img
def comp(img,fundo=(70,90,110)):
    bg=Image.new('RGBA',img.size,fundo+(255,)); bg.alpha_composite(img); return bg.convert('RGB')
def placa(img,caixa,linhas,borda=3,limiar=None,peso=700,entre=0.92):
    """Placa do mapa: apaga as letras escuras com inpaint e escreve as linhas centralizadas."""
    import cv2
    from scipy import ndimage as nd
    a=np.asarray(img.convert('RGBA')).copy(); x0,y0,x1,y1=caixa
    r=a[y0:y1,x0:x1,:3].astype(np.float32); lum=r.mean(-1)
    inner=np.zeros(lum.shape,bool); inner[borda:-borda,borda:-borda]=True
    lim=limiar or (np.median(lum[inner])*0.72)
    L=(lum<lim)&inner
    cor_letra=r[L].mean(0) if L.sum() else np.array([50,40,30.])
    # altura de maiúscula do original (linhas com letra)
    rows=np.where(L.any(1))[0]
    Lm=nd.binary_dilation(L,iterations=1)
    pt=cv2.inpaint(np.ascontiguousarray(a[y0:y1,x0:x1,:3]),Lm.astype(np.uint8)*255,3,cv2.INPAINT_TELEA)
    a[y0:y1,x0:x1,:3]=pt
    W=x1-x0-2*borda-2; H=y1-y0-2*borda-2
    n=len(linhas)
    tam=40
    while tam>6:
        f=fonte(tam,peso); bbs=[f.getbbox(l) for l in linhas]
        hl=max(bb[3]-bb[1] for bb in bbs); wl=max(bb[2]-bb[0] for bb in bbs)
        if wl<=W and hl*n*entre+ (n-1)*1<=H: break
        tam-=1
    out=Image.fromarray(a,'RGBA'); camada=Image.new('L',out.size,0); d=ImageDraw.Draw(camada)
    asc=f.getbbox('H')
    lh=int(round((asc[3]-asc[1])*1.55))  # passo entre linhas
    tot=(asc[3]-asc[1])+(n-1)*lh
    cy=(y0+y1)/2; topo=cy-tot/2
    for i,l in enumerate(linhas):
        bb=f.getbbox(l); w=bb[2]-bb[0]
        d.text(((x0+x1)/2-w/2-bb[0],topo+i*lh-asc[1]),l,font=f,fill=255)
    cor=Image.new('RGBA',out.size,tuple(int(v) for v in cor_letra)+(255,))
    out.paste(cor,(0,0),camada)
    return out
def vertical(img,caixa,texto,**op):
    """Texto girado 90° (lido de cima para baixo): gira, faz o rótulo e volta."""
    x0,y0,x1,y1=caixa; c=img.crop(caixa).rotate(90,expand=True)   # vira horizontal (anti-horário)
    est=estilo(c,(0,0,c.width,c.height))
    op.setdefault('larg_max',c.width-4)
    novo=rotulo(c.size,texto,est,**op).rotate(-90,expand=True)
    base=img.copy(); ImageDraw.Draw(base).rectangle((x0,y0,x1-1,y1-1),fill=(0,0,0,0)); base.alpha_composite(novo,(x0,y0)); return base
def apaga_inpaint(img,caixa,tipo='claro',limiar=110,cresce=1):
    """Apaga só os pixels do texto (claros, ou vermelhos) e reconstrói cor e alfa ao redor (inpaint)."""
    import cv2
    from scipy import ndimage as nd
    a=np.asarray(img.convert('RGBA')).copy(); x0,y0,x1,y1=caixa; r=a[y0:y1,x0:x1].astype(np.int32)
    if tipo=='vermelho': L=(r[...,0]-np.maximum(r[...,1],r[...,2])>50)&(r[...,3]>80)
    else: L=(r[...,:3].mean(-1)>limiar)&(r[...,3]>100)
    L=nd.binary_dilation(L,iterations=cresce).astype(np.uint8)*255
    rgb=cv2.inpaint(np.ascontiguousarray(a[y0:y1,x0:x1,:3]),L,3,cv2.INPAINT_TELEA)
    al=cv2.inpaint(np.ascontiguousarray(np.repeat(a[y0:y1,x0:x1,3:4],3,-1)),L,3,cv2.INPAINT_TELEA)[...,0]
    a[y0:y1,x0:x1,:3]=rgb; a[y0:y1,x0:x1,3]=al
    return Image.fromarray(a,'RGBA')
