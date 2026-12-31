# GL.bra: US\LangSprites.nif (menu do título, modo de tela e idioma da versão PC) em PT.
# Para cada item: acha tamanho/posição da Times desenhando o inglês sobre o original, ajusta o brilho
# (cor, raio, força) comparando com o original, e desenha o PT com os mesmos parâmetros.
# Uso: python gera_langsprites.py  -> saida_extra/GL/US/LangSprites.nif + saida_img/previa/LangSprites*.png
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(__file__)); import nifimg, imagens as I
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(R, 'orig/GL/US/LangSprites.nif')
OUT = os.path.join(R, 'saida_extra/GL/US/LangSprites.nif')
PV = os.path.join(R, 'saida_img/previa')
TIMES = 'C:/Windows/Fonts/times.ttf'

# (x0, x1, y0, y1 da área a limpar, alinhamento, inglês, PT)
ITENS = [
    (0, 288, 0, 32, 'centro', 'Download Contents', 'Conteúdo Extra'),
    (0, 288, 32, 64, 'centro', 'New Game', 'Novo Jogo'),
    (0, 288, 64, 96, 'centro', 'Continue Game', 'Continuar'),
    (0, 288, 96, 128, 'centro', 'Load Game', 'Carregar Jogo'),
    (0, 288, 128, 160, 'centro', 'Options', 'Opções'),
    (0, 288, 160, 192, 'centro', 'Quit To Desktop', 'Sair do Jogo'),
    (0, 288, 192, 229, 'centro', 'Press Any Key', 'Aperte Qualquer Tecla'),
    (288, 576, 0, 32, 'centro', 'Download Contents', 'Conteúdo Extra'),
    (288, 576, 32, 64, 'centro', 'New Game', 'Novo Jogo'),
    (288, 576, 64, 96, 'centro', 'Continue Game', 'Continuar'),
    (288, 576, 96, 128, 'centro', 'Load Game', 'Carregar Jogo'),
    (288, 576, 128, 160, 'centro', 'Options', 'Opções'),
    (288, 576, 160, 192, 'centro', 'Quit To Desktop', 'Sair do Jogo'),
    (288, 576, 192, 232, 'centro', 'Press Any Key', 'Aperte Qualquer Tecla'),
    (576, 768, 0, 44, 'esq', 'Windowed', 'Janela'),
    (576, 768, 44, 92, 'esq', 'Borderless', 'Sem Bordas'),
    (576, 768, 92, 140, 'esq', 'FullScreen', 'Tela Cheia'),
    (768, 1024, 0, 44, 'esq', 'English', 'Português'),
]

# cores medidas pixel a pixel no original: (cor do texto, alfa do texto, cor do brilho ou None)
ESTILO = {
    'normal': ((125, 93, 60), 1.0, None),
    'destaque': ((219, 210, 176), 1.0, (0, 0, 0)),
    'tecla0': ((230, 211, 144), 163 / 255, (0, 0, 0)),
    'tecla1': ((230, 211, 144), 1.0, (230, 211, 144)),
    'ouro': ((44, 31, 31), 1.0, (255, 219, 122)),
}
def estilo_de(x0, y0, en):
    if x0 >= 576: return 'ouro'
    if en == 'Press Any Key': return 'tecla0' if x0 == 0 else 'tecla1'
    return 'normal' if x0 == 0 else 'destaque'

