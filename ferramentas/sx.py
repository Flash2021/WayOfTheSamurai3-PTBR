# Disassembler experimental dos scripts .sx (TH00)
import struct,sys
OPS={}
NOARG=set([0x30,0x20,0x35,0x36,0x54,0x00,0x31,0x32,0x34,0x37,0x52,0x51])
def tok(d,start=20,end=None):
    end=end or len(d); p=start; out=[]
    while p<end:
        op=d[p]; q=p+1
        if op in (0x38,0x50,0x39):  # nome ascii, i16 len ou backref
            n=struct.unpack_from('<h',d,q)[0]; q+=2
            if n>0: arg=d[q:q+n].decode('latin1'); q+=n
            else: arg=('ref',n)
        elif op==0x22:
            n=struct.unpack_from('<h',d,q)[0]; q+=2
            if n>0: arg=d[q:q+2*n].decode('utf-16le'); q+=2*n
            else: arg=('ref',n)
        elif op in (0x21,0x25,0x23):
            arg=struct.unpack_from('<i',d,q)[0]; q+=4
        elif op in (0x33,0x53):
            arg=struct.unpack_from('<h',d,q)[0]; q+=2
        elif op==0x24:
            arg=struct.unpack_from('<f',d,q)[0]; q+=4
        elif op in NOARG:
            arg=None
        else:
            raise ValueError('op desconhecido %02x em %x'%(op,p))
        out.append((p,op,arg)); p=q
    return out
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    for p,op,a in tok(d): print(hex(p),chr(op) if op>=0x20 else '%02x'%op,repr(a))

def analisar(d):
    """Tokens com alvos lógicos: refs -> índice do token, saltos -> índice do token alvo."""
    h0=struct.unpack_from('<I',d,8)[0]; fim=20+h0
    assert d[fim:]==b'\0'*(len(d)-fim) and len(d)-fim<4 and len(d)%4==0
    t=tok(d,20,fim); pos={x[0]:i for i,x in enumerate(t)}
    ends=[x[0] for x in t[1:]]+[fim]; d=d[:fim]
    L=[]
    for i,(p,op,a) in enumerate(t):
        if isinstance(a,tuple): L.append([op,'ref',pos[p+a[1]]])
        elif op==0x23:
            tg=ends[i]+a
            L.append([op,'jmp',pos[tg] if tg in pos else ('end',tg-len(d))])
        else: L.append([op,'val',a])
    h=struct.unpack_from('<III',d,8); assert h[2]==0 and d[4:8]==b'\0'*4
    return L,None,d[:8]
def montar(L,hinfo,mg):
    # calcula tamanhos (saltos e refs têm tamanho fixo)
    def size(x):
        op,k,a=x
        if op in (0x38,0x50,0x39):
            return 3 if k=='ref' else 3+len(a.encode('latin1'))
        if op==0x22: return 3 if k=='ref' else 3+2*len(a)
        if op in (0x21,0x25,0x23,0x24): return 5
        if op in (0x33,0x53): return 3
        return 1
    L=[list(x) for x in L]
    while True:
        pos=[];p=20
        for x in L: pos.append(p); p+=size(x)
        mudou=False
        for i,x in enumerate(L):
            if x[1]=='ref' and pos[x[2]]-pos[i]<-32768:
                # longe demais: vira defini��o completa (como o compilador faz)
                alvo=L[x[2]]; L[i]=[x[0],'val',alvo[2]]; mudou=True
        if not mudou: break
    total=p; pad=(-total)%4
    out=bytearray(mg)+struct.pack('<III',total-20,total+pad-20,0)
    for i,x in enumerate(L):
        op,k,a=x; out.append(op)
        if k=='ref': out+=struct.pack('<h',pos[a]-pos[i])
        elif op==0x23:
            tg=(total+a[1]) if isinstance(a,tuple) else pos[a]
            out+=struct.pack('<i',tg-(pos[i]+5))
        elif op in (0x38,0x50,0x39): b=a.encode('latin1'); out+=struct.pack('<h',len(b))+b
        elif op==0x22: out+=struct.pack('<h',len(a))+a.encode('utf-16le')
        elif op in (0x21,0x25): out+=struct.pack('<i',a)
        elif op==0x24: out+=struct.pack('<f',a)
        elif op in (0x33,0x53): out+=struct.pack('<h',a)
    assert len(out)==total
    return bytes(out)+b'\0'*pad
