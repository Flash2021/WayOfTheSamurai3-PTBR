# Formatos pequenos de listas (.l): ler -> lista de registros; gravar -> bytes
import struct
def _s8(d,p):
    n=d[p]; s=d[p+1:p+1+2*n].decode('utf-16le'); assert s.endswith('\0'),(p,s); return s[:-1],p+1+2*n
def _w8(s):
    b=(s+'\0').encode('utf-16le'); n=len(b)//2; assert n<256,s; return bytes([n])+b
def _s16(d,p,nul=True):
    n=struct.unpack_from('<H',d,p)[0]; s=d[p+2:p+2+2*n].decode('utf-16le')
    if nul: assert s.endswith('\0'); s=s[:-1]
    return s,p+2+2*n
def _w16(s,nul=True):
    b=((s+'\0') if nul else s).encode('utf-16le'); return struct.pack('<H',len(b)//2)+b
def _sz(d,p):
    e=p
    while d[e:e+2]!=b'\0\0': e+=2
    return d[p:e].decode('utf-16le'),e+2

FORMATOS={}
def fmt(nome):
    def deco(c): FORMATOS[nome]=c; return c
    return deco

@fmt('Item/ItemName.l')
class Item:
    def ler(d):
        n,=struct.unpack_from('<H',d,0); p=2; R=[]
        for i in range(n):
            id_,=struct.unpack_from('<H',d,p); p+=2; ss=[]
            for k in range(3): s,p=_s8(d,p); ss.append(s)
            R.append([id_,ss])
        assert p==len(d),(p,len(d)); return R
    def gravar(R):
        o=bytearray(struct.pack('<H',len(R)))
        for id_,ss in R: o+=struct.pack('<H',id_)+b''.join(_w8(s) for s in ss)
        return bytes(o)
@fmt('Skill/SkillName.l')
class Skill:
    def ler(d):
        n,=struct.unpack_from('<H',d,0); p=2; R=[]
        for i in range(n):
            id_,=struct.unpack_from('<H',d,p); p+=2; s,p=_s8(d,p); R.append([id_,[s]])
        assert p==len(d),(p,len(d)); return R
    def gravar(R):
        o=bytearray(struct.pack('<H',len(R)))
        for id_,ss in R: o+=struct.pack('<H',id_)+_w8(ss[0])
        return bytes(o)
@fmt('Accessory/AccessroyText.l')
class Acc:
    def ler(d):
        n,=struct.unpack_from('<H',d,0); p=2; R=[]
        for i in range(n):
            id_,=struct.unpack_from('<H',d,p); p+=2; a,p=_s16(d,p); b,p=_s16(d,p); R.append([id_,[a,b]])
        assert p==len(d),(p,len(d)); return R
    def gravar(R):
        o=bytearray(struct.pack('<H',len(R)))
        for id_,ss in R: o+=struct.pack('<H',id_)+_w16(ss[0])+_w16(ss[1])
        return bytes(o)
@fmt('NPCName/NPCNameData.l')
class NPC:
    def ler(d):
        n,=struct.unpack_from('<H',d,0); p=2; R=[]
        while p<len(d):  # o contador é 1 a menos que o número de registros
            id_,fl=struct.unpack_from('<IH',d,p); p+=6; s,p=_s16(d,p,False); R.append([[id_,fl],[s]])
        assert len(R)==n+1
        assert p==len(d),(p,len(d)); return R
    def gravar(R):
        o=bytearray(struct.pack('<H',len(R)-1))
        for (id_,fl),ss in R: o+=struct.pack('<IH',id_,fl)+_w16(ss[0],False)
        return bytes(o)
@fmt('Weapon/Bladename.l')
class Blade:
    def ler(d):
        n,=struct.unpack_from('<H',d,0); p=2; R=[]
        for i in range(n): s,p=_sz(d,p); R.append([i,[s]])
        assert p==len(d),(p,len(d)); return R
    def gravar(R):
        return struct.pack('<H',len(R))+b''.join((ss[0]+'\0').encode('utf-16le') for _,ss in R)
@fmt('GameText/GameText.l')
class GameText:
    def ler(d):
        n,h=struct.unpack_from('<II',d,0); assert h==8
        offs=struct.unpack_from('<%dI'%n,d,8); R=[]
        for i,o in enumerate(offs):
            s,_=_sz(d,8+o); R.append([i,[s]])
        return R
    def gravar(R):
        n=len(R); base=8+4*n; pool=bytearray(); offs=[]
        for _,ss in R:
            offs.append(base+len(pool)-8); pool+=(ss[0]+'\0').encode('utf-16le')
        return struct.pack('<II',n,8)+struct.pack('<%dI'%n,*offs)+bytes(pool)
