# Fonte do jogo: FontTexture.nif (DXT3 padrão 1024x7380 a partir do byte 252: alfa 8 B + cor 8 B por bloco) + FontDatabase.l
import struct,numpy as np
OFF=252; WD=1024; HT=7380
def ler_tex(p):
    b=open(p,'rb').read()
    raw=np.frombuffer(b[OFF:OFF+WD*HT],dtype=np.uint8).reshape(HT//4,WD//4,16)
    p2=raw[:,:,0:8].reshape(HT//4,WD//4,4,2).astype(np.uint16)
    v=p2[...,0]|(p2[...,1]<<8)
    img=np.zeros((HT//4,4,WD//4,4),np.uint8)
    for i in range(4): img[:,:,:,i]=((v>>(4*i))&15).transpose(0,2,1)
    return b,img.reshape(HT,WD)   # valores 0..15
def gravar_tex(b,img,p):
    a=img.reshape(HT//4,4,WD//4,4).transpose(0,2,1,3).astype(np.uint16)  # by,bx,row,col
    v=a[...,0]|(a[...,1]<<4)|(a[...,2]<<8)|(a[...,3]<<12)
    raw=np.frombuffer(b[OFF:OFF+WD*HT],dtype=np.uint8).reshape(HT//4,WD//4,16).copy()
    raw[:,:,0:8]=np.stack([v&255,v>>8],-1).reshape(HT//4,WD//4,8).astype(np.uint8)
    open(p,'wb').write(b[:OFF]+raw.tobytes()+b[OFF+WD*HT:])
def ler_db(p):
    d=open(p,'rb').read(); n=struct.unpack_from('<H',d,0)[0]
    return d[:8],[list(struct.unpack_from('<HHHH',d,8+8*i)) for i in range(n)]
def gravar_db(cab,E,p):
    cab=struct.pack('<H',len(E))+cab[2:]
    open(p,'wb').write(cab+b''.join(struct.pack('<HHHH',*e) for e in E))
def cor_lum(b):
    # luminância 0..255 da parte de cor (DXT1 branco/preto) de cada pixel
    raw=np.frombuffer(b[OFF:OFF+WD*HT],dtype=np.uint8).reshape(HT//4,WD//4,16)
    c0=(raw[...,8].astype(np.uint16)|(raw[...,9].astype(np.uint16)<<8)); c1=(raw[...,10].astype(np.uint16)|(raw[...,11].astype(np.uint16)<<8))
    def l565(c): return (((c>>11)&31)*255//31*0.3+((c>>5)&63)*255//63*0.59+(c&31)*255//31*0.11)
    L0=l565(c0); L1=l565(c1)
    idx=(raw[...,12].astype(np.uint32)|(raw[...,13].astype(np.uint32)<<8)|(raw[...,14].astype(np.uint32)<<16)|(raw[...,15].astype(np.uint32)<<24))
    out=np.zeros((HT//4,4,WD//4,4),np.float32)
    four=(c0>c1)
    for r in range(4):
        for k in range(4):
            i=(idx>>(2*(4*r+k)))&3
            v=np.where(i==0,L0,np.where(i==1,L1,np.where(four,np.where(i==2,(2*L0+L1)/3,(L0+2*L1)/3),np.where(i==2,(L0+L1)/2,0))))
            out[:,r,:,k]=v
    return out.reshape(HT,WD).astype(np.uint8)
