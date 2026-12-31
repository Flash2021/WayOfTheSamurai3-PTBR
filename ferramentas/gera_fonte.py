# Gera as letras acentuadas do português no estilo da fonte principal (sem serifa)
# Saída: fonte/FontTexture.nif, fonte/FontDatabase.l, fonte/previa.png
# As letras novas vão para a última linha livre da textura (y=7346, a partir de x=64).
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(__file__)); import fonte
from PIL import Image
R=os.path.join(os.path.dirname(__file__),'..')
b,A=fonte.ler_tex(os.path.join(R,'orig/US/Font/FontTexture.nif'))
cab,E=fonte.ler_db(os.path.join(R,'orig/US/Font/FontDatabase.l'))
G={chr(e[0]):e[1:] for e in E}
A=A.astype(np.float32)/15.0
def glifo(c):
    x,y,w=G[c]; return A[y:y+32,x:x+w].copy()
def recorta(c,r0,r1):
    g=glifo(c)[r0:r1]; k=np.where(g.max(0)>0)[0]; return g[:,k.min():k.max()+1]
AGUDO=recorta('´',2,8)
GRAVE=AGUDO[:,::-1]
CIRC=np.array([[0,0,.4,1,.4,0,0],
               [0,.4,1,.7,1,.4,0],
               [.4,1,.5,0,.5,1,.4],
               [1,.6,0,0,0,.6,1]],np.float32)
TIL=recorta('~',7,11)
CED=np.array([[0,0,1,.5,0],
              [0,0,.6,1,.3],
              [0,0,0,1,.6],
              [.5,1,1,.9,0]],np.float32)
def encaixa(g,m,r0,dx=0):
    h,w=m.shape; W=g.shape[1]
    if w>W-1:  # acento mais largo que a letra: estreita
        im=Image.fromarray((m*255).astype(np.uint8)).resize((W-1,h),Image.LANCZOS); m=np.asarray(im)/255.0; w=W-1
    k=np.where(g.max(0)>0)[0]; cx=(k.min()+k.max())/2.0
    x0=int(round(cx-(w-1)/2.0))+dx; x0=max(0,min(W-w,x0))
    g[r0:r0+h,x0:x0+w]=np.maximum(g[r0:r0+h,x0:x0+w],m); return g
def sem_ponto(c):  # i sem o pingo
    g=glifo(c); g[:8]=0; return g
def maiuscula_baixa(c):  # comprime a maiúscula das linhas 2..27 para 6..27
    g=glifo(c); top,bot=2,28
    parte=(g[top:bot]*255).astype(np.uint8)
    im=Image.fromarray(parte).resize((g.shape[1],bot-6),Image.LANCZOS)
    n=np.zeros_like(g); n[6:bot]=np.asarray(im)/255.0; return n
def ordinal(c):  # º ª: letra pequena no alto + traço
    g=glifo(c)[8:27]; k=np.where(g.max(0)>0)[0]; g=g[:,k.min():k.max()+1]
    h=11; w=max(5,int(round(g.shape[1]*h/g.shape[0])))
    im=Image.fromarray((g*255).astype(np.uint8)).resize((w,h),Image.LANCZOS)
    n=np.zeros((32,w+3),np.float32); n[3:3+h,1:1+w]=np.asarray(im)/255.0
    n[16:18,1:1+w]=1.0; return n
NOVOS={}
for base,acs in (('a','áàâã'),('e','éê'),('o','óôõ'),('u','ú'),('c','ç')):
    for ac in acs:
        g=glifo(base)
        if ac=='ç': g=encaixa(g,CED,27,-1)
        else:
            m={'á':AGUDO,'é':AGUDO,'ó':AGUDO,'ú':AGUDO,'à':GRAVE,'â':CIRC,'ê':CIRC,'ô':CIRC,'ã':TIL,'õ':TIL}[ac]
            g=encaixa(g,m,1 if m is not CIRC else 2)
        NOVOS[ac]=g
NOVOS['í']=encaixa(sem_ponto('i'),AGUDO,1,1)
for base,acs in (('A','ÁÀÂÃ'),('E','ÉÊ'),('I','Í'),('O','ÓÔÕ'),('U','Ú')):
    for ac in acs:
        g=maiuscula_baixa(base)
        m={'Á':AGUDO,'É':AGUDO,'Í':AGUDO,'Ó':AGUDO,'Ú':AGUDO,'À':GRAVE,'Â':CIRC,'Ê':CIRC,'Ô':CIRC,'Ã':TIL,'Õ':TIL}[ac]
        if m.shape[0]>4:
            m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((m.shape[1],4),Image.LANCZOS))/255.0
        NOVOS[ac]=encaixa(g,m,1)
g=glifo('C'); NOVOS['Ç']=encaixa(g,CED,28,-1)
NOVOS['º']=ordinal('o'); NOVOS['ª']=ordinal('a')
# grava na última linha
Y=7346; X=64
Q=(A*15).round().astype(np.uint8)
idx={e[0]:i for i,e in enumerate(E)}
N_ORIG=len(E)
REUSO=list('ÈÙËÏÛÎŒÆèùëïûîœæ')
for ch,g in NOVOS.items():
    w=g.shape[1]
    Q[Y:Y+32,X:X+w]=np.clip((g*15).round(),0,15).astype(np.uint8)
    if ord(ch) in idx: E[idx[ord(ch)]][1:]=[X,Y,w]
    else:
        # o jogo não aceita mais entradas que o original (6909; estourar derruba o jogo / faixa preta na
        # tela do nome): letras novas reaproveitam entradas de letras do francês que o PT não usa
        k=idx.pop(ord(REUSO.pop(0))); E[k]=[ord(ch),X,Y,w]; idx[ord(ch)]=k
    X+=w+1
assert X<=1024,X
assert len(E)==N_ORIG,(len(E),N_ORIG)
os.makedirs(os.path.join(R,'fonte'),exist_ok=True)
# cor branca nos blocos da área nova
bb=bytearray(b); y0=Y//4;
for by in range(Y//4,(Y+32+3)//4):
    for bx in range(64//4,(X+3)//4):
        o=fonte.OFF+(by*(fonte.WD//4)+bx)*16
        bb[o+8:o+16]=bytes([255,255,0,0,0,0,0,0])
fonte.gravar_tex(bytes(bb),Q,os.path.join(R,'fonte/FontTexture.nif'))
fonte.gravar_db(cab,E,os.path.join(R,'fonte/FontDatabase.l'))
# prévia: letra base ao lado da acentuada
G2={chr(e[0]):e[1:] for e in E}
def tira(cs):
    t=[]
    for c in cs:
        x,y,w=G2[c]; t.append(np.pad(Q[y:y+32,x:x+w].astype(np.float32)*17,((2,2),(0,2))))
    return np.hstack(t)
L1=tira('aáàâã eéê ií oóôõ uú cç AÁÀÂÃ EÉÊ IÍ OÓÔÕ UÚ CÇ º ª'.replace(' ',''))
L2=tira('Não São Ação Você Mãe Pôr Lição Coração É Á Ó Último Índio 1º 2ª'.replace(' ','-'))
Wd=max(L1.shape[1],L2.shape[1])
img=np.vstack([np.pad(L1,((0,0),(0,Wd-L1.shape[1]))),np.pad(L2,((0,0),(0,Wd-L2.shape[1])))])
Image.fromarray(img.astype(np.uint8)).resize((Wd*3,img.shape[0]*3),Image.NEAREST).save(os.path.join(R,'fonte/previa.png'))
print('glifos novos/trocados:',len(NOVOS),'x final',X)
