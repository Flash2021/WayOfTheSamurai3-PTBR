"""Imagens do instalador com quadros do vídeo de abertura do jogo (lido da pasta do jogo, sem alterar nada).
icone.ico e creditos.bmp são os de todos os projetos."""
import os, sys, cv2
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = sys.argv[1] if len(sys.argv) > 1 else r'C:\Program Files (x86)\Steam\steamapps\common\Way of the Samurai 3'
def quadro(seg, video='S3_OP_Movie_01_color_inter.wmv'):
    c = cv2.VideoCapture(os.path.join(G, 'Movies', video)); c.set(cv2.CAP_PROP_POS_MSEC, seg * 1000)
    ok, f = c.read(); assert ok
    return Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
def corta(im, w, h, cx):
    esc = h / im.height; im = im.resize((round(im.width * esc), h), Image.LANCZOS)
    x = max(0, min(im.width - w, round(cx * im.width - w / 2))); return im.crop((x, 0, x + w, h))
D = os.path.join(R, 'instalador', 'imagens')
if __name__ == '__main__':
    a, b, cx = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    corta(quadro(a), 410, 785, cx).save(os.path.join(D, 'wizard.bmp'))
    corta(quadro(b), 138, 138, float(sys.argv[5])).save(os.path.join(D, 'wizard_pequena.bmp'))
    print('ok')
