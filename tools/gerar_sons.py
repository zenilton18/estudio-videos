#!/usr/bin/env python3
"""Gera a biblioteca de efeitos sonoros e músicas de fundo por síntese (sem downloads,
sem direitos autorais). Saída: assets/sfx/*.wav e assets/music/*.wav (44.1 kHz)."""
import wave
from pathlib import Path

import numpy as np

SR = 44100
ROOT = Path(__file__).resolve().parent.parent
SFX = ROOT / "assets" / "sfx"
MUS = ROOT / "assets" / "music"
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.005, r=0.2, curve=4.0):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    x = np.linspace(0, 1, n - na)
    e[na:] = np.exp(-curve * x) if r else 1
    return e


def lowpass(x, cutoff):
    # filtro de 1 polo simples (cutoff pode ser array)
    cutoff = np.broadcast_to(cutoff, x.shape)
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def save(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    pcm = (x * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def sweep(f0, f1, d, shape="sin"):
    tt = t(d)
    f = np.geomspace(f0, f1, len(tt))
    ph = 2 * np.pi * np.cumsum(f) / SR
    if shape == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1) - 1
    if shape == "sq":
        return np.sign(np.sin(ph))
    return np.sin(ph)


def tone(f, d, shape="sin"):
    return sweep(f, f, d, shape)


# ---------------- EFEITOS ----------------
def boom():  # "vine boom": grave profundo com ataque
    d = 1.4
    x = sweep(110, 38, d) * env(len(t(d)), 0.002, 1, 3.0)
    x += 0.5 * sweep(220, 70, d, "saw") * env(len(t(d)), 0.002, 1, 9)
    x = np.tanh(2.5 * x)
    return norm(lowpass(x, 900))


def whoosh():
    d = 0.55
    n = rng.normal(size=len(t(d)))
    cut = np.concatenate([np.geomspace(300, 6000, len(n) // 2), np.geomspace(6000, 400, len(n) - len(n) // 2)])
    e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
    return norm(lowpass(n, cut) * e, 0.7)


def pop():
    d = 0.12
    return norm(sweep(900, 250, d) * env(len(t(d)), 0.001, 1, 12), 0.8)


def ding():
    d = 1.5
    x = sum(a * tone(f, d) for f, a in [(1568, 1), (3136, 0.4), (4700, 0.2)])
    return norm(x * env(len(t(d)), 0.001, 1, 4), 0.7)


def caching():  # caixa registradora
    a = ding()[: int(SR * 1.2)]
    d = 0.25
    clk = rng.normal(size=len(t(d))) * env(len(t(d)), 0.001, 1, 25)
    out = np.zeros(int(SR * 1.3))
    out[: len(clk)] += lowpass(clk, 3000) * 0.8
    out[int(SR * 0.08): int(SR * 0.08) + len(a)] += a
    return norm(out, 0.8)


def boing():
    d = 0.7
    tt = t(d)
    f = 180 + 120 * np.sin(2 * np.pi * 14 * tt) * np.exp(-3 * tt) + 120 * tt
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.002, 1, 4)
    return norm(x, 0.8)


def buzzer():  # resposta errada
    d = 0.8
    x = tone(110, d, "saw") + 0.7 * tone(116, d, "sq")
    e = np.ones(len(x))
    e[-int(0.05 * SR):] = np.linspace(1, 0, int(0.05 * SR))
    return norm(lowpass(x, 2200) * e, 0.6)


def sad_trombone():
    notes = [(392, 0.45), (370, 0.45), (349, 0.45), (330, 1.4)]
    out = []
    for i, (f, d) in enumerate(notes):
        tt = t(d)
        vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * tt) if i == 3 else 0)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        x = sum(np.sin(k * ph) / k for k in range(1, 7))
        e = np.minimum(1, np.minimum(tt / 0.04, (d - tt) / 0.08))
        out.append(lowpass(x * e, 1500))
    return norm(np.concatenate(out), 0.6)


def scratch():  # disco arranhado
    d = 0.5
    tt = t(d)
    f = 400 + 1600 * np.abs(np.sin(2 * np.pi * 3 * tt))
    n = rng.normal(size=len(tt))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + lowpass(n, f) * 0.8
    return norm(x * env(len(tt), 0.005, 1, 2), 0.7)


def glitch():
    d = 0.4
    out = np.zeros(int(SR * d))
    pos = 0
    while pos < len(out):
        seg = int(SR * rng.uniform(0.015, 0.05))
        kind = rng.integers(3)
        s = np.arange(seg) / SR
        if kind == 0:
            y = np.sign(np.sin(2 * np.pi * rng.uniform(200, 2000) * s))
        elif kind == 1:
            y = rng.normal(size=len(s))
        else:
            y = np.zeros(len(s))
        out[pos: pos + seg] = y[: len(out) - pos] * 0.6
        pos += seg
    return norm(out, 0.5)


def tambor():  # rufar de tambor
    d = 1.6
    out = np.zeros(int(SR * (d + 0.4)))
    k = 0
    while k / 22 < d:
        hit = rng.normal(size=int(0.06 * SR)) * env(int(0.06 * SR), 0.001, 1, 18)
        p = int(k / 22 * SR)
        out[p: p + len(hit)] += lowpass(hit, 3500) * (0.35 + 0.65 * k / (22 * d))
        k += 1
    crash = rng.normal(size=int(0.4 * SR)) * env(int(0.4 * SR), 0.001, 1, 6)
    p = int(d * SR)
    out[p: p + len(crash)] += crash
    return norm(out, 0.7)


def airhorn():
    d = 1.1
    x = sum(tone(f, d, "saw") for f in (440, 554, 659))
    tt = t(d)
    e = np.minimum(1, tt / 0.02) * np.where(tt < 0.25, 1, np.where(tt < 0.35, 0.2, 1))
    e *= np.minimum(1, (d - tt) / 0.1)
    return norm(np.tanh(1.5 * lowpass(x, 2800)) * e, 0.6)


def tada():
    out = np.zeros(int(SR * 1.6))
    for i, f in enumerate([523, 659, 784, 1047]):
        d = 1.6 - i * 0.08
        x = sum(tone(f * k, d) / k for k in (1, 2, 3)) * env(len(t(d)), 0.005, 1, 3)
        p = int(i * 0.08 * SR)
        out[p: p + len(x)] += x
    return norm(out, 0.7)


def suspense():  # nota grave tensa
    d = 2.0
    x = tone(55, d, "saw") + tone(58.3, d, "saw")
    e = np.minimum(1, t(d) / 0.3) * np.minimum(1, (d - t(d)) / 0.4)
    return norm(lowpass(x, 500) * e, 0.7)


def risada():  # "ha ha ha" sintético estilo cartoon
    out = []
    for i in range(5):
        d = 0.13
        tt = t(d)
        f = 260 - i * 12 + 40 * np.sin(np.pi * tt / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = sum(np.sin(k * ph) * (1 / k) for k in range(1, 12))
        x += 0.3 * rng.normal(size=len(tt))
        x = lowpass(x, 2500) * np.sin(np.pi * tt / d) ** 0.7
        out += [x, np.zeros(int(0.06 * SR))]
    return norm(np.concatenate(out), 0.6)


def bonk():
    d = 0.35
    x = tone(480, d) + 0.6 * tone(1270, d) + 0.4 * rng.normal(size=len(t(d))) * env(len(t(d)), 0.001, 1, 40)
    return norm(x * env(len(t(d)), 0.001, 1, 14), 0.8)


def ploc():  # estalo da boca do popper: "bloop" grave + espirro
    d = 0.45
    tt = t(d)
    corpo = sweep(420, 140, d) * env(len(tt), 0.001, 1, 14)
    agua = lowpass(rng.normal(size=len(tt)), np.geomspace(5000, 700, len(tt))) * env(len(tt), 0.002, 1, 9)
    return norm(0.9 * corpo + 0.6 * agua, 0.8)


def splash():  # explosão na água (ataque)
    d = 1.2
    tt = t(d)
    n = rng.normal(size=len(tt))
    corpo = lowpass(n, np.geomspace(7000, 500, len(tt))) * env(len(tt), 0.003, 1, 4)
    baque = sweep(160, 50, d) * env(len(tt), 0.002, 1, 10)
    gotas = np.zeros(len(tt))
    for _ in range(25):
        p0 = int(rng.uniform(0.15, 1.0) * len(tt)) - 2000
        g = sweep(rng.uniform(900, 2200), 400, 0.05) * env(int(0.05 * SR), 0.001, 1, 20)
        gotas[max(0, p0): max(0, p0) + len(g)] += g[: len(gotas) - max(0, p0)] * rng.uniform(0.1, 0.3)
    return norm(corpo + 0.8 * baque + gotas, 0.85)


def agua():  # ambiente de água calma (loop)
    d = 6.0
    n = rng.normal(size=len(t(d)))
    base = lowpass(n, 600) * 0.5
    mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t(d))
    return norm(base * mod, 0.4)


def transicao_suave():  # "swoosh" suave para documentário
    d = 0.9
    n = rng.normal(size=len(t(d)))
    cut = np.geomspace(300, 2500, len(n))
    e = np.sin(np.linspace(0, np.pi, len(n))) ** 3
    return norm(lowpass(n, cut) * e, 0.35)


SFX_LIST = {
    "boom": boom, "whoosh": whoosh, "pop": pop, "ding": ding, "caching": caching,
    "boing": boing, "erro": buzzer, "trombone_triste": sad_trombone, "scratch": scratch,
    "glitch": glitch, "tambor": tambor, "buzina": airhorn, "tada": tada,
    "suspense": suspense, "risada": risada, "bonk": bonk,
    "ploc": ploc, "splash": splash, "agua": agua, "transicao_suave": transicao_suave,
}


# ---------------- MÚSICAS ----------------
def kick():
    d = 0.3
    return sweep(150, 45, d) * env(len(t(d)), 0.001, 1, 8)


def hat():
    d = 0.05
    n = rng.normal(size=len(t(d)))
    return (n - lowpass(n, 6000)) * env(len(t(d)), 0.001, 1, 30) * 0.5


def snare():
    d = 0.18
    n = rng.normal(size=len(t(d)))
    return (lowpass(n, 5000) * 0.8 + tone(190, d) * 0.4) * env(len(t(d)), 0.001, 1, 14)


def pluck(f, d, bright=3000):
    x = sum(tone(f * k, d, "sin") / k ** 1.3 for k in range(1, 6))
    return lowpass(x, bright) * env(len(t(d)), 0.002, 1, 7)


def bassnote(f, d):
    return lowpass(tone(f, d, "saw"), 400) * env(len(t(d)), 0.005, 1, 2.5)


def place(buf, x, sec, gain=1.0):
    p = int(sec * SR)
    end = min(len(buf), p + len(x))
    buf[p:end] += x[: end - p] * gain


NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)


