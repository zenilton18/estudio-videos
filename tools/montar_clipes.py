#!/usr/bin/env python3
"""Monta um vídeo vertical a partir de clipes de vídeo (ex.: gerados no Kaggle com Wan 2.1).

Uso: python3 tools/montar_clipes.py roteiros/<slug>.json
Formato: veja tools/CLIPES.md. Só FFmpeg + numpy, tudo local.
"""
import json, os, subprocess, sys, tempfile
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "remotion/public/fonts/Anton.woff2")
W, H, FPS = 1080, 1920, 30

FILTROS = {
    "nenhum": "",
    # TV/reportagem anos 90: cor lavada, granulado, borda de cor, leve desfoque, vinheta
    "vhs": ",eq=saturation=0.72:contrast=1.06:brightness=0.01,gblur=sigma=0.7,"
           "rgbashift=rh=4:bh=-4,noise=alls=16:allf=t,vignette=PI/5",
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"erro ffmpeg:\n{' '.join(cmd)}\n{r.stderr[-2000:]}")
    return r.stdout


def duracao(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def caminho(p, base=""):
    for c in (p, os.path.join(base, p), os.path.join(RAIZ, p), os.path.join(RAIZ, base, p)):
        if c and os.path.exists(c):
            return c
    sys.exit(f"arquivo não encontrado: {p}")


def achar_clipe(arq, base):
    """Usa o vídeo; se faltar, a imagem de mesmo nome (.png/.jpg) com zoom lento."""
    raiz = os.path.splitext(arq)[0]
    for cand in (arq, raiz + ".png", raiz + ".jpg", raiz + ".jpeg", raiz + ".webp"):
        for c in (os.path.join(base, cand), os.path.join(RAIZ, base, cand), cand):
            if os.path.exists(c):
                if cand != arq:
                    print(f"  {arq} não encontrado, usando imagem {cand}")
                return c
    sys.exit(f"arquivo não encontrado: {arq} (nem imagem de mesmo nome)")


def batidas(musica):
    """Retorna (primeira_batida, periodo) estimados por autocorrelação do fluxo de energia."""
    sr, hop = 22050, 512
    pcm = run_bytes(["ffmpeg", "-v", "error", "-i", musica, "-t", "60", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"])
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    n = len(x) // hop
    e = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
    flux = np.maximum(0, np.diff(e, prepend=e[0]))
    flux -= flux.mean()
    ac = np.correlate(flux, flux, "full")[n - 1:]
    fr = sr / hop
    lo, hi = int(fr * 60 / 180), int(fr * 60 / 70)  # 70–180 BPM
    lag = lo + int(np.argmax(ac[lo:hi]))
    periodo = lag / fr
    fase = int(np.argmax([flux[k::lag].sum() for k in range(lag)]))
    return fase / fr, periodo


def run_bytes(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        sys.exit(r.stderr.decode()[-2000:])
    return r.stdout


def texto_filtro(tmp, nome, texto, pos, tamanho=120):
    arq = os.path.join(tmp, nome + ".txt")
    with open(arq, "w") as f:
        f.write(texto)
    y = {"topo": "h*0.10", "meio": "(h-text_h)/2", "baixo": "h*0.72"}.get(pos, "h*0.72")
    return (f",drawtext=fontfile={FONTE}:textfile={arq}:fontsize={tamanho}:fontcolor=white:"
            f"borderw=7:bordercolor=black:line_spacing=12:text_align=C:x=(w-text_w)/2:y={y}")


def main():
    rot_path = sys.argv[1]
    r = json.load(open(rot_path))
    slug = r["slug"]
    base = r.get("pasta_clipes", "")
    filtro = FILTROS[r.get("filtro", "vhs")]
    clipes = r["clipes"]

    musica = r.get("musica")
    if musica and not os.path.exists(musica) and not musica.endswith((".wav", ".mp3", ".m4a")):
        musica = f"assets/music/{musica}.wav"
    musica = caminho(musica) if musica else None

    durs = [float(c.get("dur", 2.5)) for c in clipes]
    if r.get("ritmo") and musica:
        b0, p = batidas(musica)
        if r.get("bpm"):  # BPM conhecido (ex.: música gerada por nós) — mais confiável que a detecção
            p = 60 / float(r["bpm"]); b0 = b0 % p
        print(f"ritmo: {60 / p:.0f} BPM, 1ª batida {b0:.2f}s")
        # cada corte vai para a batida mais próxima do tempo pedido (mínimo 1 batida por clipe)
        cortes, alvo, ant = [], 0.0, 0.0
        for d in durs:
            alvo += d
            k = max(round((alvo - b0) / p), round((ant - b0) / p) + 1, 0 if ant == 0 else 1)
            t = b0 + k * p
            if t < 0.5:
                t += p
            cortes.append(t)
            ant = t
        durs = [cortes[0]] + [b - a for a, b in zip(cortes, cortes[1:])]

    os.makedirs(os.path.join(RAIZ, "renders"), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        segs = []
        for i, (c, d) in enumerate(zip(clipes, durs)):
            src = achar_clipe(c["arquivo"], base)
            imagem = src.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
            vel = float(c.get("velocidade", 1.0))
            ini = float(c.get("inicio", 0))
            vf = (f"setpts=PTS/{vel},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"fps={FPS},tpad=stop_mode=clone:stop_duration={d + 1}")
            if c.get("zoom", True):  # leve aproximação, dá vida a clipes curtos
                vf += f",scale=iw*(1+0.04*t/{d}):-2:eval=frame,crop={W}:{H}"
            if c.get("texto"):
                vf += texto_filtro(tmp, f"t{i}", c["texto"], c.get("texto_pos", "baixo"), c.get("tamanho", 120))
            seg = os.path.join(tmp, f"s{i:03d}.mp4")
            entrada = ["-loop", "1", "-framerate", str(FPS), "-i", src] if imagem else ["-ss", str(ini), "-i", src]
            run(["ffmpeg", "-v", "error", "-y", *entrada, "-t", f"{d:.3f}", "-vf", vf,
                 "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", seg])
            segs.append(seg)
            print(f"clipe {i + 1}/{len(clipes)}  {d:.2f}s  {os.path.basename(src)}")

        fim = r.get("final")
        if fim:
            d = float(fim.get("dur", 2.0))
            seg = os.path.join(tmp, "final.mp4")
            vf = "format=yuv420p" + texto_filtro(tmp, "fim", fim["texto"], "meio", fim.get("tamanho", 84)) + ",fade=in:d=0.3"
            run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}:d={d}",
                 "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", seg])
            segs.append(seg)

        lista = os.path.join(tmp, "lista.txt")
        with open(lista, "w") as f:
            f.writelines(f"file '{s}'\n" for s in segs)
        total = sum(duracao(s) for s in segs)
        saida = os.path.join(RAIZ, "renders", f"{slug}.mp4")
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista]
        if musica:
            vol = r.get("volume_musica", 1.0)
            cmd += ["-stream_loop", "-1", "-ss", str(r.get("musica_inicio", 0)), "-i", musica,
                    "-filter_complex", f"[0:v]null{filtro}[v];[1:a]volume={vol},afade=out:st={max(0, total - 1.2):.2f}:d=1.2,"
                    f"loudnorm=I=-14:TP=-1.5:LRA=11[a]", "-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
        else:
            cmd += ["-vf", f"null{filtro}", "-an"]
        cmd += ["-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", saida]
        run(cmd)
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(min(1.0, total / 2)), "-i", saida, "-frames:v", "1",
             saida[:-4] + ".jpg"])
    print(f"ok {saida} ({total:.1f}s)")


if __name__ == "__main__":
    main()
