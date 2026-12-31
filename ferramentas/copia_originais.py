# Copia do jogo para backup/ os 3 arquivos que a tradução altera (US.bra, GL.bra, WayOfTheSamurai3.exe) e confere
# pelo SHA1 do original guardado em instalador/hashes.iss. Se a tradução estiver instalada, usa as cópias que o
# instalador guardou em PTBR_Traducao\originais.
# Uso: python ferramentas/copia_originais.py "<pasta do jogo>"
import os, sys, re, shutil, hashlib
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
JOGO = sys.argv[1] if len(sys.argv) > 1 else r'C:\Program Files (x86)\Steam\steamapps\common\Way of the Samurai 3'
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
t = open(os.path.join(R, 'instalador', 'hashes.iss'), encoding='utf-8-sig').read()
nomes = dict(re.findall(r"Pacote\[(\d)\] := '([^']+)'", t))
orig = dict(re.findall(r"HOrig\[(\d)\] := '([0-9a-f]+)'", t))
trad = dict(re.findall(r"HTrad\[(\d)\] := '([0-9a-f]+)'", t))
os.makedirs(os.path.join(R, 'backup'), exist_ok=True); ok = True
for i, nome in sorted(nomes.items()):
    achou = None
    for c in (os.path.join(JOGO, nome), os.path.join(JOGO, 'PTBR_Traducao', 'originais', nome)):
        if os.path.exists(c):
            h = sha(c)
            if h == orig[i]: achou = c; break
            print('%s: %s' % (c, 'é o arquivo TRADUZIDO' if h == trad[i] else 'diferente do original esperado (a Steam atualizou o jogo?)'))
    if achou:
        shutil.copyfile(achou, os.path.join(R, 'backup', nome)); print('ok', nome, '<-', achou)
    else:
        ok = False; print('FALTA o original de', nome, '(use "Verificar integridade dos arquivos" na Steam)')
sys.exit(0 if ok else 1)
