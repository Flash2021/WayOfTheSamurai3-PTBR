# Traduz os textos da versão PC que ficam no executável (UTF-16, tabela de 4 ponteiros EN/FR/GE/JP em .data 0x53d9b0).
# Grava PT no lugar da string EN (cabe no espaço até a próxima string) e, quando não cabe ou é compartilhada
# com outro idioma, grava numa sobra do espaço da mensagem de idioma e muda só o ponteiro do EN.
# Uso: python exe_pt.py <exe original> <exe saída>
import struct, sys, hashlib

RD_RAW, RD_VA = 0x458a00, 0x45a000
va = lambda o: o - RD_RAW + RD_VA + 0x400000

# (offset da string EN no arquivo, texto PT) — base: coluna JP da tabela
NO_LUGAR = [
    (0x468e30, 'Sair do Jogo'),                         # ゲームを終了する
    (0x468ea0, 'Quer mesmo sair do jogo?'),             # 本当に終了しますか？
    (0x468f7c, 'Controle'),                             # コントローラー
    (0x469004, 'Mapear Comandos'),                      # 入力の再割り当て
    (0x4690a4, 'Teclas Padrão'),                        # 割り当てをリセットする
    (0x469138, 'Quer mesmo voltar todos os\ncomandos ao padrão?'),  # すべての割り当てをデフォルト設定に\nリセットしてよろしいですか？
    (0x4692b8, 'Aperte a tecla / botão / eixo\nque quer usar nesta ação\nou o botão direito do mouse\npara cancelar.'),
    (0x4695ac, 'Resolução'),                            # 解像度
    (0x46962c, 'Modo de Tela'),                         # 表示モード
    (0x469694, 'Janela'),
    (0x4696d4, 'Sem Bordas'),
    (0x469724, 'Tela Cheia'),
    (0x469768, 'Esta resolução está boa?'),             # この解像度でよろしいですか？
    (0x4698c8, 'Aplicar esta opção?'),                  # このオプションを適用してよろしいですか？
    (0x469a14, 'Carregar'),                             # 途中から
    (0x469a70, 'Salvar'),                               # データを保存する
    (0x469ae0, 'Sem Dados'),                            # データがありません
    (0x469b90, 'Idioma'),                               # 言語
    (0x469bf4, 'OK'),                                   # 決定
    (0x469c38, 'Perder dados não salvos\ne sair do jogo?'),  # セーブしていないデータを破棄して、\nゲームを終了しますか？
    (0x463608, 'O novo idioma só vale\n depois de reiniciar o jogo.'),
    (0x46ca70, 'Jogo %2d'),                             # nome do espaço de save
    (0x46da40, 'Controle %d'),
    (0x46dae0, 'Teclado'),
]
# Ações do Mapear Comandos: tabela EN de 24 ponteiros em 0x540298 (JP em 0x5402f8). Os textos PT são
# regravados em sequência no bloco das strings EN (0x46e05c..0x46e21c) e, o que não couber, na sobra
# do fim da seção .text (o VirtualSize dela é aumentado até o tamanho no arquivo).
TAB_ACOES = 0x540298
ACOES = ['Cima', 'Baixo', 'Esquerda', 'Direita',                                   # 上 下 左 右
         'Mover p/ Frente', 'Mover p/ Trás', 'Mover p/ Esquerda', 'Mover p/ Direita',  # 前移動 後移動 左移動 右移動
         'Câmera p/ Cima', 'Câmera p/ Baixo', 'Câmera p/ Esquerda', 'Câmera p/ Direita',  # カメラ上方向...
         'Ataque Forte', None, 'Ataque Fraco', 'Pular',                             # 強攻撃 (決定 = OK, já traduzido) 弱攻撃 ジャンプ
         'Pausa', 'Virar a Lâmina', 'Sacar Espada', 'Defender',                     # 一時停止 刀反転 武器を抜く ガード
         'Dogeza', 'Trocar Alvo', 'Atalho do Mapa', 'Andar/Correr']                 # 土下座 ターゲット変更 地図ショートカット 歩く/走る 切替
