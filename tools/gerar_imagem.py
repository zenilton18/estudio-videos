#!/usr/bin/env python3
"""Gera imagens de cenário com IA local (CPU) usando SDXS-512-DreamShaper (licença OpenRAIL++, uso comercial permitido
com restrições de uso responsável). 1 passo de inferência -> rápido em CPU.

Uso:
    tools/venv-img/bin/python tools/gerar_imagem.py "prompt em inglês" imagens/saida.png [--seed 42] [--vertical]

--vertical gera 512x768; sem ele 512x512. A saída é sempre 1080x1920: imagem ampliada no centro
e a mesma imagem desfocada preenchendo em cima/embaixo.
"""
import argparse
import time
from pathlib import Path

import torch
from diffusers import StableDiffusionPipeline
from PIL import Image, ImageFilter

MODELO = "IDKiro/sdxs-512-dreamshaper"
ESTILO = ", highly detailed, vibrant colors, cinematic lighting, sharp focus"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("saida")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--vertical", action="store_true", help="512x768 (2:3) — evite: o modelo tende a duplicar objetos")
    ap.add_argument("--n", type=int, default=1, help="quantas variações (seeds seguidas)")
    a = ap.parse_args()

    torch.set_num_threads(max(1, torch.get_num_threads()))
    t0 = time.time()
    pipe = StableDiffusionPipeline.from_pretrained(MODELO, torch_dtype=torch.float32, safety_checker=None)
    pipe.set_progress_bar_config(disable=True)
    t1 = time.time()
    w, h = (512, 768) if a.vertical else (512, 512)
    for i in range(a.n):
        img = pipe(a.prompt + ESTILO, num_inference_steps=1, guidance_scale=0,
                   width=w, height=h, generator=torch.Generator().manual_seed(a.seed + i)).images[0]
        img = vertical_1080(img)
        saida = Path(a.saida) if a.n == 1 else Path(a.saida).with_stem(f"{Path(a.saida).stem}-{i + 1}")
        saida.parent.mkdir(parents=True, exist_ok=True)
        img.save(saida)
        print(f"ok {saida} {img.size}")
    print(f"carregar {t1 - t0:.1f}s | gerar {(time.time() - t1) / a.n:.1f}s/imagem")


def vertical_1080(img):
    """Encaixa a imagem em 1080x1920: imagem nítida no centro e cópia desfocada preenchendo o resto."""
    nitida = img.resize((1080, round(img.height * 1080 / img.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    fundo = img.resize((round(img.width * 1920 / img.height), 1920), Image.LANCZOS)
    x = (fundo.width - 1080) // 2
    fundo = fundo.crop((x, 0, x + 1080, 1920)).filter(ImageFilter.GaussianBlur(28))
    tela = fundo.copy()
    y = (1920 - nitida.height) // 2
    mascara = Image.new("L", nitida.size, 255)
    borda = 90  # transição suave entre nítida e desfocada
    for j in range(borda):
        v = int(255 * j / borda)
        for yy in (j, nitida.height - 1 - j):
            mascara.paste(v, (0, yy, nitida.width, yy + 1))
    tela.paste(nitida, (0, y), mascara)
    return tela


if __name__ == "__main__":
    main()
