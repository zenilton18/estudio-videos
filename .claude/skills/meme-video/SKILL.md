---
name: meme-video
description: Cria um vídeo de meme vertical (1080x1920, 15–60s, MP4) completo a partir de uma ideia ou tema — roteiro, cenas, narração local, legendas animadas, efeitos sonoros, música e render final. Use sempre que o usuário pedir um meme, vídeo viral, vídeo para TikTok/Reels/Shorts, ou disser "crie um meme/vídeo sobre…".
---

# Meme Video (Meme Studio)

Pipeline 100% local e gratuito: Piper (voz) → FFmpeg (áudio) → Remotion (vídeo). Raiz do projeto: o diretório que contém `tools/build.py`.

## Fluxo — faça tudo, não pare no roteiro

1. **Verifique o ambiente** (rápido): `bash tools/verificar.sh`. Se algo faltar, rode `bash tools/instalar.sh`.
2. **Escreva o roteiro** em `roteiros/<slug>.json` seguindo `tools/ROTEIRO.md` (leia-o se não lembrar os campos).
   - **Cenários com IA (opcional, se `tools/venv-img` existir)**: gere um fundo por cena antes do build —
     `HF_HUB_DISABLE_XET=1 tools/venv-img/bin/python tools/gerar_imagem.py "<prompt em inglês>, cartoon style background" imagens/<slug>/<cena>.png --n 2`
     (≈3 s/imagem; gera 1080x1920 com preenchimento desfocado). Olhe as variações, escolha a melhor e use `"imagem": "imagens/<slug>/<cena>-1.png"`.
     Prompts: só o **cenário** (lugar, luz, objetos), sem pessoas/texto — personagens continuam sendo emojis. Não use `--vertical` (duplica objetos).
     Nunca gere imagens de pessoas reais.
3. **Gere o vídeo**: `python3 tools/build.py roteiros/<slug>.json` (≈1–2 min para 30s).
4. **Confira de verdade** antes de entregar:
   - `ffprobe` → 1080x1920, h264 + aac, duração 15–60s;
   - monte um mosaico de frames (um por cena) com ffmpeg `select=...,scale=270:480,tile=4x2` e **olhe a imagem**: legenda legível e sem sobrepor elementos, personagens visíveis, nada cortado.
   - Corrija o roteiro (ou o componente) e renderize de novo se algo estiver errado.
5. **Entregue**: envie `renders/<slug>.mp4` ao usuário (SendUserFile, se disponível) e resuma em poucas linhas: roteiro por cena (está em `roteiros/<slug>.md`), duração, legendas em `legendas/<slug>.srt`, e uma sugestão de legenda/hashtags para o post.

## Como escrever um meme que prende

- **Gancho em ≤2s**: a primeira cena já é absurda, um "POV:", uma pergunta ou uma afirmação chocante. Nada de introdução.
- **Estrutura**: gancho → situação normal → escalada absurda (2–3 cenas) → virada/punchline → final curto (bom para loop).
- **Duração**: 15–40s ideal; 5–9 cenas de 2–5s; falas curtas (≤15 palavras por cena), linguagem falada brasileira.
- **Ritmo visual**: varie `camera` e `transicao` a cada cena; use `punch`/`tremer` no clímax; `choque` + `boom` no momento da revelação; `texto` com "X MINUTOS DEPOIS…" + `scratch` para corte temporal; `noticia` para "plantão urgente"; `chat` para conversas.
- **Ênfase**: no máximo uma `*palavra*` por cena — gera zoom de impacto e fica vermelha.
- **Som**: 2–4 efeitos por vídeo nos pontos-chave (não em toda cena). `caching` para dinheiro, `erro`/`trombone_triste` para fracasso, `boom` para revelação, `risada` no fim.
- **TTS**: escreva números e siglas por extenso na `fala` ("dois reais e trinta", "pix" ok); use dígitos só em `texto_tela`/`manchete`.
- **Personagens**: emojis expressivos (🤑😇🤪😱💀🥲🫠🤡🗿) com animações diferentes; 1 protagonista + objetos de cena.

## Limites e cuidados

- Não use rosto/voz de pessoas reais nem imite políticos/celebridades (deepfake). Sátira com personagens inventados é ok.
- Sem músicas/sons protegidos: use só `assets/` (gerados por `tools/gerar_sons.py`) ou arquivos que o usuário fornecer.
- Nada de serviços pagos ou APIs com crédito sem autorização explícita do usuário.
- Ajustes visuais avançados: `remotion/src/Meme.tsx` (consulte a skill `remotion-best-practices`). Rode `npx tsc -p remotion` após editar.
