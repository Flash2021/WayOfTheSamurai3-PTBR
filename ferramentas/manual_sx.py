# Correções manuais de alinhamento (aplicadas sobre sx_alinhado2.json)
import json,sys,os; sys.path.insert(0,os.path.dirname(__file__)); import realinha_sx as R
def seq(f,slots,jps):
    return {s:j for s,j in zip(slots,jps)}
def G00(f):
    J=[t for i,t,fn in R.jp_lista(f) if 1355<=i<=1523]
    A=J[:7]; B=J[7:]
    m={}
    m.update(seq(f,[1482,1494,1506,1518,1530,1542,1554],A))
    m.update(seq(f,[1582,1594,1606,1618,1630,1642,1654,1666],B))
    m.update(seq(f,[1680,1692,1704,1716,1728,1740,1752,1764],B))
    return m
MAN={'Script/scenario/p600/G00_1_00a.sx':G00,'Script/scenario/p600/G00_1_00b.sx':G00}
if __name__=='__main__':
    d=json.load(open('analise/sx_alinhado2.json',encoding='utf-8'))
    for f,fn in MAN.items():
        m=fn(f); en={r[0]:r[2] for r in d[f]}
        print(f,[ (s,en[s][:20],m[s][:10]) for s in sorted(m)][:3])
        d[f]=[[r[0],m.get(r[0],r[1]),r[2]] for r in d[f]]
    json.dump(d,open('analise/sx_alinhado2.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
