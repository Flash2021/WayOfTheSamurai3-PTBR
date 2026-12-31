import sys,os,difflib; sys.path.insert(0,os.path.dirname(__file__)); import sx
def chave(L):
    return [(x[0], 'R' if x[1]=='ref' else (x[2] if x[0] not in (0x22,0x23) else '')) for x in L]
def diff(a,b):
    L,_,_=sx.analisar(a); Lb,_,_=sx.analisar(b)
    sm=difflib.SequenceMatcher(None,chave(L),chave(Lb),autojunk=False)
    return L,Lb,[op for op in sm.get_opcodes() if op[0]!='equal']
if __name__=='__main__':
    a=open(sys.argv[1],'rb').read(); b=open(sys.argv[2],'rb').read()
    L,Lb,ops=diff(a,b)
    for op in ops:
        print(op); print('  JP',[(chr(x[0]) if x[0]>31 else x[0],x[2]) for x in L[op[1]-3:op[2]+3]]); print('  US',[(chr(x[0]) if x[0]>31 else x[0],x[2]) for x in Lb[op[3]-3:op[4]+3]])
