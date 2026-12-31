import sys,io,re,subprocess
X=dict(l.split('=') for l in """黒塗り=Tinta Preta
茶塗り=Tinta Marrom
緑塗り=Tinta Verde
朱塗り=Tinta Rubra
緋紋=Brasão Rubro
地龍=Dragão da Terra
神儀=Rito Divino
刻死=Hora da Morte
鉄身=Corpo de Ferro
紅入=Veio Rubro
白鷺=Garça Branca
紅雲=Nuvem Rubra
黒漆=Laca Preta
金巻き=Faixa Dourada
茶巻=Faixa Marrom
藍巻=Faixa Anil
碧巻=Faixa Jade
白巻=Faixa Branca
白銀龍=Dragão de Prata
黄金虎=Tigre Dourado
鷹目=Olho de Falcão
叢雲月=Lua Murakumo
立直=Riichi
白木=Madeira Crua
愚骨=Osso Tolo
鮫鰭=Barbatana
黒鉄=Ferro Negro
墨染め=Nanquim
緋染め=Rubra
翠染め=Esmeralda
鳶染め=Castanha
削木=Madeira Talhada
純黒=Negro Puro
淡雲=Nuvem Pálida
夢見=Sonhadora
忍刀=Espada Ninja
暁=Aurora
蜻蛉=Libélula
華月=Flor e Lua
飛鳥秘伝=Segredo Asuka
雲神=Deus da Nuvem
火神=Deus do Fogo
森神=Deus da Mata
土神=Deus da Terra
唐獅子=Leão Chinês
無神=Sem Deus
桃源=Paraíso
鬼百合=Lírio-Tigre
巌窟=Caverna
黒牡丹=Peônia Negra
茶の葉=Folha de Chá
新緑=Verde Novo
紅葉=Folhas Rubras
斬頸=Corta-Pescoço
八岐=Oito Cabeças
棘=Espinho
羅刹=Rasetsu
黒彫=Entalhe Preto
一田文字=Cruz
角鉄=Ferro Quadrado
牙龍=Presa de Dragão
花影=Sombra de Flor
八角=Octógono
徒花=Flor Estéril
雷龍=Dragão do Trovão
風虎=Tigre do Vento
鷹狩=Falcoaria
花月=Flor e Lua
打鉄=Ferro Forjado
悪骨=Osso Mau
鮫顎=Queixada
小太刀=Kodachi
木墓=Túmulo de Madeira
無華=Sem Flor
雲霞=Nuvem e Névoa
胡蝶=Borboleta
蜻蛉羽=Asa de Libélula
紅月=Lua Rubra
長刀=Espada Longa
烏金=Ouro Negro
不刀=Não-Espada
輝銀=Prata Brilhante
鬼薊=Cardo do Ogro
地金=Metal Bruto
権化=Encarnação
蛇師=Encantador
絶門=Portão Final
黒地拵え=Fundo Preto
茶地拵え=Fundo Marrom
緑地拵え=Fundo Verde
朱地拵え=Fundo Escarlate
土器色=Cor de Barro
黒鬼=Ogro Negro
白菊=Crisântemo Branco
金毘羅=Konpira
角皮=Couro de Chifre
茶金細工=Ouro Marrom
天=Céu
地=Terra
鷹羽=Pena de Falcão
霞月=Lua Enevoada
地鉄=Ferro Bruto
鬼骨=Osso de Ogro
鮫眼=Olho de Tubarão
墨拵え=Nanquim
緋拵え=Rubro
翠拵え=Esmeralda
鳶拵え=Castanho
木槌=Marreta
森森=Floresta Densa
雲影=Sombra de Nuvem
舞胡=Bailarina
蜻蛉眼=Olho de Libélula
妖月=Lua Sinistra
自明=Evidente
神楽=Kagura
紫衣=Manto Roxo
鬼桜=Cerejeira do Ogro
緑皮=Casca Verde
邪艶=Brilho Maligno
鋼=Aço
赤尾=Cauda Vermelha
白雲=Nuvem Branca
番=Sentinela
散花=Pétalas ao Vento
露=Orvalho
金染め=Tinta Dourada
白銀=Prata
黄金=Ouro
鷹巣=Ninho de Falcão
明月=Lua Cheia
一発=Ippatsu
邪骨=Osso Maligno
鮫尾=Cauda de Tubarão
黒点=Ponto Negro
不動=Fudo
夏雲=Nuvem de Verão
幻夢=Sonho Ilusório
蜻蛉頭=Cabeça de Libélula
影月=Lua Sombria
金剛=Diamante
仙刃=Eremita
唐草=Arabesco
鬼蓮=Lótus do Ogro
金工=Ourives
三眼=Três Olhos
鉄削=Ferro Raspado
剣斬=Corta-Espada
鍛冶屋の良心=Consciência do Ferreiro
葵=Malva
羅紗掻=Cardo
落花=Flor Caída
御柳=Tamargueira
桜耀=Luz de Cerejeira
藍金細工=Ouro Anil
葉金細工=Folha de Ouro
鈍金細工=Ouro Fosco
鉄塊=Bloco de Ferro
種子=Arcabuz
未来=Futuro
機械仕掛=Mecânica
紙=Papel
鉄人=Chef de Ferro
灰金愚=Viking""".split('\n'))
T=[('の槍刀身','Ponta de Lança'),('の長刀身','Lâmina Longa'),('の小刀身','Lâmina Curta'),('の刀身','Lâmina'),('の削刃','Fio Serrado'),('の錆刀','Lâmina Oxidada'),
   ('の槍鍔','Guarda de Lança'),('の鍔','Guarda'),('の槍柄頭','Pomo de Lança'),('の柄頭','Pomo'),('の槍柄','Cabo de Lança'),('の小柄','Cabo Curto'),('の柄','Cabo')]
T2=[('な刀身','Lâmina','Moderna'),('な鍔','Guarda','Moderna'),('な柄頭','Pomo','Moderno'),('な柄','Cabo','Moderno'),
    ('海で取れた刀身','Lâmina','Pescada no Mar'),('海で取れた鍔','Guarda','Pescada no Mar'),('海で取れた柄頭','Pomo','Pescado no Mar'),('海で取れた柄','Cabo','Pescado no Mar'),
    ('畑で取れた刀身','Lâmina','Colhida na Horta'),('畑で取れた鍔','Guarda','Colhida na Horta'),('畑で取れた柄頭','Pomo','Colhido na Horta'),('畑で取れた柄','Cabo','Colhido na Horta')]
out=[];falta=[]
for l in sys.stdin.read().split('\n'):
    if not l: continue
    i,k,j,e=l.split('\t')
    if not re.match('^[刃鍔柄頭]・',j): continue
    b=j[2:]; r=None
    for suf,tipo,nm in T2:
        if b.endswith(suf): r=tipo+': '+nm
    if not r:
        for suf,tipo in T:
            if b.endswith(suf):
                x=b[:-len(suf)]
                if x in X: r=tipo+': '+X[x]
                break
    if r: out.append(i+'\t'+r)
    else: falta.append(l)
print('\n'.join(out))
sys.stderr.write('FALTA:\n'+'\n'.join(falta)+'\n')
