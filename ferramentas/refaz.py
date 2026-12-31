# Refaz a tradução inteira a partir do repositório + o jogo instalado pela Steam, na ordem certa:
#   originais -> extração -> fonte -> teclado do nome -> imagens -> menu do título -> aplica -> instalador.
# Uso: python ferramentas/refaz.py "<pasta do jogo>"  [--sem-iscc]
# No fim confere se US.bra, GL.bra e o exe montados batem com o SHA1 do instalador publicado (instalador/hashes.iss).
import os, sys, re, glob, subprocess, hashlib
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); F = os.path.join(R, 'ferramentas')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
JOGO = args[0] if args else r'C:\Program Files (x86)\Steam\steamapps\common\Way of the Samurai 3'
def roda(script, *a):
    print('\n==>', script, *a, flush=True)
    subprocess.run([sys.executable, os.path.join(F, script), *a], cwd=R, check=True)
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
esperado = dict(zip(re.findall(r"Pacote\[\d\] := '([^']+)'", open(os.path.join(R, 'instalador', 'hashes.iss'), encoding='utf-8-sig').read()),
                    re.findall(r"HTrad\[\d\] := '([0-9a-f]+)'", open(os.path.join(R, 'instalador', 'hashes.iss'), encoding='utf-8-sig').read())))
roda('copia_originais.py', JOGO)
roda('extrai_orig.py', JOGO)
roda('gera_fonte.py')
roda('gera_nameinput.py')
roda('gera_imagens.py')          # sempre sem argumento (com filtro ele regrava os outros .nif em inglês)
roda('gera_langsprites.py')
roda('aplica.py')
print('\n==> conferência com o instalador publicado')
for nome, h in esperado.items():
    print('  %-22s %s' % (nome, 'IGUAL' if sha(os.path.join(R, 'saida', nome)) == h else 'DIFERENTE (houve mudança na tradução ou no jogo)'))
roda('monta_instalador.py')
if '--sem-iscc' not in sys.argv:
    iscc = [p for p in glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe')) +
            glob.glob(r'C:\Program Files (x86)\Inno Setup 6\ISCC.exe') + glob.glob(r'C:\Program Files\Inno Setup 6\ISCC.exe')]
    if iscc:
        subprocess.run([iscc[0], '/Q', 'WayOfTheSamurai3_PTBR.iss'], cwd=os.path.join(R, 'instalador'), check=True)
        print('instalador em instalador/saida/')
    else:
        print('Inno Setup 6 não encontrado: compile instalador/WayOfTheSamurai3_PTBR.iss no ISCC.exe')
