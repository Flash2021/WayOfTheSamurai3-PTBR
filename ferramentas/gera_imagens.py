# Gera as texturas da interface em PT: saida_img/UI/<arquivo>.nif + prévias em saida_img/previa/
import sys,os
sys.path.insert(0,os.path.dirname(__file__)); import imagens as I
from PIL import Image,ImageDraw
R=I.R; ORIG=os.path.join(R,'orig/US/UI'); OUT=os.path.join(R,'saida_img/UI'); PV=os.path.join(R,'saida_img/previa')
os.makedirs(OUT,exist_ok=True); os.makedirs(PV,exist_ok=True)
# rótulos que ocupam a textura inteira: (arquivo, índice, texto, opções)
LOJA=dict(contorno=1,cor_borda=(150,140,120),sombra=False,peso=700,engrossa=1)
SIMPLES=[
 ('HomeUI.nif',0,'Futon',{}),('HomeUI.nif',1,'Espadas',{}),('HomeUI.nif',2,'Armário',{}),
 ('HomeUI.nif',3,'Acessórios',{}),('HomeUI.nif',4,'Editar',{}),('HomeUI.nif',6,'Cofre',{}),
 ('HomeUI.nif',7,'Itens',{}),('HomeUI.nif',8,'Peças',{}),
 ('ShopUI.nif',0,'Armas',LOJA),('ShopUI.nif',1,'Acessórios',LOJA),('ShopUI.nif',2,'Ferreiro',LOJA),
 ('ShopUI.nif',3,'Comida',dict(LOJA,alinha='centro')),('ShopUI.nif',4,'Mascate',LOJA),('ShopUI.nif',5,'Mercado',LOJA),
 ('ShopUI.nif',6,'Loja DLC',LOJA),
 ('SelectDataUI.nif',1,'Nome',{}),('SelectDataUI.nif',4,'Aparência',{}),('SmithUI.nif',0,'Nome da Arma',{}),
 ('StatusUI.nif',8,'Itens',{}),('StatusUI.nif',9,'Mapa',{}),('StatusUI.nif',10,'Perfil',{}),
 ('StatusUI.nif',11,'Opções',{}),('StatusUI.nif',12,'Situação',{}),('StatusUI.nif',16,'Salvar',{}),
]
# rótulos dentro de atlas: (arquivo, índice, [(caixa a apagar, texto, opções), ...])
G=dict(brilho=3,contorno=1)
TIT=dict(contorno=0,sombra=True)
ATLAS=[
 ('GameUI.nif',1,[((180,85,348,152),'Início',G),((360,85,548,152),'Falhou',G),
                  ((822,78,1016,140),'Sucesso',G),((680,308,764,334),'COSTAS',dict(contorno=0,sombra=False,fundo='letras',cresce=2)),
                  ((462,436,512,474),'Mon',dict(tipo='fonte_jogo',larg_max=31,cor=(42,32,32),cor_borda=(210,182,144)))]),  # "Mon": o jogo recorta na largura do "Yen" do inglês (tinta até x=501); letras da fonte do próprio jogo, como o "Yen"
 ('GameOverUI.nif',0,[((0,108,70,158),'Morte',dict(contorno=0,sombra=False)),((70,108,140,158),'Morte',dict(contorno=0,sombra=False)),
                      ((139,174,214,224),'Morte',dict(contorno=0,sombra=False))]),
 ('ToseiUI2.nif',0,[((40,6,212,62),'Que pena',dict(fundo='claro',cresce=3)),((20,64,236,130),'É pra já!',dict(fundo='claro',cresce=3)),
                    ((4,134,252,210),'Muito bem!!',dict(fundo='claro',cresce=3))]),
 ('ToseiUI2.nif',1,[((0,2,256,68),'Eiyaa!',dict(fundo='claro',cresce=3,alinha='centro'))]),
 ('StatusUI.nif',7,[((290,80,468,126),'Técnicas Dominadas',dict(fundo='vermelho',cresce=1,contorno=1)),
                    ((76,142,256,188),'Técnicas Dominadas',dict(fundo='vermelho',cresce=1,contorno=1))]),
 ('StatusUI.nif',13,[((56,912,104,948),'Sim',{}),((196,912,290,948),'Normal',{}),((382,912,436,948),'Não',{}),
                     ((684,879,732,915),'Sim',{}),((846,879,900,915),'Não',{}),((524,921,620,957),'Invertido',{}),
                     ((290,950,392,990),'Dinheiro',{}),((954,921,1010,954),'Vida',{})]),
 ('StatusUI.nif',14,[((0,0,284,50),'Técnicas Aprendidas',{}),((284,0,410,44),'Resultados',{}),((0,52,282,110),'Técnicas Lidas',{}),
                     ((284,48,412,94),'Avaliação',{}),((284,94,412,152),'Forja',{}),((0,112,224,174),'Registros',{}),
                     ((0,180,326,248),'Grau de Samurai',{}),((0,248,258,312),'Espadas',{}),((0,312,156,358),'Armas Criadas',{}),
                     ((159,312,482,382),'Detalhes da Arma',{}),((0,360,162,414),'Voz',{})]),
 ('SelectDataUI.nif',2,[((20,0,142,42),'Inglês',dict(alinha='centro')),((10,43,148,84),'Japonês',dict(alinha='centro')),
                        ((186,0,512,66),'Personagem',{})]),
 ('TitleUI.nif',3,[((0,358,452,402),'APERTE START',dict(TIT,alinha='centro')),((462,358,916,402),'APERTE START',dict(TIT,alinha='centro',brilho=3,forca_brilho=1.5)),
                   ((958,358,1184,390),'Apagar Dados Salvos',dict(TIT,alinha='centro')),((958,391,1184,427),'Apagar Dados Salvos',dict(TIT,alinha='centro')),
                   ((74,406,222,438),'Novo Jogo',dict(TIT,alinha='centro')),((360,404,512,440),'Novo Jogo',dict(TIT,alinha='centro')),
                   ((650,406,802,438),'Continuar',dict(TIT,alinha='centro')),((938,427,1094,461),'Continuar',dict(TIT,alinha='centro')),
                   ((32,439,256,471),'Conteúdo Extra',dict(TIT,alinha='centro')),((756,476,978,508),'Conteúdo Extra',dict(TIT,alinha='centro'))]),
 ('StatusUI_Map.nif',0,[((216,0,252,158),'Destino',dict(tipo='vertical')),((214,158,252,326),'Local Atual',dict(tipo='vertical',larg_max=150))]),
 ('StatusUI_MapWorld.nif',0,[((84,33,135,58),['Estrada'],dict(tipo='placa')),((240,15,312,54),['Castelo','Amana'],dict(tipo='placa')),
   ((446,73,503,113),['Cidade','Omiki'],dict(tipo='placa')),((8,146,81,185),['Castelo','Minori'],dict(tipo='placa')),
   ((182,180,291,211),['Kuchihagahara'],dict(tipo='placa')),((374,292,451,335),['Aldeia','Takatane'],dict(tipo='placa')),
   ((54,328,117,367),['Posto de','Controle'],dict(tipo='placa')),((214,342,277,385),['Vila do','Pouso'],dict(tipo='placa')),
   ((220,457,285,498),['Deixar','Amana'],dict(tipo='placa'))]),
]
def carregar():
    D={}
    for f,k,*_ in SIMPLES+ATLAS:
        if f not in D: D[f]=open(os.path.join(ORIG,f),'rb').read()
    return D
