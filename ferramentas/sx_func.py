# Para cada texto (0x22 val) de um .sx, descobre a função chamada logo depois (próximo 'P')
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); import sx
def resolve(L,i):
    while L[i][1]=='ref': i=L[i][2]
    return L[i][2]
def funcoes(d):
    L,_,_=sx.analisar(d); out={}
    for i,(op,k,a) in enumerate(L):
        if op==0x22 and k=='val':
            for j in range(i+1,min(i+40,len(L))):
                if L[j][0]==0x50: out[i]=resolve(L,j); break
                if L[j][0]==0x22: pass
            else: out[i]=None
    return out
