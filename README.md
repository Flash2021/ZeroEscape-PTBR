# Zero Escape: The Nonary Games — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

Os dois jogos do pacote, num instalador só:
- **999: Nine Hours, Nine Persons, Nine Doors**
- **Virtue's Last Reward**

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/ZeroEscape-PTBR/releases/latest)** (`ZeroEscape_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o `ze1.exe` na pasta do jogo).
3. Abra o jogo pela Steam e deixe o idioma do **texto em inglês**: o português ocupa o lugar dele. As vozes podem ficar em japonês ou em inglês.

São necessários cerca de 750 MB livres durante a instalação.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos): os arquivos originais voltam. Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Tradução completa para português do Brasil, feita a partir do **texto japonês** (o inglês serviu de referência). Os nomes dos personagens são os da versão ocidental (Ace, Snake, June...), iguais aos da tela em inglês.

- História completa e todas as salas de enigmas dos dois jogos
- Menus, opções, avisos, tutorial, fluxograma e arquivos
- Imagens com texto: botões, jornal, bilhetes, placas, mapas e outras
- Vídeo de abertura de Virtue's Last Reward

Palavras que a versão japonesa também mostra em inglês nos painéis (CHECK, START, PAIR, SOLO e outras) ficaram como no original.

**Arquivo opcional:** alguns textos do 999 ("Yes/No", "No Data" e os nomes das salas no mapa) ficam dentro do executável, que não é alterado. O instalador oferece uma `d3d9.dll` que troca esses textos na memória (código em `ferramentas/dll/`). Se o antivírus reclamar ou se você usa ReShade, instale sem essa opção: o resto funciona igual.

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

⚠️ Os textos e as imagens contêm **spoilers** dos dois jogos.

| Pasta | Conteúdo |
|---|---|
| `traducao/` | 999: `lotes/` (id \| quem \| EN \| JP), `pt/` (id \| texto em PT) e `menus/`. Virtue's Last Reward: `vlr/lotes/` e `vlr/pt/`. `falas.tsv` e `vlr_falas.tsv`: textos originais EN + JP |
| `dados/` | Listas dos arquivos dos pacotes do jogo |
| `docs/` | Glossários, vozes dos personagens e decisões de tradução |
| `texturas/` | Imagens com texto: `original_en/` e `pt/` (PNG, para comparar), separadas em `999/` e `vlr/` |
| `ferramentas/` | Scripts Python (pacotes, roteiros, fontes, imagens e vídeo de abertura) e o código da `d3d9.dll` |
| `instalador/` | Script do Inno Setup, LEIAME e imagens |

Encontrou um erro? Abra uma *issue* dizendo em qual jogo, onde aparece e como está.

## Como gerar a tradução a partir do código

Requer Python 3.12 (Pillow, numpy, opencv), uma cópia do jogo em `teste/` e os dois pacotes originais (`ze1_data.bin` e `ze2_data_en_us.bin`) em `original/`. Os scripts supõem a pasta `C:/ZeroEscape_PTBR`; o vídeo também precisa do [FFmpeg](https://ffmpeg.org), e as imagens, de fontes livres do Google Fonts.

1. **999:** `insere.py`, `insere_menus.py` e os `faz_*.py`; juntar os resultados em `saida/tudo` e rodar `grava_bin.py aplica teste/ze1_data.bin saida/tudo`.
2. **Virtue's Last Reward:** `vlr_insere.py`, `vlr_monta.py`, `vlr_acentos.py saida/vlr` e `grava_bin.py aplica teste/ze2_data_en_us.bin saida/vlr` (`desfaz` volta ao original).
3. **Instalador:** `build_instalador2.py` e compile `instalador/ZeroEscape_PTBR.iss` no Inno Setup 6.

## Aviso

Tradução feita por fãs, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem a Spike Chunsoft.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