def music(bpm, chords, pattern, bars=8, style="divertida"):
    beat = 60 / bpm
    total = bars * 4 * beat
    buf = np.zeros(int(SR * total) + SR)
    for b in range(bars):
        root = chords[b % len(chords)]
        triad = [root, root + (3 if style == "drama" else 4), root + 7]
        for s in range(8):  # colcheias
            tsec = (b * 4 + s / 2) * beat
            if s in pattern["kick"]:
                place(buf, kick(), tsec, 0.9)
            if s in pattern["snare"]:
                place(buf, snare(), tsec, 0.5)
            if style != "drama":
                place(buf, hat(), tsec, 0.35 if s % 2 else 0.5)
            if s % 2 == 0:
                place(buf, bassnote(NOTE(root - 24), beat * 0.9), tsec, 0.5)
            if style == "divertida":
                n = triad[[0, 1, 2, 1, 0, 2, 1, 2][s]] + 12
                place(buf, pluck(NOTE(n), beat * 0.45), tsec, 0.28)
            elif style == "lofi" and s in (0, 3, 6):
                for n in triad:
                    place(buf, pluck(NOTE(n + 12), beat * 1.4, 1500), tsec, 0.13)
            elif style == "drama" and s == 0:
                for n in triad:
                    place(buf, lowpass(tone(NOTE(n), beat * 4, "saw"), 900) *
                          np.minimum(1, t(beat * 4) / 0.5), tsec, 0.1)
    buf = buf[: int(SR * total)]
    return norm(np.tanh(buf * 1.2), 0.8)


