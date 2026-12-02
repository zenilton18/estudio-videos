---
name: video-documentario
description: Cria um vídeo educativo vertical no estilo documentário (ilustrações, fusões suaves, títulos serifados, lupa, linhas e ondas animadas, legendas elegantes) sobre pesca, um produto da loja ou ciência. Use quando o usuário pedir vídeo educativo, documentário, "explica como funciona", curiosidade, ciência ou vídeo de produto que não seja meme.
---

# Vídeo documentário

Molde reutilizável: só muda o roteiro. Exemplo completo: `roteiros/isca-popper.json` (copie e adapte).

## Fluxo
1. **Pesquisa primeiro**: rode o agente `pesquisador` → `pesquisas/<slug>.md`. Só fatos **[confirmado]** viram afirmação.
2. **Roteiro para aprovação**: mostre ao usuário uma tabela (narração · na tela · fato/confiança) antes de gerar.
   Estrutura: gancho (pergunta/frase forte) → como funciona → ciência → como usar → erro comum → quando/onde → encerramento neutro.
   35–50 s, 7–9 cenas, frases faladas curtas. Regras de marca em `marca/marca.json` (sem plataformas, sem logo).
3. **Produto real**: se houver foto do produto, recorte o fundo (fundo claro: flood-fill a partir das bordas,
   ver histórico em `imagens/produtos/`) e salve PNG transparente em `imagens/produtos/<nome>.png`. Remova textos/medidas da foto do fornecedor.
4. **Cenários**: `bash tools/instalar.sh --com-ia` se `tools/venv-img` não existir; depois
   `HF_HUB_DISABLE_XET=1 tools/venv-img/bin/python tools/gerar_imagem.py "<cena>, painterly digital illustration" imagens/<slug>/<nome>.png --n 2`.
   - Descreva a **aparência**, não o nome popular em inglês ("peacock bass" gerou pavões). Ex.: "large freshwater fish with olive green body, yellow belly and three dark vertical stripes".
   - Evite pedir ação complexa com animais/pessoas (ataques, mãos): sai deformado. Faça a ação com efeitos (respingo, ondas) sobre cenário calmo.
   - Para posicionar efeitos sobre a imagem, sobreponha uma grade de % e olhe.
5. **Build**: `python3 tools/build.py roteiros/<slug>.json` (com `"tema": "documentario"`).
6. **Revisão**: mosaico de frames por cena + frames nos momentos dos efeitos; confira legibilidade, títulos (2 linhas ok), efeitos visíveis.
7. **Entrega**: MP4 (display attach) + legenda do post com hashtags, sem citar plataformas.

## Campos da cena (tema documentário)
| campo | exemplo |
|---|---|
| `fala` | narração; `*várias palavras*` = destaque laranja |
| `imagem` / `fundo` | `imagens/popper/rio-1.png` / cor CSS |
| `agua` (cena) | y% onde começa a água no cenário → água ondulando (descubra sobrepondo uma grade de %) |
| `camera` | `zoom_in` `zoom_out` `pan_esquerda` `pan_direita` `subir` `descer` `nenhuma` |
| `kicker`, `titulo` | `"você sabia?"`, `"A isca que *grita*"` |
| `sprites` | `[{"imagem","pos":[x%,y%],"largura":px,"anim":"boiar|nadar|entrar|zoom|tremer","toques":[s],"espelhar","agua":0.32}]` — `agua` = fração submersa: linha d'água, parte de baixo distorcida, reflexo, espuma/bolhas nos toques. **Posicione a isca abaixo da linha d'água do cenário** |
| `lupa` | `{"imagem","foco":[x%,y%] da imagem,"zoom":2.4,"pos":[x%,y%],"raio":190,"alvo":[x%,y%] na tela,"inicio":s}` |
| `ondas` | `[{"pos","tipo":"agua|som","intervalo":s,"direcao":rad,"cor","inicio"}]` |
| `linha` | `{"pontos":[[x,y],...],"inicio","dur"}` linha brilhante (ex.: linha lateral) |
| `sequencia` | `{"textos":["1…","2…","FISGA!"],"inicio","intervalo","pos","tamanho"}` |
| `respingo` | `{"pos","tempos":[s],"forte":true}` gotas; `forte` = explosão/ataque (coluna de água) |
| `bolhas`, `raios` | `true` |
| `sfx` | `ploc` `splash` `agua` `transicao_suave` + os do meme |

Música recomendada: `"musica": "ambiente"`, `volume_musica` 0.2–0.25, voz `velocidade` ≈ 1.08.

## Lições (vídeo da isca popper)
- Isca "em cima" do cenário parece colagem: use `agua` no sprite e na cena, e coloque o sprite **dentro** da área de água.
- Mostre o produto em todas as cenas de superfície (o usuário notou quando ele sumia).
- Efeitos que começam em t < 0.5 s acontecem durante a fusão com a cena anterior: comece eventos importantes em ≥ 0.55 s.
- Versão curta (~35 s): 6 cenas, juntar ideias afins (ouvido + linha lateral; quando/onde + encerramento).
