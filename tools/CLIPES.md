# Montagem a partir de clipes de vídeo

`python3 tools/montar_clipes.py roteiros/<slug>.json` → `renders/<slug>.mp4` (+ .jpg). Só FFmpeg + numpy.
Clipes vêm do Kaggle (`kaggle/`): descompacte em `videos-originais/<slug>/`.

```json
{
  "slug": "pescador-mentiroso",
  "pasta_clipes": "videos-originais/pescador-mentiroso",
  "musica": "divertida",            // nome em assets/music ou caminho de arquivo
  "volume_musica": 1.0,
  "musica_inicio": 0,               // pular o começo da música (s)
  "ritmo": true,                    // cortes caem na batida da música
  "filtro": "vhs",                  // "vhs" (TV anos 90) ou "nenhum"
  "clipes": [
    {"arquivo": "01.mp4", "dur": 2.5, "inicio": 0, "texto": "AGORA VAI\n2027", "texto_pos": "topo|meio|baixo",
     "tamanho": 120, "velocidade": 1.0, "zoom": true}
  ],
  "final": {"texto": "Segue pra mais\ndicas de pesca.", "dur": 2.0}
}
```
- Clipe mais curto que `dur` congela o último quadro; prefira `dur` ≤ duração do clipe (Wan: ~3 s).
- Texto com `\n` quebra linha. Sem plataformas/links (regra de marca).
- Estilo da referência (sátira com clipes): sem narração, uma piada visual por clipe, cortes de 1,5–3 s na batida.
