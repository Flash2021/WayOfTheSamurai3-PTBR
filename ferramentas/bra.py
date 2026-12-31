# Leitor/extrator de arquivos .bra (PDA) de Way of the Samurai 3
import struct, zlib, sys, os
def ler_toc(path):
    f=open(path,'rb'); hd=f.read(16)
    mg,ver,toc,n=struct.unpack('<4sIII',hd); assert mg==b'PDA\0'
    f.seek(toc); t=f.read(); p=0; ents=[]
    for i in range(n):
        a,b,cs,us,nl,fl,off=struct.unpack_from('<IIIIHHI',t,p); p+=24
        name=t[p:p+nl].split(b'\0')[0].decode('cp932'); p+=nl
        ents.append(dict(a=a,b=b,cs=cs,us=us,nl=nl,fl=fl,off=off,name=name))
    return ents,p,len(t)
def ler(path,e,f=None):
    f=f or open(path,'rb'); f.seek(e['off']); h=f.read(16)
    us,cs,z,m=struct.unpack('<IIII',h); d=f.read(cs)
    return zlib.decompress(d,-15) if us!=cs else d
if __name__=='__main__':
    ents,p,tl=ler_toc(sys.argv[1]); print(len(ents),p,tl)
    if len(sys.argv)>2:
        out=sys.argv[2]; f=open(sys.argv[1],'rb')
        for e in ents:
            if len(sys.argv)>3 and not any(k in e['name'] for k in sys.argv[3:]): continue
            d=ler(sys.argv[1],e,f); dst=os.path.join(out,e['name'].replace('\\','/'))
            os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,'wb').write(d)
    else:
        for e in ents: print(e['a'],e['b'],e['cs'],e['us'],e['fl'],e['name'])
