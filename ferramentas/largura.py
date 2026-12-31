# Largura em pixels de um texto com a fonte do jogo
import struct,os
_p=os.path.join(os.path.dirname(__file__),'..','fonte','FontDatabase.l')
if not os.path.exists(_p): _p=os.path.join(os.path.dirname(__file__),'..','orig','US','Font','FontDatabase.l')
_d=open(_p,'rb').read()
W={}
for i in range((len(_d)-8)//8):
    c,x,y,w=struct.unpack_from('<HHHH',_d,8+8*i); W[chr(c)]=w
# letras novas (acentos) usam a largura da letra base
for a,b in zip('áãíóõúÁÃÍÓÕÚºª','aaioouAAIOOUoa'): W.setdefault(a,W[b])
def larg(s): return sum(W.get(c,W.get('W',20)) for c in s)
def linhas(s): return [larg(l) for l in s.replace('\\n','\n').split('\n')]