BLOCO = (0x46e05c, 0x46e21c)
TEXT_RAW, TEXT_VA = 0x400, 0x1000
# Strings novas guardadas na sobra do espaço da mensagem de idioma (0x463608..0x463690)
SOBRA_INI, SOBRA_FIM = 0x463608, 0x463690  # em 0x463690 começa um double (52.0)
NOVAS = [
    ('Português', [0x53dae0, 0x53dae4, 0x53dae8, 0x53daec, 0x1137d5]),  # "English" (rótulo do idioma que agora é PT)
    ('Data', [0x53dac0]),                                                    # só o EN; o FR continua com "Date"
]

def fim_slot(d, o):
    e = o
    while d[e:e+2] != b'\0\0': e += 2
    e += 2
    while d[e:e+2] == b'\0\0' and e < len(d): e += 2
    return e

def main(src, dst):
    d = bytearray(open(src, 'rb').read())
    livre = None
    for o, t in NO_LUGAR:
        lim = fim_slot(d, o)
        if o == SOBRA_INI: lim = SOBRA_FIM
        b = t.encode('utf-16le') + b'\0\0'
        assert len(b) <= lim - o, ('não cabe', hex(o), t, len(b), lim - o)
        d[o:lim] = b + b'\0' * (lim - o - len(b))
        if o == SOBRA_INI: livre = o + len(b)
    for t, refs in NOVAS:
        livre = (livre + 3) & ~3
        b = t.encode('utf-16le') + b'\0\0'
        assert livre + len(b) <= SOBRA_FIM, ('sobra pequena', t)
        old = va(0x4638a0) if t == 'Português' else va(0x469b70)
        for r in refs:
            assert struct.unpack_from('<I', d, r)[0] == old, (t, hex(r))
            struct.pack_into('<I', d, r, va(livre))
        d[livre:livre+len(b)] = b; livre += len(b)
    # ações
    pe = struct.unpack_from('<I', d, 0x3c)[0]; sh = pe + 24 + struct.unpack_from('<H', d, pe + 20)[0]
    assert d[sh:sh + 5] == b'.text'
    vs, _, rs = struct.unpack_from('<III', d, sh + 8)
    folga = (TEXT_RAW + vs + 3) & ~3, TEXT_RAW + rs
    assert not any(d[folga[0]:folga[1]])
    areas = [[BLOCO[0], BLOCO[1], lambda o: va(o)], [folga[0], folga[1], lambda o: o - TEXT_RAW + TEXT_VA + 0x400000]]
    usou_text = False
    d[BLOCO[0]:BLOCO[1]] = b'\0' * (BLOCO[1] - BLOCO[0])
    for i, t in enumerate(ACOES):
        if t is None: continue
        b = t.encode('utf-16le') + b'\0\0'
        for k, ar in enumerate(areas):
            if ar[0] + len(b) <= ar[1]:
                d[ar[0]:ar[0] + len(b)] = b; struct.pack_into('<I', d, TAB_ACOES + 4 * i, ar[2](ar[0]))
                ar[0] = (ar[0] + len(b) + 3) & ~3; usou_text |= k == 1; break
        else: raise SystemExit('ações não cabem: ' + t)
    # NÃO aumentar o VirtualSize da .text: com ele o jogo trava na tela do nome (0x4717e3). Sem ele a sobra
    # continua mapeada (mesma página) e os nomes aparecem normais — testado no jogo.
    # checksum do PE
    co = pe + 24 + 64; struct.pack_into('<I', d, co, 0); c = 0
    for k in range(0, len(d) // 4 * 4, 4):
        c += struct.unpack_from('<I', d, k)[0]; c = (c & 0xffffffff) + (c >> 32)
    c = (c & 0xffff) + (c >> 16); c = (c + (c >> 16)) & 0xffff
    struct.pack_into('<I', d, co, c + len(d))
    print('ações: bloco sobrou %d bytes; .text usada: %s' % (areas[0][1] - areas[0][0], usou_text))
    open(dst, 'wb').write(d)
    print('ok', dst, hashlib.sha1(d).hexdigest())

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
