# Clipes de vídeo com IA no Kaggle (grátis)

Modelo: **Wan 2.1 T2V 1.3B** (Apache 2.0, uso comercial liberado). Roda na GPU grátis do Kaggle (~30 h/semana).
**Custo: zero.** Não cadastre cartão nem ligue conta do Google Cloud; quando a cota acaba, a GPU só para.

## Primeira vez
1. Crie conta em kaggle.com → *Settings* → **Phone verification** (libera GPU e internet).
2. *Create → New Notebook* → *File → Import Notebook* → envie `gerar_clipes.ipynb`.
3. Painel da direita: **Accelerator = GPU T4 x2**, **Internet = On**.

## Cada vídeo
1. Claude escreve as cenas (inglês) → cole na célula `CENAS`.
2. *Run → Run all*. Primeira execução baixa o modelo (alguns minutos).
3. Baixe `clipes.zip` em *Output* e envie para o Claude montar (cortes, música, filtro, textos).
4. **Stop session** ao terminar.

## Dicas de cena
- Uma ação simples por clipe (3 s). Descreva aparência, ação e câmera.
- Personagens inventados (máscara de bicho, figurino); nunca rosto de pessoa real.
- Se sair ruim, mude `SEMENTE` e rode de novo (clipes prontos são pulados; apague o que quer refazer).
