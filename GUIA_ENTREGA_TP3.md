# 📋 Guia de Entrega - TP3 (VAST Challenge 2025 MC2)

**Trabalho Prático 3 - Mini Vast Challenge 2025**  
**Data limite:** 23/02/2026, 23:59  
**Entregas:** (1) Link do vídeo no YouTube (não público) | (2) Slides via SIGAA

---

## 📁 Estrutura da Entrega

### 1. Vídeo (15–30 minutos)
- Apresentação do desafio escolhido (MC2)
- Procedimentos e estratégias de análise
- Respostas às perguntas com cenários visuais e interatividades
- Publicar no YouTube como **não público** (acesso por link)

### 2. Apresentação de slides
- Descrição das tecnologias utilizadas
- Metodologia adotada
- **Todas** as respostas às perguntas do MC2
- **Prints** dos cenários visuais com destaque e contextualização
- Podem auxiliar na condução do vídeo

---

## 🛠 Tecnologias Utilizadas

| Tecnologia | Uso no projeto |
|------------|----------------|
| **Python** | Linguagem principal de análise |
| **SQLite** | Banco de dados unificado (cootefoo_analysis.db) |
| **Pandas** | Manipulação e agregação de dados |
| **Altair** | Gráficos interativos (heatmaps, barras, pizza, scatter) |
| **PyVis / NetworkX** | Network graphs dos knowledge graphs |
| **Leaflet** | Mapas geográficos interativos |
| **JSON** | Dados originais (TROUT.json, FILAH.json, journalist.json) |

---

## 📊 Metodologia Adotada

1. **Exploração inicial** – Análise da estrutura dos 3 datasets (TROUT, FILAH, JOURNALIST)
2. **Modelagem** – Criação de banco SQLite com nós e links normalizados
3. **Indicadores** – Sentimento, indústria (fishing vs tourism), participação
4. **Visualizações** – Network graphs, heatmaps, gráficos comparativos, interface por pessoa
5. **Validação** – Comparação narrativas parciais vs dataset completo

---

## 📝 Respostas às Perguntas (para slides e vídeo)

### Perguntas do MC2 + Mapeamento de Visualizações

---

### **Q1. Há evidência de viés nos datasets TROUT e FILAH?**

**Resposta:** **Sim, evidência forte de viés amostral.**

**Visualizações:**
- `visualizacoes_finais/network_graph_trout.html`
- `visualizacoes_finais/network_graph_filah.html`
- `visualizacoes_finais/network_graph_journalist.html`
- `visualizacoes_finais/q3_scatter_plot_comparativo.html`

**Evidências (incluir no slide):**
- TROUT: ~22% dos nós e ~16% dos links do dataset completo
- TROUT: sentimento ~28% mais negativo (0,40 vs 0,55 real)
- TROUT: sub-representou tourism (26% vs 46% no conjunto completo)
- FILAH: ~46% dos dados omitidos; sentimento ~23% mais negativo
- **Print sugerido:** 3 network graphs lado a lado ou q3_scatter_plot

---

### **Q2. A COOTEFOO como um todo é enviesada?**

**Resposta:** **Não. O comitê é balanceado no dataset completo.**

**Visualizações:**
- `visualizacoes_finais/network_graph_journalist.html`
- `visualizacoes_finais/q2_heatmap_atividades.html`

**Evidências:**
- ~81% das interações positivas
- Sentimento médio 0,55 (positivo)
- Distribuição similar entre indústrias (tourism, fishing, small vessel, etc.)
- **Print sugerido:** heatmap de membros × tópicos

---

### **Q3. As acusações de TROUT são fortalecidas ou enfraquecidas?**

**Resposta:** **Enfraquecidas.**

**Visualização:**
- `visualizacoes_finais/q3_scatter_plot_comparativo.html`

**Evidências:**
- TROUT e FILAH mostram sentimento mais negativo que o dataset completo
- Cherry-picking: TROUT omitiu dados que contradizem a narrativa
- Dataset completo mostra COOTEFOO mais equilibrada
- **Print sugerido:** gráfico de pizza (cobertura) + pizza de sentimentos

---

### **Q4. Visualização para escolher pessoa e destacar diferenças**

**Resposta:** Interface interativa com dropdown.

**Visualização:**
- `visualizacoes_finais/q4_interface_selecao_pessoa.html`

**Funcionalidade:**
- Dropdown para selecionar membro (Seal, Ed Helpsford, Teddy Goldstein, etc.)
- 3 painéis: distribuição de sentimentos, número de menções, sentimento médio
- Comparação TROUT vs FILAH vs JOURNALIST
- **Print sugerido:** tela com dropdown e gráficos para um membro

---

### **Q5. Membro acusado por TROUT – mudança de entendimento**

**Resposta:** **Teddy Goldstein** (acusado de ser pró-pesca).

**Visualização:**
- `visualizacoes_finais/q5_estudo_caso_teddy.html`

**Evidências:**
- Comparação de histogramas e sentimento médio TROUT vs JOURNALIST
- Dataset completo revela visão mais equilibrada (ou que TROUT manteve dados parciais mas omitiu contexto)
- **Print sugerido:** gráfico comparativo TROUT vs JOURNALIST para Teddy

---

### **Q6. Evidências faltantes no TROUT que mais influenciaram o julgamento**

**Resposta:** Interações positivas sobre turismo e contexto completo das decisões.

**Visualização:**
- `visualizacoes_finais/q6_evidencias_faltantes_trout.html`

