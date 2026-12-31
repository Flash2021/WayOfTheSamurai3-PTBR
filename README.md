# Way of the Samurai 3 — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/WayOfTheSamurai3-PTBR/releases/latest)** (`WayOfTheSamurai3_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o `WayOfTheSamurai3.exe` na pasta do jogo).
3. Abra o jogo pela Steam e deixe o idioma do jogo em **inglês**: o português entra no lugar dele (no menu de idiomas aparece como "Português").

**Tela branca ao abrir?** Em alguns PCs os vídeos do jogo aparecem como uma tela branca, mesmo sem a tradução. Só nesse caso, execute o instalador de novo e marque a opção **"Corrigir tela branca nos vídeos"** (ela vem desmarcada).

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos): os arquivos originais voltam. Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Tradução completa para português do Brasil, feita a partir do **japonês**, o idioma original do jogo (o inglês serviu só de referência), sem censura: palavrões, insultos e violência têm a mesma força do original. Honoríficos (-sama, -dono, -san, -hime) mantidos.

- Todas as falas da história, dos personagens e dos moradores, os finais, serviços (bicos), companheiras e os haicais de morte
- Scripts das cenas: legendas, letreiros, escolhas, lojas e ferreiro
- Itens, acessórios, espadas e peças, técnicas, nomes dos personagens, menus, opções, mapear comandos, tutoriais e mapa
- Imagens com texto refeitas no estilo do original: títulos dos menus, loja, ferreiro, resultado, menu do título e lista de idiomas
- Letras acentuadas (á ã í ó õ ú, ª º) acrescentadas à fonte do jogo e ao teclado da tela do nome

As vozes continuam em japonês ou inglês, como você escolher, com legendas em português. Continuam no original: os vídeos (logotipos e abertura, sem texto), o logotipo do jogo, os mapas desenhados em japonês (a versão inglesa também deixou) e o que a Steam mostra fora do jogo.

| Títulos dos menus (original × português) |
|---|
| <img src="docs/comparacoes/StatusUI_12.png" width="520"> |

Mais comparações em [docs/comparacoes](docs/comparacoes).

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

Tudo o que é preciso para refazer ou corrigir a tradução, menos os arquivos do jogo (é só ter o jogo instalado pela Steam).

| Pasta | Conteúdo |
|---|---|
| `texto/` | Original e tradução em TSV: `falas/` + `pt/` (falas), `sx/` + `pt_sx/` (scripts das cenas), `listas/` + `pt_listas/` (itens, espadas, técnicas, nomes, textos do jogo), `pt_extra/`, e o glossário com a ficha dos personagens |
| `ferramentas/` | Todos os scripts: leitura/gravação dos formatos (`bra.py`, `trans.py`, `sx.py`, `listas.py`, `fonte.py`, `nifimg.py`), extração, conferência (`verifica.py`, `sxv.py`, `lv.py`), fonte, imagens, executável, montagem (`aplica.py`), instalador e `refaz.py` (tudo em ordem) |
| `analise/` | Alinhamento dos scripts JP × US (`sx_alinhado2.json`), lista de opções e anotações usadas pelas ferramentas |
| `docs/` | Notas técnicas, comparações das imagens (original × PT) e, em `steam/`, o texto e a capa do guia da Steam |
| `instalador/` | Script do Inno Setup, modelo, LEIAME e imagens do instalador |

Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como refazer a tradução a partir daqui

Requer Windows, Python 3.12 (`pip install -r requirements.txt`), Inno Setup 6 e o jogo instalado pela Steam (com ou sem a tradução: se ela estiver instalada, os originais são lidos de `PTBR_Traducao\originais`).

1. Corrija o que precisar em `texto/` e confira com `python ferramentas/verifica.py`, `python ferramentas/sxv.py verifica` e `python ferramentas/lv.py verifica`.
2. `python ferramentas/refaz.py "C:/Program Files (x86)/Steam/steamapps/common/Way of the Samurai 3"` — copia e confere os originais (`backup/`), extrai o que precisa (`orig/`), gera fonte, teclado do nome, imagens e menu do título, monta `saida/` (US.bra, GL.bra, exe e os remendos), diz se o resultado é igual ao instalador publicado, atualiza o `.iss` e compila o instalador em `instalador/saida/`.
3. Para testar numa cópia do jogo, compile também com `ISCC.exe /DTeste instalador/WayOfTheSamurai3_PTBR.iss` (gera `teste.exe`, que instala com `/VERYSILENT /DIR=<pasta>`).

Detalhes dos formatos e armadilhas em [docs/notas_tecnicas.md](docs/notas_tecnicas.md). Para voltar ao original, desinstale ou use "Verificar integridade dos arquivos" na Steam.

## Aviso

Tradução feita por fã, gratuita e sem vínculo com os autores do jogo.
Way of the Samurai 3 é um jogo da Acquire / Spike Chunsoft; os direitos do jogo, dos textos e das imagens originais pertencem a eles.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
