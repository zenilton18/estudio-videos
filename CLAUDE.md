# Meme Studio

Projeto de produção automatizada de memes em vídeo vertical. Leia `README.md` para a visão geral.

- Vídeo educativo/documentário/ciência/produto → skill `video-documentario` (pesquisa com o agente `pesquisador` antes do roteiro; mostrar roteiro para aprovação).
- Pedidos de meme/vídeo viral → use a skill `meme-video` (`.claude/skills/meme-video/SKILL.md`) e entregue o MP4 final, não só o roteiro.
- Numa sessão/máquina nova, rode `bash tools/verificar.sh`; se algo faltar, `bash tools/instalar.sh`.
- Formato do roteiro: `tools/ROTEIRO.md`. Pipeline: `python3 tools/build.py roteiros/<slug>.json`.
- Mudanças visuais: `remotion/src/Meme.tsx` (+ `tipos.ts`). Valide com `npx --prefix remotion tsc -p remotion` e re-renderize um roteiro para conferir frames.
- Regras do usuário: só ferramentas gratuitas/open source e processamento local; nada de serviço pago ou API com créditos sem autorização; não substituir ferramentas existentes sem perguntar; nunca dizer que algo foi instalado sem testar.
- Não usar rosto/voz de pessoas reais (deepfake); sátira com personagens inventados.
- **Marca** (`marca/marca.json`): o mesmo vídeo vai para TikTok, Shopee e Mercado Livre → **nunca** citar plataforma, loja, link ou "link na bio"; sem logo; chamada final neutra (seguir/salvar/compartilhar).
