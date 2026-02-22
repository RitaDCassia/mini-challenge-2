# Figura do MER para Slide — Dados e Metodologia

## Como gerar a imagem para o slide

1. **Abrir o HTML no navegador:**
   ```bash
   open figuras/modelagem_banco.html   # macOS
   # ou abrir manualmente no Chrome/Firefox
   ```

2. **Exportar para imagem:**
   - **Opção A:** Tirar um print/screenshot da área do diagrama
   - **Opção B:** Clicar com o botão direito no diagrama → "Salvar imagem como" (em alguns navegadores)
   - **Opção C:** Ctrl/Cmd + P → "Salvar como PDF" → usar a página como figura

## Descrição rápida para o slide

O banco `cootefoo_analysis.db` modela:

- **datasets** — metadados dos 3 knowledge graphs (TROUT, FILAH, JOURNALIST)
- **nos** — entidades (pessoas, tópicos, locais) com atributos como `tipo`, `zona`, `short_topic`
- **links** — participações/decisões entre nós, com `role`, `sentiment` (-1 a 1), `industry`
- **link_industries** — indústrias normalizadas por link (tourism, fishing, vessel)
- **membros_cootefoo** — visão agregada de membros por dataset (para análise de viés)
