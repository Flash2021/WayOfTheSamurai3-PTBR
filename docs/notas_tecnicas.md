# Way of the Samurai 3 — notas técnicas da tradução PT-BR

Versão Steam (appid 427510). O português entra no lugar do **inglês** (pacote `US.bra`). Base da tradução: o texto **japonês** (`JP.bra`); o inglês serviu de referência.

## Arquivos que a tradução altera
| Arquivo | O que muda |
|---|---|
| `US.bra` | falas, scripts, listas, fonte, teclado do nome, 11 texturas da interface, retângulos dos títulos |
| `GL.bra` | `US\LangSprites.nif` (menu do título, modo de tela e lista de idiomas, só da versão PC) |
| `WayOfTheSamurai3.exe` | textos dos menus de PC (opções, mapear comandos, sair, salvar/carregar) em UTF-16 |

O instalador guarda os originais em `PTBR_Traducao\originais` e confere tudo por SHA1 (`instalador/hashes.iss`).

## Pacotes .bra (PDA)
- Cabeçalho 16 B: `"PDA\0"`, versão 2, posição do índice (TOC), nº de entradas. TOC no fim: entradas de 24 B (`a, b, tamanho comprimido, tamanho real, u16 tamanho do nome, u16 flag, posição`) + nome em cp932.
- Cada arquivo: cabeçalho 16 B + deflate cru (`zlib`, wbits -15). `ferramentas/bra.py`.
- **Remendo:** `aplica.py grava_bra()` deixa o .bra original intacto, acrescenta no fim os arquivos trocados + um índice novo e regrava só os 16 bytes do cabeçalho. O instalador leva só a cauda (`*_remendo.bin` = u64 tamanho original + cabeçalho novo + cauda).

## Textos
- **Falas:** `Transition/*.l` (~783 arquivos) e `Transition/AsPackFile.l` (`ferramentas/pack.py`). Tabela de textos no fim do arquivo (u16 cont, u16 flag, ..., offsets, UTF-16 terminado em `\0`): `ferramentas/trans.py` (regrava idêntico). Extração: `extrai_falas.py` → `texto/falas/<grupo>.tsv` (id, JP, EN); tradução em `texto/pt/<grupo>.tsv` (id, PT). Conferência: `verifica.py` (mesmo nº de linhas nas opções, ≤ 520 px, sem tu/te).
- **Scripts .sx (TH00):** bytecode com saltos `#` relativos e referências negativas para nomes/textos; `ferramentas/sx.py` remonta byte a byte. Os scripts US têm 2 caminhos (legenda da voz JP e da dublagem EN): a estrutura US é alinhada à JP (`alinha_sx.py` → `realinha_sx.py` → `manual_sx.py` → `analise/sx_alinhado2.json`). Textos em `texto/sx` / `texto/pt_sx` (chave = texto-fonte JP ou `EN:...`); conferência `sxv.py verifica`.
- **Listas** (`ItemName`, `AccessroyText`, `NPCNameData`, `Bladename`, `SkillName`, `GameText`): `listas.py` (formatos), `texto/pt_listas/<L>.tsv` (chave = JP ou `EN:`); `ID:<n>#<k>` troca uma entrada pelo índice (ex.: `ID:117#0 Estilo`, o rótulo 構え do Perfil, porque o ":" fica em posição fixa). Conferência `lv.py verifica`; exceções de largura em `_ok_largura.txt`.
- `AsRonin_05` e `DefinitionToseiString` têm mapeamento próprio (`texto/pt_extra`, chave = índice JP). DefinitionToseiString: a tabela US aponta só para 0 e 0x3a → a 1ª string fica com 28 caracteres.
- ~9 mil falas que a própria versão US/FR deixou em japonês (AsTemplate*, *Test*, etc.) são conteúdo sem uso: mantidas. `MenuList`/`MenuWife` são menus de depuração.
- Largura em pixels com a fonte do jogo: `largura.py`.

## Fonte
- `FontTexture.nif` = DXT3 1024x7380 a partir do byte 252; `FontDatabase.l` = posições/larguras. `ferramentas/fonte.py` lê/grava (ida e volta idêntica).
- `gera_fonte.py`: desenha á ã í ó õ ú (e maiúsculas), ª º na última linha livre (y = 7346) e reponta é/ê/à/â/ç.
- **O FontDatabase.l não pode passar de 6909 entradas** (o original): as letras novas reaproveitam as francesas que o PT não usa (È Ù Ë Ï Û Î Œ Æ e minúsculas).
- Não existe ō/ū na fonte: ronin, ryo, ninpo sem mácron.

## Imagens
- `nifimg.py` acha `NiPixelData` (Gamebryo 20.3, DXT1/DXT5); `imagens.py` gera os rótulos no estilo do original (cor por linha, contorno, brilho, inpaint) e grava DXT com mipmaps (Pillow 13).
- `gera_imagens.py` → `saida_img/UI/*.nif` + prévias (`docs/comparacoes`). **Rodar sempre sem argumento**: com filtro ele regrava os outros .nif em inglês.
- "Mon" (no lugar de "Yen", GameUI) é montado com as letras da própria fonte do jogo, no lugar exato da tinta do original.
- **Retângulo visível dos títulos:** `US\UI\UV\UIChipUVMT.l`, registros de 32 B com 8 floats (largura, altura, u0, v0, u1, v1, x, y). O inglês cortava o PT ("Statu", "Situação" sem cedilha): `aplica.py uv_titulos()` abre os 14 retângulos de título para a textura inteira.
- `gera_langsprites.py` (GL.bra): Times New Roman com cor e brilho medidos no original; o jogo recorta cada sprite na largura do inglês.
- Teclado do nome (`US\UI\NameInput.l`, UTF-16): `gera_nameinput.py` troca as linhas francesas pelas letras do PT.
- Não traduzidos: logotipos, título, copyright, romaji (REN/HIT/SATSU...), mapas manuscritos em JP (a versão inglesa também deixou). Vídeos: só logos e abertura, sem texto.

## Executável
- `exe_pt.py`: tabela de 4 ponteiros EN/FR/GE/JP em `.data` 0x53d9b0. PT no lugar da string EN quando cabe; senão numa sobra e muda só o ponteiro EN. "English" vira "Português".
- **NÃO aumentar o VirtualSize da seção .text**: o jogo trava na tela do nome (0x4717e3). Sem isso a sobra continua mapeada (mesma página) e funciona.

## Tela branca nos vídeos
Em alguns PCs os vídeos aparecem brancos, mesmo sem a tradução (reprodutor DirectShow). `WayOfTheSamurai3.ini` → `[System] AltMoviePlayer=1` usa o outro reprodutor do jogo. O instalador oferece isso como opção desmarcada.

## Testar no jogo
- O jogo exige os 4 vídeos de `Movies`; para chegar rápido ao título, trocar por vídeos pretos curtos e devolver depois.
- Do Personagem, Espaço começa; o prólogo leva ~110 s; menus de escolha pelas setas; Espaço abre a pausa, Backspace volta.
