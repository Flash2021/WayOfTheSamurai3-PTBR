# Alinha as falas dos scripts US com as JP (mesma posição na estrutura)
import sys,os,difflib,json; sys.path.insert(0,os.path.dirname(__file__)); import sx
def chave(x):
    return (x[0],'R' if x[1]=='ref' else (x[2] if x[0] not in (0x22,0x23,0x21,0x25,0x24) else ''))
def alinhar(a,b):
    L,_,_=sx.analisar(a); Lb,_,_=sx.analisar(b)
    sm=difflib.SequenceMatcher(None,[chave(x) for x in L],[chave(x) for x in Lb],autojunk=False)
    mapa={}
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): mapa[j1+k]=i1+k
    out=[]
    for j,x in enumerate(Lb):
        if x[0]==0x22 and x[1]=='val':
            i=mapa.get(j); jp=None
            if i is not None and L[i][0]==0x22 and L[i][1]=='val': jp=L[i][2]
            out.append((j,jp,x[2]))
    return out
