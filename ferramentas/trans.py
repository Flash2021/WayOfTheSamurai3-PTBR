# Arquivos Transition/*.l : tabela de textos no fim (count,0,0,pool, offsets[count], pool UTF-16 com \0)
import struct
def ler(d):
    Y=struct.unpack_from('<I',d,12)[0]
    cnt,flag,z1,z2,pool=struct.unpack_from('<HHIII',d,Y)
    offs=struct.unpack_from('<%dI'%cnt,d,Y+16)
    assert Y+16+4*cnt==pool,(Y,cnt,pool)
    txt=d[pool:]; strs=[]
    for o in offs:
        e=o
        while True:
            e=txt.find(b'\0\0',e)
            if e<0: e=len(txt); break
            if (e-o)%2==0: break
            e+=1
        strs.append(txt[o:e].decode('utf-16le'))
    fimsem=not d.endswith(b'\0\0')
    return Y,offs,strs,flag
def gravar(d,strs):
    Y,offs,old,flag=ler(d)
    pool=Y+16+4*len(strs); out=bytearray(); no=[]; feitos={}
    for i,s in enumerate(strs):
        # compartilha o texto só onde o original compartilhava (mesmo offset) e o texto é igual
        k=(offs[i],s)
        if k not in feitos: feitos[k]=len(out); out+=s.encode('utf-16le')+b'\0\0'
        no.append(feitos[k])
    return bytes(d[:Y])+struct.pack('<HHIII',len(strs),flag,0,0,pool)+struct.pack('<%dI'%len(strs),*no)+bytes(out)
