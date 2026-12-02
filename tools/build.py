#!/usr/bin/env python3
"""Meme Studio: transforma um roteiro JSON em vídeo vertical 1080x1920 pronto para publicar.

Uso:
    python3 tools/build.py roteiros/<nome>.json [--sem-render]

Etapas: narração (Piper, local) -> tempos das palavras -> legendas (SRT + animadas)
-> mixagem (voz + efeitos + música com ducking, FFmpeg) -> vídeo (Remotion) -> MP4 final.
Formato do roteiro: veja tools/ROTEIRO.md.
"""
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIPER = ROOT / "tools" / "piper" / "piper"          # Piper 1.2 (reserva, só vozes antigas)
PIPER_NOVO = ROOT / "tools" / "venv" / "bin" / "piper"  # Piper 1.8 (pip piper-tts)
VOZ_PADRAO = (ROOT / "assets" / "voices" / "PADRAO").read_text().strip() if (ROOT / "assets" / "voices" / "PADRAO").exists() else "pt_BR-cadu-medium"
VOZES = ROOT / "assets" / "voices"
SFX = ROOT / "assets" / "sfx"
MUS = ROOT / "assets" / "music"
REMOTION = ROOT / "remotion"
SR = 44100

ESTILOS = {"normal", "noticia", "pov", "choque", "chat", "texto"}
CAMERAS = {"nenhuma", "zoom_in", "zoom_out", "punch", "tremer", "pan_esquerda", "pan_direita", "girar"}
TRANSICOES = {"corte", "flash", "whip", "glitch", "zoom"}


def log(*a):
    print("[meme]", *a, flush=True)


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stdout[-3000:] + "\n" + r.stderr[-3000:])
        raise SystemExit(f"falhou: {' '.join(map(str, cmd[:3]))} ...")
    return r


def duracao(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip())


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50] or "meme"


def escolher_voz(nome):
    if nome:
        p = VOZES / f"{nome}.onnx"
        if p.exists():
            return p
        log(f"aviso: voz '{nome}' não encontrada, usando a padrão")
    if (VOZES / f"{VOZ_PADRAO}.onnx").exists():
        return VOZES / f"{VOZ_PADRAO}.onnx"
    vozes = sorted(VOZES.glob("*.onnx"))
    if not vozes:
        raise SystemExit("nenhuma voz em assets/voices")
    # prefere vozes de qualidade maior se existirem
    for q in ("high", "medium", "low"):
        for v in vozes:
            if q in v.name and "pt" in v.name.lower():
                return v
    return vozes[0]


def tts(texto, voz, velocidade, saida):
    bruto = saida.with_suffix(".raw.wav")
    limpo = re.sub(r"\*", "", texto)
    ls = f"{1.0 / max(0.5, velocidade):.3f}"
    if PIPER_NOVO.exists():
        run([str(PIPER_NOVO), "-m", str(voz), "-f", str(bruto), "--length-scale", ls, "--sentence-silence", "0.12"], input=limpo)
    else:
        run([str(PIPER), "--model", str(voz), "--output_file", str(bruto),
             "--length_scale", ls, "--sentence_silence", "0.12"], input=limpo)
    # remove silêncio nas pontas, sobe para 44.1k estéreo, leve compressão e brilho
    run(["ffmpeg", "-y", "-v", "error", "-i", str(bruto), "-af",
         "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
         "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
         "highpass=f=80,equalizer=f=3500:t=q:w=1:g=3,acompressor=threshold=-18dB:ratio=3,"
         f"aresample={SR}", "-ac", "2", str(saida)])
    bruto.unlink(missing_ok=True)
    return duracao(saida)