**Evidências:**
- Gráfico de barras: indústrias/tópicos presentes no JOURNALIST e ausentes no TROUT
- Omitiu participações favoráveis a tourism e razões balanceadas
- **Print sugerido:** barras de “faltando” por indústria

---

### **Q7. Comportamentos mais impactados pelo viés do FILAH**

**Resposta:** Membros com maior diferença |FILAH − JOURNALIST|.

**Visualização:**
- `visualizacoes_finais/q7_impacto_vies_filah.html`

**Evidências:**
- Ranking de membros por magnitude do viés amostral
- Mostra quem foi mais distorcido pelo dataset FILAH
- **Print sugerido:** barras horizontais com ranking

---

### **Q8. Ilustrar o viés do FILAH no contexto do dataset completo**

**Resposta:** Cobertura e sentimento médio por dataset.

**Visualização:**
- `visualizacoes_finais/q8_ilustracao_vies_filah.html`

**Evidências:**
- Gráficos de cobertura (volume) e sentimento médio
- FILAH omitiu tópico “concert” (turismo)
- **Print sugerido:** barras FILAH vs JOURNALIST (cobertura + sentimento)

---

## 🔄 Reflection Questions (incluir nos slides)

### 1. O desafio incentivou novas técnicas para representação visual de knowledge graphs?

**Resposta:** Sim. Foram usadas network graphs interativos (PyVis), heatmaps membros×tópicos, scatter plots para viés, interface com dropdown e mapas geográficos (Leaflet), adequados à exploração de grafos de conhecimento.

### 2. Participou do desafio do ano passado? Isso ajudou?

**[Preencher conforme sua experiência]**

### 3. Qual foi a parte mais difícil e o que tornaria os dados mais acessíveis?

**Resposta:** A estrutura multigrafo e a junção de tipos de nós (place, trip, meeting, person) exigiram modelagem cuidadosa. Documentação explícita dos tipos de relação e exemplos de queries ajudariam bastante.

---

## 📑 Sugestão de Estrutura dos Slides

| Slide | Conteúdo |
|-------|----------|
| 1 | Capa (título, nomes, data) |
| 2 | Contexto do desafio (COOTEFOO, TROUT, FILAH) |
| 3 | Tecnologias utilizadas |
| 4 | Metodologia (resumo em bullets) |
| 5 | Q1 – Viés nos datasets (print + conclusão) |
| 6 | Q2 – COOTEFOO enviesada? (print + conclusão) |
| 7 | Q3 – Acusações TROUT (print + conclusão) |
| 8 | Q4 – Interface por pessoa (print + descrição) |
| 9 | Q5 – Teddy Goldstein (print + conclusão) |
| 10 | Q6 – Evidências faltantes (print + conclusão) |
| 11 | Q7 – Impacto viés FILAH (print + conclusão) |
| 12 | Q8 – Viés FILAH ilustrado (print + conclusão) |
| 13 | Reflection questions |
| 14 | Conclusões gerais |
| 15 | Referências / Repositório (opcional) |

**Importante:** Incluir um número razoável de imagens/figuras em cada resposta e manter o texto conciso (conforme MC2).

---

## 🎬 Roteiro Sugerido para o Vídeo (15–30 min)

| Tempo | Parte | O que fazer |
|-------|-------|-------------|
| 0–2 min | Abertura | Apresentar o desafio MC2 e contexto COOTEFOO/TROUT/FILAH |
| 2–5 min | Metodologia | Explicar pipeline: exploração → banco → visualizações |
| 5–8 min | Q1–Q2 | Mostrar network graphs e heatmap, responder sobre viés e COOTEFOO |
| 8–12 min | Q3–Q4 | Mostrar Q3 e Q4 (interface), explicar enfraquecimento das acusações |
| 12–18 min | Q5–Q8 | Estudo de caso Teddy, evidências faltantes, viés FILAH |
| 18–22 min | Reflection | Comentar as 3 reflection questions |
| 22–25 min | Conclusões | Síntese: ambos os grupos com viés; COOTEFOO balanceada no conjunto completo |
| 25–30 min | Encerramento | Resumo e agradecimentos |

---

## ✅ Checklist Antes de Entregar

- [ ] Vídeo gravado (15–30 min)
- [ ] Vídeo publicado no YouTube (não público)
- [ ] Link do vídeo acessível
- [ ] Slides finalizados com prints e legendas
- [ ] Todas as 8 questões respondidas nos slides
- [ ] Reflection questions incluídas
- [ ] Tecnologias e metodologia descritas
- [ ] Arquivos enviados via SIGAA (link do vídeo + slides)

---

## 📂 Arquivos para Abrir e Gravar Screenshots

```
visualizacoes_finais/
├── network_graph_trout.html
├── network_graph_filah.html
├── network_graph_journalist.html
├── q2_heatmap_atividades.html
├── q3_scatter_plot_comparativo.html
├── q4_interface_selecao_pessoa.html
├── q5_estudo_caso_teddy.html
├── q6_evidencias_faltantes_trout.html
├── q7_impacto_vies_filah.html
├── q8_ilustracao_vies_filah.html
└── conexao_pessoa_viagem_reuniao.html

visualizacoes_geograficas/
├── mapa_lugares_visitados.html
├── heatmap_viagens.html
└── analise_vies_geografico.html

INDEX.html  (se existir – índice geral)
```

---

**Orientação:** Bianchi  
**Projeto:** VAST Challenge 2025 - Mini-Challenge 2