def ambiente():
    """Trilha calma estilo documentário: pad + notas de piano esparsas (60 bpm)."""
    beat = 1.0
    acordes = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 66]]
    total = 16 * 4 * beat / 2
    buf = np.zeros(int(SR * total) + SR)
    for b in range(8):
        ac = acordes[b % 4]
        tsec = b * 4 * beat
        d = 4 * beat + 1.5
        tt = t(d)
        pad = sum(lowpass(tone(NOTE(n), d, "saw"), 700) for n in ac) / len(ac)
        e = np.minimum(1, tt / 1.2) * np.minimum(1, np.maximum(0, (d - tt) / 1.5))
        place(buf, pad * e, tsec, 0.35)
        for k, s_ in enumerate((0, 1.5, 2.5)):
            n = ac[(b + k) % 4] + 12
            x = sum(tone(NOTE(n) * h, 2.5) / h ** 2 for h in (1, 2, 3)) * env(int(2.5 * SR), 0.003, 1, 3.5)
            place(buf, x, tsec + s_ * beat, 0.22)
    buf = buf[: int(SR * total)]
    return norm(buf, 0.75)


def main():
    SFX.mkdir(parents=True, exist_ok=True)
    MUS.mkdir(parents=True, exist_ok=True)
    for name, fn in SFX_LIST.items():
        save(SFX / f"{name}.wav", fn())
        print("sfx", name)
    save(MUS / "divertida.wav", music(118, [60, 65, 67, 60, 57, 65, 67, 67],
                                       {"kick": [0, 4], "snare": [2, 6]}, 8, "divertida"))
    save(MUS / "lofi.wav", music(82, [57, 53, 60, 55], {"kick": [0, 5], "snare": [4]}, 8, "lofi"))
    save(MUS / "drama.wav", music(70, [45, 41, 43, 40], {"kick": [0], "snare": []}, 4, "drama"))
    save(MUS / "ambiente.wav", ambiente())
    print("musicas ok")


if __name__ == "__main__":
    main()
