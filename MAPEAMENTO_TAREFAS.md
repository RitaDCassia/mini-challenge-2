# Mini-Challenge 2 — Mapeamento Tarefas → Visualizações

## Como usar este documento
Use este mapeamento ao preencher o **VAST Challenge 2025 C2 Answer Sheet**.
Para cada tarefa, indique o arquivo de visualização e a resposta em texto breve.

---

## TAREFA 1: Viés nos datasets TROUT e FILAH

**Pergunta:** Há evidência de viés nos datasets TROUT e FILAH? Há evidência de viés nas ações dos membros da COOTEFOO em algum dos datasets?

**Visualizações:**
- `network_graph_trout.html` — Knowledge graph TROUT (subconjunto reduzido)
- `network_graph_filah.html` — Knowledge graph FILAH
- `network_graph_journalist.html` — Referência completa
- `q3_scatter_plot_comparativo.html` — Sentimento, cobertura e % positivas por dataset

**Resposta:** Sim. TROUT e FILAH apresentam viés amostral (menos dados, sentimento mais negativo). Compare os 3 network graphs e o painel Q3.

---

## TAREFA 2: Visão completa da COOTEFOO

**Pergunta:** Como os membros da COOTEFOO gastam seu tempo? O comitê como um todo é enviesado? Forneça evidência visual.

**Visualizações:**
- `network_graph_journalist.html` — Grafo completo
- `q2_heatmap_atividades.html` — Membros × tópicos (sentimento)
- `q3_scatter_plot_comparativo.html` — Gráfico A e C

**Resposta:** O comitê não é enviesado como um todo. O heatmap e o dataset completo mostram equilíbrio entre indústrias.

---

## TAREFA 3: Comparar conclusões TROUT/FILAH vs dataset completo

**Pergunta:** As acusações de TROUT são fortalecidas, enfraquecidas ou permanecem iguais no contexto do dataset completo?

**Visualização:**
- `q3_scatter_plot_comparativo.html` — Sentimento, cobertura, % positivas

**Resposta:** **Enfraquecidas.** TROUT e FILAH mostram sentimento mais negativo e menor cobertura; o dataset completo revela a COOTEFOO mais equilibrada.

---

## TAREFA 4: Escolher pessoa e destacar diferenças

**Pergunta:** Visualização para Ms. Moray escolher uma pessoa e ver o contraste na história que cada dataset conta.

**Visualização:**
- `q4_interface_selecao_pessoa.html` — Dropdown para selecionar membro; mostra sentimentos e menções por dataset

---

## TAREFA 5: Membro acusado por TROUT — mudança de entendimento

**Pergunta:** Escolher pelo menos um membro acusado por TROUT. Mostrar como o entendimento mudou com o dataset completo.

**Visualização:**
- `q5_estudo_caso_teddy.html` — Teddy Goldstein (acusado por TROUT)

---

## TAREFA 6: Evidências faltantes no TROUT

**Pergunta:** Quais evidências faltavam nos dados originais do TROUT que mais influenciaram a mudança de julgamento?

**Visualização:**
- `q6_evidencias_faltantes_trout.html` — Interações por indústria presentes no JOURNALIST e ausentes no TROUT

**Resposta:** Interações positivas sobre turismo, participações favoráveis em tópicos de turismo e contexto completo das decisões.

---

## TAREFA 7: Quem é mais impactado pelo viés do FILAH?

**Pergunta:** Quais comportamentos são mais afetados pelo viés amostral ao usar o dataset FILAH no contexto dos outros dados?

**Visualização:**
- `q7_impacto_vies_filah.html` — Ranking de membros por |FILAH − JOURNALIST|

---

## TAREFA 8: Ilustrar o viés do FILAH

**Pergunta:** Ilustrar o viés dos dados do FILAH no contexto do dataset completo.

**Visualização:**
- `q8_ilustracao_vies_filah.html` — Cobertura e sentimento médio por dataset

---

## BÔNUS (opcionais)
- `conexao_pessoa_viagem_reuniao.html` — Pessoa ↔ viagem ↔ lugar ↔ reunião
- `visualizacoes_geograficas/mapa_lugares_visitados.html` — Mapas

---

## REFLECTION QUESTIONS

**1.** O desafio incentivou o desenvolvimento de novas técnicas para representação visual de knowledge graphs?  
*Sim. Usei network graphs (PyVis), heatmaps, scatter plots e interfaces interativas com dropdown.*

**2.** Você participou do desafio do ano passado? Isso ajudou?  
*[Preencher conforme sua experiência]*

**3.** Qual foi a parte mais difícil e o que tornaria os dados mais acessíveis?  
*Estrutura multigrafo e combinação de tipos de nós (place, trip, meeting, person). Documentação explícita dos tipos de relação ajudaria.*

---

## Nota do desafio
> "Please include a reasonable number of images, graphics, or figures with your responses to each question and keep your textual response brief."

**Arquivos PNG** (para inserir no Answer Sheet):  
`visualizacoes/q1_vies_datasets.png` até `q7_q8_vies_filah.png`
