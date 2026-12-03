#!/usr/bin/env python3
"""Músicas tensas/assustadoras sintetizadas (numpy), sem direitos autorais.

uso: python3 tools/gerar_musica_tensa.py [duracao_s]  -> assets/music/{guerra,caixinha,montanha,postpunk}.wav
"Na Gruta do Rei da Montanha" (Grieg, 1875) é domínio público; o arranjo é gerado aqui.
"""
import os, sys, wave
import numpy as np

SR = 44100
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def reverb(x, seg=1.8, mix=0.35):
    n = int(seg * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * seg / 6))
    ir /= np.abs(ir).sum() ** 0.5 * 4
    m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
    return x * (1 - mix) + y * mix


def lowpass_fft(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def nota(n):  # n = semitons a partir de A4
    return 440 * 2 ** (n / 12)


def salvar(x, nome):
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    os.makedirs(os.path.join(RAIZ, "assets/music"), exist_ok=True)
    p = os.path.join(RAIZ, "assets/music", nome + ".wav")
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("ok", p)


def guerra(d):
    tt = t(d)
    drone = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (41.2, 41.5, 61.7, 82.1)) * 0.25
    drone = lowpass_fft(drone, 180) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt))
    vento = lowpass_fft(rng.standard_normal(len(tt)), 400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * tt + 1)) * 0.5
    sirene = np.sin(2 * np.pi * np.cumsum(700 + 220 * np.sin(2 * np.pi * 0.12 * tt)) / SR) * 0.05
    sirene *= np.clip(np.sin(2 * np.pi * 0.04 * tt), 0, 1)
    coracao = np.zeros_like(tt)
    k, per = 0.8, 1.0
    while k < d - 0.5:
        for off, a in ((0, 1.0), (0.18, 0.7)):
            i = int((k + off) * SR); n = int(0.25 * SR)
            if i + n < len(tt):
                s = np.arange(n) / SR
                coracao[i:i + n] += a * np.sin(2 * np.pi * (55 - 25 * s) * s) * np.exp(-s * 18)
        k += per; per = max(0.55, per * 0.985)  # acelera
    return reverb(drone * 0.8 + vento + sirene + coracao * 1.4, 2.5, 0.4)


def caixinha(d):
    tt = t(d)
    x = np.zeros_like(tt)
    # melodia original em lá menor, lenta e repetitiva
    mel = [0, 3, 7, 5, 3, 2, -1, 0, None, 0, 3, 7, 8, 7, 5, 3, 2, None, 3, 2, -1, -4, -1, 0, None, None]
    bpm = 84; dur = 60 / bpm / 2
    i = 0; k = 0.3
    while k < d - 1:
        n = mel[i % len(mel)]; i += 1
        if n is not None:
            f = nota(n + 12) * (1 + 0.004 * np.sin(k * 3))  # leve desafinação
            s = np.arange(int(1.6 * SR)) / SR
            tom = sum(a * np.sin(2 * np.pi * f * m * s) * np.exp(-s * dcy) for m, a, dcy in ((1, 1, 3), (2.76, .35, 7), (5.4, .15, 12)))
            j = int(k * SR); x[j:j + len(s)] += tom[: len(x) - j]
        k += dur
    x *= 1 + 0.15 * np.sin(2 * np.pi * 0.4 * tt)  # "fita" oscilando
    grave = np.sin(2 * np.pi * 55 * tt) * 0.15 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * tt))
    chiado = (rng.random(len(tt)) > 0.9993) * rng.standard_normal(len(tt)) * 0.6 + lowpass_fft(rng.standard_normal(len(tt)), 3000) * 0.015
    return reverb(x * 0.5 + grave, 2.2, 0.45) + chiado


