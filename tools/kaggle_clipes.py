#!/usr/bin/env python3
"""Gera os clipes de um roteiro no Kaggle (GPU grátis) e baixa o resultado.

  tools/venv/bin/python tools/kaggle_clipes.py enviar roteiros/<slug>.json   # sobe e começa a rodar
  tools/venv/bin/python tools/kaggle_clipes.py status
  tools/venv/bin/python tools/kaggle_clipes.py baixar roteiros/<slug>.json   # baixa p/ pasta_clipes

Precisa do token em ~/.kaggle/access_token (ou KAGGLE_API_TOKEN) e da CLI `kaggle` no tools/venv.
"""
import json, os, shutil, subprocess, sys, tempfile, zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB = os.path.join(RAIZ, "kaggle/gerar_clipes.ipynb")
KAGGLE = os.path.join(RAIZ, "tools/venv/bin/kaggle")
NOME = "gerar-clipes"


def kaggle(*a):
    r = subprocess.run([KAGGLE, *a], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    return r.stdout


def usuario():
    for linha in kaggle("config", "view").splitlines():
        if "username" in linha:
            return linha.split(":", 1)[1].strip()
    sys.exit("usuário do Kaggle não encontrado (token configurado?)")


def enviar(rot):
    r = json.load(open(rot))
    estilo = r.get("estilo_ia", "")
    cenas = [c["prompt"] + estilo for c in r["clipes"] if c.get("prompt")]
    nb = json.load(open(NB))
    for c in nb["cells"]:
        if c["cell_type"] == "code" and "CENAS = '''" in c["source"]:
            ini, fim = c["source"].index("CENAS = '''"), c["source"].index("'''.strip()")
            c["source"] = (c["source"][:ini] + "CENAS = '''\n" + "\n".join(cenas) + "\n" + c["source"][fim:])
            c["source"] = c["source"].replace('ESTILO   = ", realistic, natural motion, film grain"', 'ESTILO   = ""')
    with tempfile.TemporaryDirectory() as d:
        json.dump(nb, open(os.path.join(d, "gerar_clipes.ipynb"), "w"), ensure_ascii=False)
        json.dump({"id": f"{usuario()}/{NOME}", "title": NOME, "code_file": "gerar_clipes.ipynb",
                   "language": "python", "kernel_type": "notebook", "is_private": True, "enable_gpu": True,
                   "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [],
                   "competition_sources": [], "kernel_sources": []}, open(os.path.join(d, "kernel-metadata.json"), "w"))
        print(kaggle("kernels", "push", "-p", d))
    print(f"{len(cenas)} cenas enviadas")


def baixar(rot):
    r = json.load(open(rot))
    destino = os.path.join(RAIZ, r.get("pasta_clipes", f"videos-originais/{r['slug']}"))
    os.makedirs(destino, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        kaggle("kernels", "output", f"{usuario()}/{NOME}", "-p", d, "--force")
        z = os.path.join(d, "clipes.zip")
        if os.path.exists(z):
            zipfile.ZipFile(z).extractall(destino)
        else:
            for raiz, _, arqs in os.walk(d):
                for a in arqs:
                    if a.endswith(".mp4"):
                        shutil.copy(os.path.join(raiz, a), destino)
    print("clipes em", destino, sorted(os.listdir(destino)))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "enviar":
        enviar(sys.argv[2])
    elif cmd == "baixar":
        baixar(sys.argv[2])
    elif cmd == "status":
        print(kaggle("kernels", "status", f"{usuario()}/{NOME}"))
    else:
        sys.exit(__doc__)
