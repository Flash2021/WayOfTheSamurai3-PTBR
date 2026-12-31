# AsPackFile.l: (n,16,0,0) + n*(nome_off,dado_off) + nomes ASCII\0 + dados contíguos
import struct
def ler(d):
    n,=struct.unpack_from('<I',d,0); E=[struct.unpack_from('<II',d,16+8*i) for i in range(n)]
    nm=lambda o:d[o:d.index(b'\0',o)].decode('latin1')
    out=[]
    for i,(no,do) in enumerate(E):
        end=E[i+1][1] if i+1<n else len(d); out.append((nm(no),d[do:end]))
    return out,d[:16],d[16+8*n:E[0][1]]
def gravar(itens,hd,nomes):
    n=len(itens); base=16+8*n; p=base+len(nomes); E=[]; dados=bytearray()
    # nomes: mantém o bloco original e seus offsets
    offs=[];q=base
    for nome,_ in itens: offs.append(q); q+=len(nome)+1
    assert q==base+len(nomes)
    for (nome,blob),no in zip(itens,offs): E.append((no,p+len(dados))); dados+=blob
    return hd+b''.join(struct.pack('<II',*e) for e in E)+nomes+bytes(dados)
