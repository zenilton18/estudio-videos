#!/usr/bin/env bash
# Instala/reinstala as dependências do Meme Studio (idempotente). Tudo gratuito e open source.
set -euo pipefail
cd "$(dirname "$0")/.."
command -v ffmpeg >/dev/null || { echo "instalando ffmpeg (apt)"; sudo -n apt-get install -y ffmpeg 2>/dev/null || apt-get install -y ffmpeg; }
command -v node >/dev/null || { echo "ERRO: Node.js 18+ é necessário"; exit 1; }
python3 -c "import numpy" 2>/dev/null || pip3 install --quiet numpy
# Piper TTS (binário oficial, GitHub rhasspy/piper v1.2.0)
if [ ! -x tools/piper/piper ]; then
  echo "baixando Piper…"
  curl -fsSL https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_amd64.tar.gz -o /tmp/piper.tgz
  echo "467c17935d2a22dcce9dc9e08ba07485e29be813097e7cf08c5627aa09d32e42  /tmp/piper.tgz" | sha256sum -c -
  tar xzf /tmp/piper.tgz -C tools/ && rm /tmp/piper.tgz
fi
# Voz pt-BR (Edresson, CC BY 4.0) — GitHub oficial do Piper
if ! ls assets/voices/*.onnx >/dev/null 2>&1; then
  echo "baixando voz pt-BR…"
  mkdir -p assets/voices
  curl -fsSL https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-pt-br-edresson-low.tar.gz -o /tmp/voz.tgz
  echo "c68be522a526e77f49e90eeb4c13c01b4acdfeb635759f0eeb0eea8f16fd1f33  /tmp/voz.tgz" | sha256sum -c -
  tar xzf /tmp/voz.tgz -C assets/voices/ && rm /tmp/voz.tgz
fi
# Piper 1.8 (oficial OHF-Voice/piper1-gpl, via PyPI) num venv isolado — necessário p/ vozes "medium"
if [ ! -x tools/venv/bin/piper ]; then
  echo "instalando piper-tts 1.8.0 (venv)…"
  python3 -m venv tools/venv && tools/venv/bin/pip install --quiet piper-tts==1.8.0
fi
# Vozes pt-BR medium (CC0) do repositório oficial rhasspy/piper-voices no Hugging Face (opcional)
HF=https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR
baixar_voz(){ # nome md5_onnx
  local n=$1 dir=$2 md5=$3
  [ -f assets/voices/$n.onnx ] && return 0
  if curl -fsSL -m 300 "$HF/$dir/$n.onnx" -o assets/voices/$n.onnx.part && echo "$md5  assets/voices/$n.onnx.part" | md5sum -c - >/dev/null; then
    mv assets/voices/$n.onnx.part assets/voices/$n.onnx
    curl -fsSL "$HF/$dir/$n.onnx.json" -o assets/voices/$n.onnx.json
    echo "voz $n ok"
  else
    rm -f assets/voices/$n.onnx.part; echo "aviso: não consegui baixar $n (Hugging Face liberado na rede?)"
  fi
}
baixar_voz pt_BR-faber-medium faber/medium 9bf6f0670e3651512a786434bd0a6efe
baixar_voz pt_BR-cadu-medium cadu/medium 323b2ccfbe2d82de949cac94813855e7
baixar_voz pt_BR-jeff-medium jeff/medium 042dffe4bb69eb5e9f5cf97f951b1e59
# Remotion + fontes (versões travadas no package-lock.json)
[ -d remotion/node_modules/remotion ] || (cd remotion && npm ci --no-fund --no-audit)
mkdir -p remotion/public/fonts
cp --update=none remotion/node_modules/@fontsource/anton/files/anton-latin-400-normal.woff2 remotion/public/fonts/Anton.woff2 || true
cp --update=none remotion/node_modules/@fontsource/bangers/files/bangers-latin-400-normal.woff2 remotion/public/fonts/Bangers.woff2 || true
cp --update=none remotion/node_modules/@fontsource/playfair-display/files/playfair-display-latin-700-normal.woff2 remotion/public/fonts/Playfair700.woff2 || true
cp --update=none remotion/node_modules/@fontsource/playfair-display/files/playfair-display-latin-900-normal.woff2 remotion/public/fonts/Playfair900.woff2 || true
cp --update=none remotion/node_modules/@fontsource/inter/files/inter-latin-600-normal.woff2 remotion/public/fonts/Inter600.woff2 || true
# Sons e músicas (gerados por síntese)
ls assets/sfx/*.wav >/dev/null 2>&1 || python3 tools/gerar_sons.py
mkdir -p roteiros audios imagens videos-originais legendas renders
# Opcional: geração de cenários por IA (CPU). Rode: bash tools/instalar.sh --com-ia   (~5,5 GB + modelo 2 GB)
if [ "${1:-}" = "--com-ia" ]; then
  [ -x tools/venv-img/bin/python ] || { python3 -m venv tools/venv-img && tools/venv-img/bin/pip install --quiet torch diffusers transformers accelerate safetensors pillow; }
  HF_HUB_DISABLE_XET=1 tools/venv-img/bin/python -c "from diffusers import StableDiffusionPipeline as P; P.from_pretrained('IDKiro/sdxs-512-dreamshaper')" >/dev/null && echo "IA de imagens ok"
fi
echo "OK — rode: bash tools/verificar.sh"
