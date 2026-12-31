import sys,os,json; sys.path.insert(0,os.path.dirname(__file__)); import alinha_sx as A
from concurrent.futures import ProcessPoolExecutor
def um(q):
    p=q.replace('orig/US','orig/JP',1)
    b=open(q,'rb').read(); a=open(p,'rb').read() if os.path.exists(p) else b
    return q,A.alinhar(a,b)
if __name__=='__main__':
    fs=[]
    for r,ds,ff in os.walk('orig/US/Script'):
        for f in ff:
            if f.endswith('.sx'): fs.append(os.path.join(r,f).replace('\\','/'))
    res={}
    with ProcessPoolExecutor(8) as ex:
        for q,o in ex.map(um,sorted(fs)): res[q[len('orig/US/'):]]=o
    json.dump(res,open('analise/sx_alinhado.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    n=sum(len(v) for v in res.values()); nj=sum(1 for v in res.values() for x in v if x[1])
    print(n,nj)