def mascara(texto, tam, W, H, x, y, larg=None):
    """Máscara 0..1 do texto com a origem (x, y) = ponto esquerdo da linha de base.
    larg: largura máxima da tinta (estreita na horizontal se passar)."""
    f = ImageFont.truetype(TIMES, tam)
    im = Image.new('L', (W * 2, H), 0)
    ImageDraw.Draw(im).text((x + W // 2, y), texto, font=f, fill=255, anchor='ls')
    l, t, r, b = f.getbbox(texto, anchor='ls'); l += x + W // 2; r += x + W // 2
    if larg and r - l > larg:
        tira = im.crop((l, 0, r, H)).resize((int(larg), H), Image.LANCZOS)
        im = Image.new('L', (W * 2, H), 0); im.paste(tira, (l, 0))
    return np.asarray(im.crop((W // 2, 0, W // 2 + W, H))).astype(np.float32) / 255

def acha_pos(orig_a, texto, cx0, cx1, cy0, cy1):
    """Melhor tamanho e posição (x, linha de base) do inglês sobre o alfa do original (miolo)."""
    W, H = cx1 - cx0, cy1 - cy0
    alvo = orig_a
    melhor = None
    for tam in range(20, 33):
        f = ImageFont.truetype(TIMES, tam)
        l, t, r, b = f.getbbox(texto, anchor='ls')
        # posição inicial pelo bbox do alvo
        ys, xs = np.where(alvo > 0.5)
        if not len(xs): return None
        bx = xs.min() - l; by = ys.max()
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                m = mascara(texto, tam, W, H, bx + dx, by + dy)
                s = (m * alvo).sum() / np.sqrt((m * m).sum() * (alvo * alvo).sum() + 1e-6)
                if melhor is None or s > melhor[0]: melhor = (s, tam, bx + dx, by + dy)
    return melhor

def compoe(m, cor, glow_cor, glow_raio, glow_forca, glow_dil, alfa_txt=1.0):
    """Texto (m) com cor sólida por cima de um brilho desfocado."""
    H, W = m.shape
    out = np.zeros((H, W, 4), np.float32)
    if glow_forca > 0:
        g = nd.grey_dilation(m, size=(2 * glow_dil + 1, 2 * glow_dil + 1)) if glow_dil else m
        g = np.clip(nd.gaussian_filter(g, glow_raio) * glow_forca, 0, 1)
        out[..., :3] = glow_cor; out[..., 3] = g
    a1 = m * alfa_txt; a0 = out[..., 3]
    na = a1 + a0 * (1 - a1)
    rgb = (np.array(cor)[None, None] * a1[..., None] + out[..., :3] * (a0 * (1 - a1))[..., None]) / np.maximum(na, 1e-6)[..., None]
    out[..., :3] = rgb; out[..., 3] = na
    return out

def ajusta(orig, m, nome):
    """Cores fixas do estilo; ajusta só raio/força/espessura do brilho para o inglês reproduzir o original."""
    o = orig.astype(np.float32); oa = o[..., 3] / 255
    cor, alfa_txt, gc = ESTILO[nome]
    cor = np.array(cor, np.float32)
    glow_cor = np.array(gc if gc else (0, 0, 0), np.float32)
    fora = (m < 0.05) & (oa > 0.08) if gc else np.zeros_like(m, bool)
    melhor = None
    def premul(x):
        return np.concatenate([x[..., :3] * x[..., 3:4], x[..., 3:4] * 255], -1)
    op = premul(np.concatenate([o[..., :3], oa[..., None]], -1))
    for gd in (0, 1, 2):
        for gr in (0.6, 0.9, 1.2, 1.6, 2.0, 2.6, 3.3, 4.0):
            for gf in ((0,) if fora.sum() <= 10 else (0.3, 0.5, 0.8, 1.2, 1.7, 2.4, 3.2, 4.5, 6.0)):
                c = compoe(m, cor, glow_cor, gr, gf, gd, alfa_txt)
                e = np.abs(premul(c) - op).mean()
                if melhor is None or e < melhor[0]: melhor = (e, gr, gf, gd)
                if gf == 0: break
            if fora.sum() <= 10: break
        if fora.sum() <= 10: break
    return dict(cor=cor, alfa_txt=alfa_txt, glow_cor=glow_cor, glow_raio=melhor[1], glow_forca=melhor[2], glow_dil=melhor[3], erro=melhor[0])

def main():
    b, T, t, img = I.ler(SRC, 0)
    assert nifimg.formato(t) == 'RGBA'
    a = np.asarray(img).astype(np.float32).copy()
    novo = a.copy()
    teste = a.copy()
    for x0, x1, y0, y1, al, en, pt in ITENS:
        reg = a[y0:y1, x0:x1]
        faixa = (reg[..., 3] > 250).mean() > 0.9   # Download Contents: faixa preta opaca
        if faixa:
            fundo = reg[..., :3].copy()
            lum = reg[..., :3].mean(-1); alvo = np.clip((lum - 20) / 60, 0, 1)
        else:
            nm = estilo_de(x0, y0, en); lum = reg[..., :3].mean(-1); al_ = reg[..., 3] / 255
            if nm == 'destaque': alvo = al_ * np.clip((lum - 60) / 120, 0, 1)
            elif nm == 'ouro': alvo = al_ * np.clip((140 - lum) / 80, 0, 1) * (al_ > 0.9)
            else: alvo = al_
        p = acha_pos(alvo, en, x0, x1, y0, y1)
        s, tam, bx, by = p
        m_en = mascara(en, tam, x1 - x0, y1 - y0, bx, by)
        if faixa:
            cor = np.array((125, 93, 60.) if x0 == 0 else (219, 210, 176.))
            def desenha(m):
                o = np.zeros_like(reg); o[..., 3] = reg[..., 3]; o[..., :3] = cor * m[..., None]
                return o
            est = dict(erro=0, cor=cor)
        else:
            est = ajusta(reg, m_en, estilo_de(x0, y0, en))
            desenha = lambda m: (lambda c: np.concatenate([c[..., :3], c[..., 3:4] * 255], -1))(compoe(m, est['cor'], est['glow_cor'], est['glow_raio'], est['glow_forca'], est['glow_dil'], est['alfa_txt']))
        # posição do PT: centro igual ao do inglês, ou mesma margem esquerda
        f = ImageFont.truetype(TIMES, tam)
        l, _, r, _ = f.getbbox(en, anchor='ls'); cx = bx + (l + r) / 2
        l2, _, r2, _ = f.getbbox(pt, anchor='ls')
        tp = tam
        while (r2 - l2) > (x1 - x0) - 12 and tp > 14:
            tp -= 1; f = ImageFont.truetype(TIMES, tp); l2, _, r2, _ = f.getbbox(pt, anchor='ls')
        larg = None
        if al == 'esq':
            # o jogo recorta cada imagem desta coluna no tamanho do original: a tinta do PT
            # não pode passar da borda direita da tinta do inglês
            ys_, xs_ = np.where(alvo > 0.3); lim = xs_.max() + 1 - (bx + l)
            tp = tam
            f = ImageFont.truetype(TIMES, tp); l2, _, r2, _ = f.getbbox(pt, anchor='ls')
            while r2 - l2 > lim and tp > tam - 3:
                tp -= 1; f = ImageFont.truetype(TIMES, tp); l2, _, r2, _ = f.getbbox(pt, anchor='ls')
            if r2 - l2 > lim: larg = lim
        px = (cx - (l2 + r2) / 2) if al == 'centro' else bx + l - l2
        m_pt = mascara(pt, tp, x1 - x0, y1 - y0, px, by, larg)
        teste[y0:y1, x0:x1] = desenha(m_en)
        novo[y0:y1, x0:x1] = desenha(m_pt)
        print('%-18s tam %d pos (%d,%d) corr %.3f erro %.1f -> %s%s%s' % (en, tam, bx, by, s, est['erro'], pt, '' if tp == tam else ' (tam %d)' % tp, ' (estreitado p/ %d px)' % larg if larg else ''))
    os.makedirs(PV, exist_ok=True); os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im_novo = Image.fromarray(np.clip(novo, 0, 255).astype(np.uint8), 'RGBA')
    im_teste = Image.fromarray(np.clip(teste, 0, 255).astype(np.uint8), 'RGBA')
    # prévias: original | inglês refeito (teste do estilo) | PT, sobre fundo escuro e claro
    for nome, fundo in (('escuro', (60, 50, 40, 255)), ('claro', (200, 190, 170, 255))):
        P = Image.new('RGBA', (1024 * 3, 240), fundo)
        for i, im in enumerate((img, im_teste, im_novo)):
            P.alpha_composite(im.crop((0, 0, 1024, 240)), (1024 * i, 0))
        P.save(os.path.join(PV, 'LangSprites_%s.png' % nome))
    # RGBA sem compressão, 1 mip: grava os bytes direto
    bb = bytearray(b); w, h, _ = t['mips'][0]
    bb[t['data']:t['data'] + w * h * 4] = np.clip(novo, 0, 255).astype(np.uint8).tobytes()
    open(OUT, 'wb').write(bytes(bb)); print('ok', OUT)

if __name__ == '__main__':
    main()
