# Acha texturas (NiPixelData) em .nif do Gamebryo 20.3 e decodifica/codifica
# Padrão: u32 nmip, u32 bpp, nmip*(u32 w,u32 h,u32 off), u32 total, u32 faces(1), dados
import struct,sys,os
from PIL import Image
def achar(b):
    R=[]; i=0; n=len(b)
    while i<n-40:
        nm,bpp=struct.unpack_from('<II',b,i)
        if 1<=nm<=14 and bpp<=4:
            w,h,o=struct.unpack_from('<III',b,i+8)
            if o==0 and 4<=w<=4096 and 4<=h<=8192:
                ok=True; M=[]
                for k in range(nm):
                    ww,hh,oo=struct.unpack_from('<III',b,i+8+12*k); M.append((ww,hh,oo))
                p=i+8+12*nm
                if p+8<=n:
                    tot,faces=struct.unpack_from('<II',b,p)
                    if faces==1 and p+8+tot<=n and tot>=w*h//2:
                        R.append(dict(pos=i,mips=M,tot=tot,data=p+8,bpp=bpp)); i=p+8+tot; continue
        i+=4 if False else 1
    return R
def formato(t):
    w,h,_=t['mips'][0]
    # tamanho só do mip 0
    s0=(t['mips'][1][2] if len(t['mips'])>1 else t['tot'])
    r=s0/(w*h)
    return {0.5:'DXT1',1.0:'DXT35',4.0:'RGBA',3.0:'RGB'}.get(r,'?%.2f'%r)
def decodifica(b,t,fmt=None):
    w,h,_=t['mips'][0]; f=fmt or formato(t); d=b[t['data']:]
    if f=='DXT1': return Image.frombytes('RGBA',(w,h),d[:w*h//2],'bcn',1)
    if f in('DXT35','DXT5'): return Image.frombytes('RGBA',(w,h),d[:w*h],'bcn',3)
    if f=='DXT3': return Image.frombytes('RGBA',(w,h),d[:w*h],'bcn',2)
    if f=='RGBA': return Image.frombytes('RGBA',(w,h),d[:w*h*4])
    if f=='RGB': return Image.frombytes('RGB',(w,h),d[:w*h*3])
    return None
if __name__=='__main__':
    out=sys.argv[2]; os.makedirs(out,exist_ok=True)
    for f in sys.argv[3:]:
        b=open(os.path.join(sys.argv[1],f),'rb').read()
        T=achar(b)
        for k,t in enumerate(T):
            w,h,_=t['mips'][0]; fm=formato(t)
            print(f,k,hex(t['pos']),w,h,len(t['mips']),fm)
            try:
                im=decodifica(b,t)
                if im: im.save(os.path.join(out,'%s_%d.png'%(f[:-4],k)))
            except Exception as e: print('  erro',e)