def fonte_jogo(im,novo,caixa,tx,larg_max,cor,cor_borda,contorno=2):
    """Rótulo com as letras da fonte do próprio jogo (FontTexture), na altura e posição da tinta original."""
    import numpy as np, fonte
    from scipy import ndimage as nd
    if not hasattr(fonte_jogo,'F'):
        b,A=fonte.ler_tex(os.path.join(ORIG,'../Font/FontTexture.nif')); cab,E=fonte.ler_db(os.path.join(ORIG,'../Font/FontDatabase.l'))
        fonte_jogo.F=(A.astype(np.float32)/15,{chr(e[0]):e[1:] for e in E})
    A,G=fonte_jogo.F
    m=np.concatenate([A[G[c][1]:G[c][1]+32,G[c][0]:G[c][0]+G[c][2]] for c in tx],1)
    r=np.where(m.max(1)>0.3)[0]; cl=np.where(m.max(0)>0.05)[0]; m=m[3:27,cl.min():cl.max()+1]  # altura de maiúscula da fonte
    x0,y0,x1,y1=caixa; a=np.asarray(im)[y0:y1,x0:x1]; ys,xs=np.where(a[...,3]>60)
    ty0,ty1,tx0=y0+ys.min()+contorno,y0+ys.max()-contorno,x0+xs.min()+contorno
    h=ty1-ty0+1; w=min(larg_max,int(m.shape[1]*h/m.shape[0]))
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((w,h),Image.LANCZOS)).astype(np.float32)/255
    P=contorno+1; M=np.zeros((h+2*P,w+2*P),np.float32); M[P:P+h,P:P+w]=m
    B=nd.grey_dilation(M,size=(2*contorno+1,2*contorno+1))
    out=np.asarray(novo).astype(np.float32).copy(); oy,ox=ty0-P,tx0-P
    reg=out[oy:oy+M.shape[0],ox:ox+M.shape[1]]
    for camada,c in ((B,cor_borda),(M,cor)):
        al=camada[...,None]; a0=reg[...,3:4]/255; na=al+a0*(1-al)
        reg[...,:3]=np.where(na>0,(np.array(c)*al+reg[...,:3]*a0*(1-al))/np.maximum(na,1e-6),reg[...,:3]); reg[...,3:4]=na*255
    return Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA')
