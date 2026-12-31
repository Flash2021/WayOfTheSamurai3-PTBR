# Extrai dos pacotes .bra os arquivos que as ferramentas usam, para orig/ (US, JP, GL).
# US.bra e GL.bra vêm de backup/ (originais conferidos por copia_originais.py); JP.bra vem da pasta do jogo
# (a tradução não mexe nele). Os áudios (Sound/*, menos as listas .l) ficam de fora.
# Uso: python ferramentas/extrai_orig.py "<pasta do jogo>"  [destino, padrão orig]
import os, sys
sys.path.insert(0, os.path.dirname(__file__)); import bra
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
JOGO = sys.argv[1] if len(sys.argv) > 1 else r'C:\Program Files (x86)\Steam\steamapps\common\Way of the Samurai 3'
DEST = sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, 'orig')
def quer(nome):
    p = nome.split('\\')
    return not (len(p) > 1 and p[1] == 'Sound' and not nome.endswith('.l'))
for pac in (os.path.join(R, 'backup', 'US.bra'), os.path.join(JOGO, 'JP.bra'), os.path.join(R, 'backup', 'GL.bra')):
    ents, _, _ = bra.ler_toc(pac); f = open(pac, 'rb'); n = 0
    base = DEST if os.path.basename(pac) != 'GL.bra' else os.path.join(DEST, 'GL')
    for e in ents:
        if not quer(e['name']): continue
        dst = os.path.join(base, e['name'].replace('\\', '/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(bra.ler(pac, e, f)); n += 1
    print(os.path.basename(pac), n, 'arquivos')
