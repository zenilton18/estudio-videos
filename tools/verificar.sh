#!/usr/bin/env bash
# Confere se todas as peças do Meme Studio estão funcionando.
cd "$(dirname "$0")/.."
ok=0
chk(){ if eval "$2" >/dev/null 2>&1; then echo "✅ $1"; else echo "❌ $1"; ok=1; fi; }
chk "FFmpeg"                 "ffmpeg -version"
chk "Node.js"                "node --version"
chk "Python + numpy"         "python3 -c 'import numpy'"
chk "Piper TTS 1.8"          "echo teste | tools/venv/bin/piper -m assets/voices/$(cat assets/voices/PADRAO 2>/dev/null || echo pt_BR-cadu-medium).onnx -f /tmp/_t.wav"
chk "Voz pt-BR"              "ls assets/voices/*.onnx"
chk "Remotion"               "test -d remotion/node_modules/remotion"
chk "Fontes"                 "test -f remotion/public/fonts/Anton.woff2 -a -f remotion/public/fonts/Bangers.woff2"
chk "Efeitos sonoros"        "ls assets/sfx/boom.wav"
chk "Músicas"                "ls assets/music/divertida.wav"
chk "Navegador p/ render"    "ls /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell || test -n \"\$REMOTION_CHROME\" || ls ~/.cache/remotion"
[ -x tools/venv-img/bin/python ] && echo "✅ IA de imagens (SDXS, CPU)" || echo "ℹ️  IA de imagens não instalada (opcional: bash tools/instalar.sh --com-ia)"
nvidia-smi >/dev/null 2>&1 && echo "✅ GPU NVIDIA (ComfyUI possível)" || echo "ℹ️  Sem GPU NVIDIA: ComfyUI não recomendado (opcional)"
[ $ok = 0 ] && echo "Tudo pronto." || echo "Algo faltando: rode bash tools/instalar.sh (GPU é opcional)."