def main(so=None):
    D=carregar(); prev=[]
    for f,k,tx,op in SIMPLES:
        if so and f not in so: continue
        b,T,t,im=I.ler(os.path.join(ORIG,f),k)
        est=I.estilo(im,(0,0,im.width,im.height))
        # o retângulo visível de cada título fica em UI/UV/UIChipUVMT.l: o aplica.py o abre para a textura inteira
        # (no inglês ele cortava o "Status" e o ç de "Situação"); aqui só não deixa sair da textura
        op=dict(op); op.setdefault('limite_y',im.height-2*op.get('contorno',2)-4)
        novo=I.rotulo(im.size,tx,est,**op)
        D[f]=I.gravar(D[f],t,novo); prev.append((f,k,im,novo))
    for f,k,itens in ATLAS:
        if so and f not in so: continue
        b,T,t,im=I.ler(os.path.join(ORIG,f),k); novo=im.copy()
        for caixa,tx,op in itens:
            op=dict(op); fundo=op.pop('fundo',None); cresce=op.pop('cresce',1); tipo=op.pop('tipo',None)
            if tipo=='placa': novo=I.placa(novo,caixa,tx); continue
            if tipo=='vertical': novo=I.vertical(novo,caixa,tx,**op); continue
            if tipo=='fonte_jogo': novo=fonte_jogo(im,novo,caixa,tx,**op); continue
            est=I.estilo(im,caixa,so_claro='vermelho' if fundo=='vermelho' else (110 if fundo in ('claro','letras') else None))
            op.setdefault('aperto_min',0.68); op.setdefault('limite_y',caixa[3]-1)
            if fundo=='letras': novo=I.apaga_letras(novo,caixa,cresce=cresce)
            elif fundo in ('claro','vermelho'): novo=I.apaga_inpaint(novo,caixa,fundo,cresce=cresce)
            else: novo=I.apaga(novo,caixa)
            if tx:
                op.setdefault('larg_max',caixa[2]-est['bbox'][0]-6)
                cam=I.rotulo(im.size,tx,est,**op)
                mk=Image.new('L',im.size,0); ImageDraw.Draw(mk).rectangle((caixa[0],caixa[1],caixa[2]-1,caixa[3]-1),fill=255)
                vazio=Image.new('RGBA',im.size,(0,0,0,0)); cam=Image.composite(cam,vazio,mk)
                novo.alpha_composite(cam)
        D[f]=I.gravar(D[f],t,novo,'DXT1' if I.nifimg.formato(t)=='DXT1' else 'DXT5'); prev.append((f,k,im,novo))
    for f,b in D.items(): open(os.path.join(OUT,f),'wb').write(b)
    # prévia lado a lado
    for f,k,a,n in prev:
        w,h=a.size; c=Image.new('RGB',(w*2+6,h),(0,0,0)); c.paste(I.comp(a),(0,0)); c.paste(I.comp(n),(w+6,0))
        c.save(os.path.join(PV,'%s_%d.png'%(f[:-4],k)))
    return prev
if __name__=='__main__': main(sys.argv[1:] or None)