def montanha(d):
    tt = t(d)
    x = np.zeros_like(tt)
    B = -10  # si3
    frase = [0, 2, 3, 5, 7, 3, 7, None, 6, 2, 6, None, 5, 1, 5, None,
             0, 2, 3, 5, 7, 3, 7, 12, 10, 7, 3, 7, 10, None, None, None]
    k, i, beat = 0.4, 0, 0.42
    while k < d - 0.3:
        n = frase[i % len(frase)]; i += 1
        if n is not None:
            f = nota(B + n - 12)
            L = int(0.5 * SR); s = np.arange(L) / SR
            som = np.sign(np.sin(2 * np.pi * f * s)) * 0.6 + np.sin(2 * np.pi * f / 2 * s)
            som *= np.exp(-s * 7) * np.minimum(1, s * 200)
            j = int(k * SR); x[j:j + L] += som[: len(x) - j]
        if i % len(frase) == 0:
            beat = max(0.2, beat * 0.85)  # acelera a cada repetição, como no original
        if i % 4 == 1:  # tambor
            L = int(0.4 * SR); s = np.arange(L) / SR
            j = int(k * SR); x[j:j + L] += (np.sin(2 * np.pi * (70 - 30 * s) * s) * np.exp(-s * 9) * 1.2)[: len(x) - j]
        k += beat
    x = lowpass_fft(x, 900)
    drone = np.sin(2 * np.pi * nota(B - 24) * tt) * 0.2
    return reverb(x + drone, 1.5, 0.3)


def postpunk(d):
    """Post-punk/coldwave anos 80 original: bateria eletrônica seca, baixo em colcheias, teclado frio."""
    tt = t(d); n = len(tt)
    bpm = 126; b = 60 / bpm; e = b / 2
    x = np.zeros(n); bat = np.zeros(n)

    def put(buf, k, som):
        j = int(k * SR)
        if j < n:
            buf[j:j + len(som)] += som[: n - j]

    s = np.arange(int(0.35 * SR)) / SR
    bumbo = np.sin(2 * np.pi * (48 + 90 * np.exp(-s * 30)) * s) * np.exp(-s * 9)
    caixa = (rng.standard_normal(len(s)) * np.exp(-s * 16) + np.sin(2 * np.pi * 190 * s) * np.exp(-s * 20)) * 0.6
    ch = lowpass_fft(rng.standard_normal(int(0.05 * SR)), 9000)
    ch = (ch - lowpass_fft(ch, 6000)) * np.exp(-np.arange(len(ch)) / SR * 80) * 1.5
    prog = [-10, -14, -7, -12]  # Si m, Sol, Ré, Lá (i-VI-III-VII)
    k = 0.0; passo = 0
    while k < d:
        compasso = int(k / (4 * b)); raiz = prog[compasso % 4]
        if passo % 8 in (0, 4): put(bat, k, bumbo)
        if passo % 8 in (2, 6): put(bat, k, caixa)
        put(bat, k, ch * (0.6 if passo % 2 else 1))
        f = nota(raiz - 24)
        L = int(e * SR * 0.95); ss = np.arange(L) / SR
        baixo = sum(np.sign(np.sin(2 * np.pi * f * dt * ss)) for dt in (1, 1.006)) * 0.35 * np.exp(-ss * 4)
        put(x, k, baixo)
        k += e; passo += 1
    x = lowpass_fft(x, 700)
    # teclado: acordes menores longos, desafinados
    pad = np.zeros(n)
    for c in range(int(d / (4 * b)) + 1):
        raiz = prog[c % 4]; maior = c % 4 in (1, 2, 3)
        L = int(4 * b * SR); ss = np.arange(L) / SR
        som = sum(np.sign(np.sin(2 * np.pi * nota(raiz + iv - 12) * dt * ss))
                  for iv in (0, 4 if maior else 3, 7) for dt in (0.997, 1.003))
        som *= np.minimum(1, ss * 3) * np.minimum(1, (L / SR - ss) * 4) * 0.08
        put(pad, c * 4 * b, som)
    pad = lowpass_fft(pad, 1500)
    # melodia simples e original, entra no 3º compasso
    mel = [7, None, 5, 3, 2, None, 3, None, 5, None, 3, 2, 0, None, None, None]
    lead = np.zeros(n); k = 8 * b; i = 0
    while k < d:
        m = mel[i % len(mel)]; i += 1
        if m is not None:
            L = int(e * 1.8 * SR); ss = np.arange(L) / SR
            put(lead, k, np.sin(2 * np.pi * nota(-10 + m) * ss + 0.6 * np.sin(2 * np.pi * 5 * ss)) * np.exp(-ss * 3) * 0.25)
        k += e
    return reverb(x + pad + lead, 1.6, 0.35) + reverb(bat, 0.6, 0.15) * 0.9


if __name__ == "__main__":
    d = float(sys.argv[1]) if len(sys.argv) > 1 else 30
    salvar(guerra(d), "guerra")
    salvar(caixinha(d), "caixinha")
    salvar(montanha(d), "montanha")
    salvar(postpunk(d), "postpunk")
