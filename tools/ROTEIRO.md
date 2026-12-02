# Formato do roteiro (`roteiros/<slug>.json`)

```jsonc
{
  "titulo": "Gastou o salário todo em compras",
  "slug": "salario-em-compras",        // nome dos arquivos gerados (opcional)
  "ideia": "texto original do pedido",  // só para registro
  "voz": {"velocidade": 1.1, "nome": "pt-br-edresson-low"},  // nome opcional: arquivo em assets/voices sem .onnx
  "musica": "divertida",               // divertida | lofi | drama | nenhuma
  "volume_musica": 0.2,                // 0.1–0.3 (a música abaixa sozinha quando há fala)
  "estilo_legenda": "amarelo",         // amarelo | branco | verde (cor da palavra ativa)
  "cenas": [ /* ver abaixo */ ]
}
```

## Cena

| campo | valores | observação |
|---|---|---|
| `fala` | texto | narração. Envolva **uma** palavra com `*asteriscos*` para ênfase (fica vermelha na legenda + zoom de impacto). Escreva números por extenso ("dois reais"). Pode ser vazia. |
| `descricao` | texto | descrição visual da cena (vai para o roteiro .md) |
| `estilo` | `normal` `noticia` `pov` `choque` `chat` `texto` | layout da cena |
| `fundo` | `quarto` `cidade` `shopping` `escritorio` `cozinha` `rua` `noite` `banco` `praia` `fazenda` `churrasco` `estudio` `vermelho` `azul` `amarelo` `roxo` `verde` `preto` `branco` ou qualquer cor/gradiente CSS | |
| `imagem` | caminho, ex. `imagens/foto.png` | imagem de fundo (com zoom lento) |
| `personagens` | lista (ver abaixo) | emojis grandes animados |
| `texto_tela` | texto | texto grande no centro-alto (ex. "5 MINUTOS DEPOIS…", "R$ 2,30") |
| `topo` | texto | texto no topo; no estilo `pov` vira "POV: …" |
| `manchete` | texto | faixa vermelha do estilo `noticia` |
| `particulas` | emojis, ex. `"💸💵"` | chuva de emojis |
| `mensagens` | `[{"de":"eu"|"outro","texto":"…","nome":"Mãe"}]` | conversa estilo WhatsApp (estilo `chat`) |
| `camera` | `nenhuma` `zoom_in` `zoom_out` `punch` `tremer` `pan_esquerda` `pan_direita` `girar` | movimento de câmera |
| `transicao` | `corte` `flash` `whip` `glitch` `zoom` | entrada da cena (whip/zoom já tocam whoosh) |
| `sfx` | `[{"som":"boom","quando":"inicio"|"fim"|"enfase"|segundos,"volume":0.8}]` | efeitos sonoros |
| `pausa` | segundos (padrão 0.25) | respiro depois da fala |
| `dur_min` / `dur` | segundos | duração mínima / forçada |
| `velocidade` | número | velocidade da fala só nesta cena |

### Personagem
```json
{"emoji": "🤪", "pos": "centro", "tamanho": 380, "anim": "tremer", "atraso": 0.5, "balao": "SOCORRO!", "espelhar": false}
```
- `pos`: `esquerda` `centro` `direita` `topo` `baixo` ou `[x%, y%]`
- `anim`: `pular` `tremer` `girar` `pulsar` `flutuar` `entrar_esquerda` `entrar_direita` `cair` `crescer` `balancar` `nenhuma`

### Efeitos sonoros disponíveis (`assets/sfx`)
`boom` (impacto grave) · `whoosh` · `pop` · `ding` · `caching` (caixa registradora) · `boing` · `erro` (buzzer) ·
`trombone_triste` · `scratch` (disco arranhado) · `glitch` · `tambor` (rufar + prato) · `buzina` (airhorn) ·
`tada` · `suspense` · `risada` · `bonk`

Para adicionar seus próprios sons: coloque um `.wav` em `assets/sfx/` e use o nome do arquivo.
Para músicas: `.wav` em `assets/music/` e use o nome em `"musica"`.