def tempos_palavras(fala, inicio, dur):
    """Distribui o tempo da fala entre as palavras (peso = letras + pausa da pontuação)."""
    tokens = fala.split()
    pesos, itens = [], []
    dentro = False  # suporta ênfase em várias palavras: *salva esse vídeo*
    for tk in tokens:
        abre, fecha = tk.startswith("*"), tk.rstrip(".,;:!?…").endswith("*")
        enf = dentro or abre or fecha or "*" in tk
        if abre and not fecha:
            dentro = True
        elif fecha:
            dentro = False
        txt = tk.replace("*", "")
        letras = len(re.sub(r"\W", "", txt)) or 1
        pausa = 3 if re.search(r"[.!?…]$", txt) else (1.5 if re.search(r"[,;:]$", txt) else 0)
        pesos.append(letras + 1.5 + pausa)
        itens.append((txt, enf, pausa))
    total = sum(pesos) or 1
    t = inicio
    out = []
    for (txt, enf, pausa), w in zip(itens, pesos):
        d = dur * w / total
        fala_d = d * (w - pausa) / w
        out.append({"texto": txt, "inicio": round(t, 3), "fim": round(t + fala_d, 3), "enfase": enf, "quebra": pausa > 0})
        t += d
    return out


def agrupar_legendas(palavras, max_palavras=3, max_chars=18):
    grupos, atual = [], []
    for p in palavras:
        atual.append(p)
        chars = sum(len(x["texto"]) for x in atual)
        if p["quebra"] or len(atual) >= max_palavras or chars >= max_chars:
            grupos.append(atual)
            atual = []
    if atual:
        grupos.append(atual)
    leg = []
    for i, g in enumerate(grupos):
        fim = g[-1]["fim"] + 0.15
        if i + 1 < len(grupos):
            fim = min(fim, grupos[i + 1][0]["inicio"])
        leg.append({"inicio": g[0]["inicio"], "fim": round(fim, 3),
                    "palavras": [{k: x[k] for k in ("texto", "inicio", "fim", "enfase")} for x in g]})
    return leg


def srt_time(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def mixar(falas, efeitos, musica, vol_musica, total, saida):
    """falas: [(wav, inicio)], efeitos: [(wav, inicio, volume)]"""
    entradas, filtros, voz_lbl, fx_lbl = [], [], [], []
    idx = 0
    for wav, ini in falas:
        entradas += ["-i", str(wav)]
        d = int(ini * 1000)
        filtros.append(f"[{idx}:a]adelay={d}|{d},apad[v{idx}]")
        voz_lbl.append(f"[v{idx}]")
        idx += 1
    for wav, ini, vol in efeitos:
        entradas += ["-i", str(wav)]
        d = int(max(0, ini) * 1000)
        filtros.append(f"[{idx}:a]volume={vol},adelay={d}|{d},apad[f{idx}]")
        fx_lbl.append(f"[f{idx}]")
        idx += 1
    if not voz_lbl:
        entradas += ["-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo"]
        voz_lbl.append(f"[{idx}:a]")
        idx += 1
    filtros.append(f"{''.join(voz_lbl)}amix=inputs={len(voz_lbl)}:normalize=0,atrim=0:{total}[voz]")
    filtros.append("[voz]asplit=2[voz1][vozsc]")
    bus = ["[voz1]"]
    if musica:
        entradas += ["-stream_loop", "-1", "-i", str(musica)]
        filtros.append(f"[{idx}:a]atrim=0:{total},volume={vol_musica},afade=t=out:st={max(0, total - 0.8)}:d=0.8[mus]")
        filtros.append("[mus][vozsc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[musd]")
        bus.append("[musd]")
        idx += 1
    else:
        filtros.append("[vozsc]anullsink")
    bus += fx_lbl
    filtros.append(f"{''.join(bus)}amix=inputs={len(bus)}:normalize=0,atrim=0:{total},"
                   f"alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,aresample={SR}[out]")
    run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros),
         "-map", "[out]", "-ac", "2", "-ar", str(SR), str(saida)])


CAMPOS_DOC = ("agua", "kicker", "titulo", "sprites", "lupa", "ondas", "linha", "sequencia", "respingo", "bolhas", "raios", "escurecer")


def publicar_imagens(valor, pub_job, slug):
    """Copia para remotion/public/jobs/<slug> toda imagem citada ("imagens/...") e reescreve o caminho."""
    if isinstance(valor, dict):
        out = {k: publicar_imagens(v, pub_job, slug) for k, v in valor.items()}
        if "imagem" in out and isinstance(valor.get("imagem"), str) and ("foco" in valor or "largura" in valor) and "aspecto" not in valor:
            try:
                from PIL import Image
                with Image.open(ROOT / valor["imagem"]) as im:
                    out["aspecto"] = round(im.height / im.width, 4)
            except Exception:
                pass
        return out
    if isinstance(valor, list):
        return [publicar_imagens(v, pub_job, slug) for v in valor]
    if isinstance(valor, str) and valor.startswith("imagens/"):
        src = ROOT / valor
        if not src.exists():
            log(f"aviso: imagem {src} não encontrada")
            return valor
        destino = pub_job / valor.replace("/", "__")
        shutil.copy(src, destino)
        return f"jobs/{slug}/{destino.name}"
    return valor


