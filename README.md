# 🎬 Meme Studio

Produção automatizada de vídeos de meme verticais (TikTok, Reels, Shorts): **uma ideia → MP4 pronto**.
Tudo local, gratuito e open source: sem APIs pagas, sem créditos.

## Como usar (com o Claude)

Abra o Claude Code nesta pasta e peça:

> Crie um meme engraçado sobre alguém que gastou todo o salário em compras

A skill `meme-video` escreve o roteiro, gera narração, legendas, efeitos e música, renderiza e confere o vídeo.

## Como usar (manual)

```bash
bash tools/instalar.sh          # 1ª vez numa máquina/sessão nova (~15 s + downloads)
bash tools/verificar.sh         # confere se está tudo funcionando
python3 tools/build.py roteiros/salario-em-compras.json
# → renders/salario-em-compras.mp4
```

Pré-visualizar/editar visualmente: `cd remotion && npx remotion studio` (abre o Remotion Studio).

## Estrutura

| pasta | conteúdo |
|---|---|
| `roteiros/` | roteiros `.json` (entrada) e `.md` (roteiro legível gerado) |
| `audios/<slug>/` | narração por cena + `mix.wav` final |
| `imagens/` | suas imagens para usar como fundo (`"imagem": "imagens/x.png"`) |
| `videos-originais/` | vídeo renderizado sem áudio (intermediário) / vídeos brutos seus |
| `legendas/` | `.srt` + tempos por palavra `.palavras.json` |
| `remotion/` | projeto Remotion (React): `src/Meme.tsx` é o motor visual |
| `renders/` | **vídeos finais** `.mp4` + miniatura `.jpg` |
| `assets/` | `sfx/` efeitos · `music/` músicas · `voices/` vozes Piper · `fonts/` |
| `tools/` | `build.py` (pipeline) · `gerar_sons.py` · `instalar.sh` · `verificar.sh` · `ROTEIRO.md` (formato) |
| `.claude/skills/` | skill `meme-video` + skills oficiais do Remotion |

## Ferramentas e licenças

| ferramenta | uso | licença / custo |
|---|---|---|
| FFmpeg | mixagem, ducking, loudness (-14 LUFS), mux | LGPL/GPL · grátis |
| Remotion 4.0.548 | vídeo em React (1080x1920, 30 fps) | grátis p/ indivíduos e empresas de até 3 pessoas; acima disso exige licença paga |
| Piper TTS 1.8.0 (`tools/venv`, OHF-Voice/piper1-gpl) | narração local pt-BR | GPL-3 · grátis (o áudio gerado é seu) |
| Vozes `pt_BR-faber/cadu/jeff-medium` | narração (padrão em `assets/voices/PADRAO`) | CC0 · grátis |
| Voz `pt-br-edresson-low` (+ Piper 1.2.0 reserva) | narração alternativa | CC BY 4.0 (dê crédito: "voz: Edresson Casanova / Piper") |
| Anton, Bangers | fontes das legendas | OFL · grátis |
| Efeitos e músicas | sintetizados por `tools/gerar_sons.py` | seus, sem direitos de terceiros |
| Skills Remotion | `remotion-dev/skills` (oficial) | — |

## Limitações conhecidas

- **Voz**: 4 vozes pt-BR (Faber, Cadu, Jeff = medium; Edresson = low). Escolha por vídeo com
  `"voz": {"nome": "pt_BR-cadu-medium"}` ou mude a padrão em `assets/voices/PADRAO`. As vozes medium vêm do
  Hugging Face (precisa estar liberado na rede do ambiente).
- **Sincronia das legendas**: estimada pelo tamanho das palavras (boa, mas não perfeita). Alinhamento exato exigiria Whisper.
- **Visuais**: personagens são emojis animados + cenários. Sem GPU não há geração de imagens por IA (ComfyUI).
  Para fotos/cenas próprias, coloque em `imagens/` e use o campo `imagem`.
- **ComfyUI**: requer GPU NVIDIA (≥8 GB VRAM recomendado). Não instalado neste ambiente.