def roteiro_md(r, cenas_out, path):
    linhas = [f"# {r.get('titulo', '')}", "", f"Ideia: {r.get('ideia', '')}", "",
              f"Música: {r.get('musica', 'nenhuma')} · Duração: {cenas_out[-1]['inicio'] + cenas_out[-1]['dur']:.1f}s", ""]
    for i, (c, co) in enumerate(zip(r["cenas"], cenas_out), 1):
        linhas += [f"## Cena {i} ({co['inicio']:.1f}s – {co['inicio'] + co['dur']:.1f}s)",
                   f"- **Narração:** {c.get('fala', '') or '(sem fala)'}",
                   f"- **Visual:** {c.get('descricao', '')}",
                   f"- **Estilo/fundo:** {co.get('estilo', r.get('tema', 'meme'))} / {co.get('fundo') or co.get('imagem') or '—'} · **Câmera:** {co.get('camera', '—')} · **Transição:** {co.get('transicao', 'fusao')}",
                   f"- **Efeitos:** {', '.join(s.get('som', '') for s in c.get('sfx', [])) or '—'}", ""]
    path.write_text("\n".join(linhas), encoding="utf-8")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(1)
    rpath = Path(args[0]).resolve()
    r = json.loads(rpath.read_text(encoding="utf-8"))
    slug = r.get("slug") or slugify(r.get("titulo", rpath.stem))
    tema = r.get("tema", "meme")
    log("projeto:", slug)

    aud_dir = ROOT / "audios" / slug
    aud_dir.mkdir(parents=True, exist_ok=True)
    pub_job = REMOTION / "public" / "jobs" / slug
    pub_job.mkdir(parents=True, exist_ok=True)

    voz = escolher_voz(r.get("voz", {}).get("nome"))
    vel = float(r.get("voz", {}).get("velocidade", 1.05))
    log("voz:", voz.name)

    t = 0.0
    cenas_out, falas, efeitos, palavras = [], [], [], []
    for i, c in enumerate(r["cenas"]):
        fala = (c.get("fala") or "").strip()
        estilo = c.get("estilo", "normal")
        if estilo not in ESTILOS:
            log(f"aviso: estilo '{estilo}' inválido na cena {i + 1}, usando normal")
            estilo = "normal"
        camera = c.get("camera", "zoom_in") if c.get("camera", "zoom_in") in CAMERAS else "zoom_in"
        trans = c.get("transicao", "corte") if c.get("transicao", "corte") in TRANSICOES else "corte"
        atraso_fala = 0.08
        dfala = 0.0
        pw = []
        if fala:
            wav = aud_dir / f"cena{i + 1:02d}.wav"
            dfala = tts(fala, voz, float(c.get("velocidade", vel)), wav)
            falas.append((wav, t + atraso_fala))
            pw = tempos_palavras(fala, t + atraso_fala, dfala)
            palavras += pw
        dur = max(float(c.get("dur_min", 1.6)), atraso_fala + dfala + float(c.get("pausa", 0.25)))
        if c.get("dur"):
            dur = max(dur, float(c["dur"]))
        # efeitos sonoros
        for s in c.get("sfx", []):
            nome = s.get("som")
            arq = SFX / f"{nome}.wav"
            if not arq.exists():
                log(f"aviso: efeito '{nome}' não existe (cena {i + 1}); disponíveis: {', '.join(p.stem for p in SFX.glob('*.wav'))}")
                continue
            q = s.get("quando", "inicio")
            if q == "inicio":
                ini = t
            elif q == "fim":
                ini = t + dur - 0.3
            elif q == "enfase":
                enf = [p for p in pw if p["enfase"]]
                ini = enf[0]["inicio"] if enf else t
            else:
                ini = t + float(q)
            efeitos.append((arq, ini, float(s.get("volume", 0.8))))
        if trans in ("whip", "zoom") and i > 0 and not any(s.get("som") == "whoosh" for s in c.get("sfx", [])):
            efeitos.append((SFX / "whoosh.wav", max(0, t - 0.15), 0.5))
        imagem = None
        if c.get("imagem"):
            src = (ROOT / c["imagem"]) if not Path(c["imagem"]).is_absolute() else Path(c["imagem"])
            if src.exists():
                shutil.copy(src, pub_job / src.name)
                imagem = f"jobs/{slug}/{src.name}"
            else:
                log(f"aviso: imagem {src} não encontrada")
        if tema == "documentario":
            co = {"inicio": round(t, 3), "dur": round(dur, 3), "imagem": imagem, "fundo": c.get("fundo"),
                  "camera": c.get("camera", "zoom_in")}
            for k in CAMPOS_DOC:
                if k in c:
                    co[k] = publicar_imagens(c[k], pub_job, slug)
            cenas_out.append(co)
            t += dur
            continue
        cenas_out.append({
            "inicio": round(t, 3), "dur": round(dur, 3), "estilo": estilo,
            "fundo": c.get("fundo", "amarelo"), "imagem": imagem,
            "personagens": c.get("personagens", []), "texto_tela": c.get("texto_tela"),
            "topo": c.get("topo"), "manchete": c.get("manchete"), "particulas": c.get("particulas"),
            "mensagens": c.get("mensagens"), "camera": camera, "transicao": trans,
        })
        t += dur
    total = round(t, 3)
    log(f"duração total: {total:.1f}s ({len(cenas_out)} cenas)")
    if total > 60:
        log("aviso: passou de 60s — encurte falas para Shorts/Reels")

    legendas = agrupar_legendas(palavras, 4, 26) if tema == "documentario" else agrupar_legendas(palavras)
    enfases = [p["inicio"] for p in palavras if p["enfase"]]

    # legendas SRT + JSON
    (ROOT / "legendas").mkdir(exist_ok=True)
    with open(ROOT / "legendas" / f"{slug}.srt", "w", encoding="utf-8") as f:
        for n, l in enumerate(legendas, 1):
            f.write(f"{n}\n{srt_time(l['inicio'])} --> {srt_time(l['fim'])}\n{' '.join(p['texto'] for p in l['palavras'])}\n\n")
    (ROOT / "legendas" / f"{slug}.palavras.json").write_text(json.dumps(palavras, ensure_ascii=False, indent=1), encoding="utf-8")

    # áudio
    musica = None
    if r.get("musica", "divertida") not in (None, "", "nenhuma"):
        m = MUS / f"{r.get('musica', 'divertida')}.wav"
        musica = m if m.exists() else None
    mix = aud_dir / "mix.wav"
    mixar(falas, efeitos, musica, float(r.get("volume_musica", 0.18)), total, mix)
    shutil.copy(mix, pub_job / "mix.wav")
    log("áudio mixado:", mix.relative_to(ROOT))

    props = {"tema": tema, "durSeg": total, "audio": f"jobs/{slug}/mix.wav", "cenas": cenas_out,
             "legendas": legendas, "enfases": enfases, "estiloLegenda": r.get("estilo_legenda", "amarelo")}
    props_path = pub_job / "props.json"
    props_path.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    roteiro_md(r, cenas_out, ROOT / "roteiros" / f"{slug}.md")

    if "--sem-render" in sys.argv:
        log("props em", props_path)
        return
    (ROOT / "renders").mkdir(exist_ok=True)
    mudo = ROOT / "videos-originais" / f"{slug}.mudo.mp4"
    mudo.parent.mkdir(exist_ok=True)
    log("renderizando vídeo (Remotion)…")
    p = subprocess.run(["node", "render.mjs", str(props_path), str(mudo)], cwd=REMOTION)
    if p.returncode != 0:
        raise SystemExit("render falhou")
    final = ROOT / "renders" / f"{slug}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mudo), "-i", str(mix), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final)])
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(min(1.0, total / 3)), "-i", str(final), "-frames:v", "1",
         "-q:v", "3", str(ROOT / "renders" / f"{slug}.jpg")])
    log("PRONTO:", final.relative_to(ROOT), f"({final.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
