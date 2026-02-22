# Texto dos Slides — TP3 VAST MC2

Conteúdo pronto para colar nos slides. Inclui título, resposta, bullets e qual print usar.

---

## Slide 1 — Capa

**Título:** VAST Challenge 2025 — Mini-Challenge 2  
**Subtítulo:** Análise de viés nos datasets COOTEFOO  
**Linhas:** Nomes, disciplina, data

---

## Slide 2 — Contexto do desafio

**Título:** Contexto

**Bullets:**
- COOTEFOO: comitê que decide sobre pesca e turismo em Oceanus
- 3 knowledge graphs sobre as mesmas decisões:
  - **TROUT** — narrativa pró-pesca
  - **FILAH** — narrativa pró-turismo
  - **JOURNALIST** — dataset completo (jornalista independente)
- Objetivo: detectar viés amostral e comparar narrativas

---

## Slide 3 — Dados e metodologia

**Título:** Dados e metodologia

**Bullets:**
- 3 knowledge graphs: TROUT, FILAH, JOURNALIST
- TROUT e FILAH: narrativas parciais
- JOURNALIST: dataset completo
- Extração de participações: sentimento (-1 a 1), indústria (tourism, fishing)
- Visual analytics: Altair, Pandas, SQLite, PyVis, NetworkX

---

## Slide 4 — Modelagem do banco

**Título:** Modelagem do banco de dados

**Bullets:**
- Banco SQLite unificado: `cootefoo_analysis.db`
- Tabelas: datasets, nos, links, link_industries, membros_cootefoo
- Diagrama MER disponível em `figuras/modelagem_banco.html`

**Print:** Screenshot do MER (abrir `figuras/modelagem_banco.html` no navegador)

---

## Slide 5 — Q1: Viés nos datasets

**Título:** Q1 — Há evidência de viés nos datasets TROUT e FILAH?

**Resposta:** **Sim, evidência forte de viés amostral.**

**Evidências (bullets):**
- TROUT: ~22% dos nós e ~16% dos links do dataset completo
- TROUT: sentimento ~28% mais negativo (0,40 vs 0,55 real)
- TROUT: sub-representou tourism (26% vs 46% no conjunto completo)
- FILAH: ~46% dos dados omitidos; sentimento ~23% mais negativo

**Print:** `q1_painel_vies_datasets.html` ou `q3_scatter_plot_comparativo.html`

---

## Slide 6 — Q2: COOTEFOO enviesada?

**Título:** Q2 — A COOTEFOO como um todo é enviesada?

**Resposta:** **Não. O comitê é balanceado no dataset completo.**

**O que estávamos investigando:**
- TROUT acusa o comitê de ignorar turismo; FILAH apresenta outra perspectiva. A pergunta é: quando olhamos para *todos* os dados (JOURNALIST), a COOTEFOO age de forma enviesada?
- Usamos o dataset JOURNALIST (completo e independente) para avaliar o comitê como um todo, não as narrativas parciais.

**Evidências (bullets):**
- **81% das interações** registradas no dataset completo são positivas; apenas ~12% negativas
- **Sentimento médio 0,55** (escala -1 a 1) — tendência claramente positiva nas decisões
- **Distribuição equilibrada entre indústrias:** tourism, fishing, small vessel aparecem com pesos similares; nenhuma indústria é sistematicamente preterida
- **Heatmap membros × tópicos:** mostra que cada membro tem participações tanto em tópicos ligados a pesca quanto a turismo, sem padrão de exclusão
- **Conclusão:** Os vieses estão nas amostras TROUT e FILAH, não no comitê em si

**Print:** `q2_heatmap_atividades.html`

---

## Slide 6b — Como ler o heatmap (Q2)

**Título:** Como ler o heatmap — Membros × Tópicos

**Explicação do gráfico:**

- **Eixo X (horizontal):** Tópicos das decisões do comitê (ex.: marine_life_deck, seafood_festival, affordable_housing, concert, etc.)
- **Eixo Y (vertical):** Membros da COOTEFOO (Seal, Ed Helpsford, Teddy Goldstein, Simone Kat, Tante Titan, Carol Limpet)
- **Cor de cada célula:** Sentimento médio daquele membro naquele tópico
  - **Verde (positivo):** postura favorável naquele tópico
  - **Cinza (neutro):** sentimento próximo de zero
  - **Azul (negativo):** postura desfavorável naquele tópico
- **Escala:** -1 (muito negativo) a +1 (muito positivo)
- **Interpretação:** Se um membro tiver muitas células verdes em tópicos de turismo e muitas azuis em tópicos de pesca (ou vice-versa), haveria indício de viés. O equilíbrio de cores ao longo das linhas indica posicionamento balanceado.

**Dica para o vídeo:** Apontar uma linha (membro) e explicar que a variedade de cores mostra participação em tópicos diversos, sem padrão de exclusão.

---

## Slide 7 — Q3: Acusações TROUT

**Título:** Q3 — As acusações de TROUT são fortalecidas ou enfraquecidas pelo dataset completo?

**Resposta:** **Enfraquecidas.**

**O que estávamos investigando:**
- TROUT acusa a COOTEFOO de ignorar turismo. A pergunta é: quando comparamos TROUT e FILAH com o dataset completo (JOURNALIST), as acusações ganham ou perdem força?
- Dois gráficos lado a lado: cobertura (volume por fonte) e sentimento (positivos vs negativos no dataset completo).

**Como ler o gráfico:**
- **Pizza esquerda:** volume de interações por fonte (TROUT, FILAH, JOURNALIST). Valores nas fatias mostram quantidade e % do total.
- **Pizza direita:** distribuição de sentimento no JOURNALIST (positivos, neutros, negativos). Mostra que a maioria é positiva.

**Evidências (bullets):**
- TROUT e FILAH representam só parte do dataset (ex.: TROUT ≈ 41%, FILAH ≈ 55% do total)
- Cherry-picking: TROUT omitiu dados que contradizem a narrativa
- Dataset completo: ~82% interações positivas — COOTEFOO mais equilibrada do que TROUT sugere
- Acusações de que o comitê ignora turismo não se sustentam

**Print:** `q3_scatter_plot_comparativo.html`

---

## Slide 8 — Q4: Interface por pessoa

**Título:** Q4 — Visualização para escolher pessoa e destacar diferenças entre os datasets

**Resposta:** Interface interativa com dropdown que permite analisar cada membro individualmente.

**O que estávamos investigando:**
- Como cada membro da COOTEFOO é retratado em TROUT, FILAH e JOURNALIST?
- Quais membros têm narrativas mais distorcidas pelos datasets parciais?
- A interface permite comparar, para cada pessoa, volume de menções e sentimento médio por fonte.

**Como usar o gráfico:**
- **Dropdown:** Selecione o membro (Seal, Ed Helpsford, Teddy Goldstein, Simone Kat, Tante Titan, Carol Limpet)
- **Painel 1:** Pontos mostram a distribuição de sentimentos (cada ponto = uma interação)
- **Painel 2:** Barras com total de menções por dataset
- **Painel 3:** Barras com sentimento médio por dataset (-1 a 1)
- **Cores:** TROUT (azul), FILAH (roxo), JOURNALIST (verde) — mesma paleta das outras visualizações

**Evidências (bullets):**
- Alguns membros aparecem só em TROUT ou só em FILAH; outros em todos
- Diferenças grandes entre sentimento médio TROUT vs JOURNALIST indicam distorção
- Interface ideal para explorar casos individuais (ex.: Teddy Goldstein na Q5)

**Print:** `q4_interface_selecao_pessoa.html` — um slide por membro (ver abaixo)

---

## Slide 8a — Q4: Seal (Chair)

**Título:** Q4 — Seal (Chair)

**Print:** Screenshot do dropdown com "Seal" selecionado

**Bullets:**
- Único membro que aparece nos 3 datasets (TROUT, FILAH, JOURNALIST)
- 60 menções em cada fonte — cobertura equilibrada
- Sentimento médio ~0,11 (próximo de neutro) em todos
- Narrativa consistente: nenhum dataset distorce a visão do Chair

---

## Slide 8b — Q4: Ed Helpsford (Vice Chair)

**Título:** Q4 — Ed Helpsford (Vice Chair)

**Print:** Screenshot com "Ed Helpsford" selecionado

**Bullets:**
- Aparece em TROUT e JOURNALIST (não em FILAH)
- 100 menções em cada — TROUT não omitiu dados de Ed
- Sentimento médio 0,70 (positivo) em ambos
- TROUT retratou Ed de forma similar ao dataset completo

---

## Slide 8c — Q4: Teddy Goldstein (Treasurer)

**Título:** Q4 — Teddy Goldstein (Treasurer) — foco da Q5

**Print:** Screenshot com "Teddy Goldstein" selecionado

**Bullets:**
- Acusado por TROUT de ser pró-pesca
- Aparece em TROUT e JOURNALIST (80 menções em cada) — TROUT não omitiu volume
- Sentimento médio 0,34 (levemente positivo) em ambos
- TROUT manteve os dados, mas a narrativa acusatória depende do contexto omitido (Q6)

---

## Slide 8d — Q4: Simone Kat

**Título:** Q4 — Simone Kat

**Print:** Screenshot com "Simone Kat" selecionado

**Bullets:**
- Aparece só em FILAH e JOURNALIST — TROUT omitiu completamente
- 210 menções, sentimento médio 0,47 (positivo)
- Exemplo de membro invisível no dataset TROUT
- FILAH e JOURNALIST retratam visão mais completa

---

## Slide 8e — Q4: Tante Titan

**Título:** Q4 — Tante Titan

**Print:** Screenshot com "Tante Titan" selecionado

**Bullets:**
- Aparece APENAS em JOURNALIST (270 menções, sentimento 0,82)
- TROUT e FILAH omitiram completamente — membro mais invisível nos datasets parciais
- Maior volume de menções no dataset completo
- Evidência forte de viés amostral: quem decide o que incluir?

---

## Slide 8f — Q4: Carol Limpet

**Título:** Q4 — Carol Limpet

**Print:** Screenshot com "Carol Limpet" selecionado

**Bullets:**
- Aparece só em FILAH e JOURNALIST — TROUT omitiu
- 105 menções, sentimento médio 0,66 (positivo)
- Outro caso de omissão seletiva pelo TROUT
- FILAH e JOURNALIST mostram Carol de forma equilibrada

---

## Slide 9 — Q5: Teddy Goldstein

**Título:** Q5 — O membro acusado por TROUT de ser pró-pesca — como mudou o entendimento com o dataset completo?

**Resposta:** **Teddy Goldstein** (acusado por TROUT de ser pró-pesca).

**O que estávamos investigando:**
- TROUT acusa Teddy Goldstein de favorecer a pesca. A pergunta: quando olhamos o dataset completo (JOURNALIST), essa acusação se sustenta ou cai?
- Se TROUT tivesse omitido dados de Teddy, veríamos diferença de volume ou de sentimento entre TROUT e JOURNALIST.

**Como ler o gráfico:**
- **Esquerda:** histogramas da distribuição de sentimentos (TROUT vs JOURNALIST), um por coluna
- **Direita:** barras com sentimento médio por dataset (-1 a 1)
- **Cores:** TROUT (azul), JOURNALIST (verde) — paleta padronizada

**Evidências (bullets):**
- TROUT e JOURNALIST têm o **mesmo volume** (80 menções) e a **mesma média** (~0,34)
- TROUT não omitiu dados de Teddy — incluiu as mesmas interações
- O viés está no **contexto omitido**: TROUT escolheu quais outros membros e tópicos mostrar, criando narrativa acusatória
- Tipo de evidência omitida (Q6): interações positivas sobre turismo de outros membros que equilibram o quadro

**Print:** `q5_estudo_caso_teddy.html`

---

## Slide 10 — Q6: Evidências faltantes

**Título:** Q6 — Quais evidências faltantes no TROUT mais influenciaram o julgamento?

**Resposta:** Interações positivas sobre turismo e contexto completo das decisões.

**O que estávamos investigando:**
- TROUT omitiu dados que contradizem sua narrativa. Quais tipos de evidência foram mais excluídos?
- O gráfico mostra, por indústria, quantas interações existem no JOURNALIST e não estão no TROUT.

**Como ler o gráfico:**
- **Barras horizontais:** cada barra = uma indústria (tourism, fishing, small vessel, etc.)
- **Comprimento da barra:** número de interações que o TROUT omitiu (presentes no JOURNALIST, ausentes no TROUT)
- **Cor coral:** destaca o que foi omitido
- Quanto maior a barra, mais evidências daquela indústria o TROUT excluiu

**Evidências (bullets):**
- TROUT omitiu em grande parte interações ligadas a **tourism** — exatamente o que contradiz a acusação de que COOTEFOO ignora turismo
- Omitiu participações favoráveis, razões balanceadas e contexto completo das decisões
- Cherry-picking: selecionou o que apoiava a narrativa e descartou o que contradizia
- Criou falsa impressão de que o comitê favorece pesca em detrimento de turismo

**Print:** `q6_evidencias_faltantes_trout.html`

---

## Slide 11 — Q7: Impacto viés FILAH

**Título:** Q7 — Quais membros foram mais impactados pelo viés do FILAH?

**Resposta:** Membros com maior diferença |FILAH − JOURNALIST| no sentimento médio.

**O que estávamos investigando:**
- O FILAH, como o TROUT, usa amostragem parcial. Quem teve a narrativa mais distorcida?
- Calculamos a diferença absoluta entre o sentimento médio no FILAH e no JOURNALIST para cada membro.

**Como ler o gráfico:**
- **Barras horizontais:** cada barra = um membro da COOTEFOO
- **Comprimento da barra:** magnitude da diferença |FILAH − JOURNALIST|
- **Cor roxa:** associada ao FILAH (paleta padronizada)
- Quanto maior a barra, mais o FILAH distorceu a visão daquele membro em relação ao dataset completo

**Evidências (bullets):**
- Ranking de membros por magnitude do viés amostral do FILAH
- Membros que só aparecem em JOURNALIST (não no FILAH) tendem a ter diferença maior
- Complementa a Q4: mostra quem foi mais "invisível" ou mal representado pelo FILAH
- Viés do FILAH é o espelho do TROUT: cada um distorce na direção da própria narrativa

**Print:** `q7_impacto_vies_filah.html`

---

## Slide 12 — Q8: Ilustração viés FILAH

**Título:** Q8 — Como ilustrar o viés do FILAH no contexto do dataset completo?

**Resposta:** Comparar cobertura (volume) e sentimento médio dos 3 datasets lado a lado.

**O que estávamos investigando:**
- O FILAH, como o TROUT, usa amostragem parcial. Como mostrar isso de forma direta?
- Dois gráficos: um com volume de interações, outro com sentimento médio, para TROUT, FILAH e JOURNALIST.

**Como ler o gráfico:**
- **Gráfico esquerdo:** volume de interações por dataset — JOURNALIST tem mais dados; TROUT e FILAH têm menos
- **Gráfico direito:** sentimento médio (-1 a 1) — JOURNALIST tende a ser mais positivo; TROUT e FILAH mais negativos
- **Cores:** TROUT (azul), FILAH (roxo), JOURNALIST (verde) — paleta padronizada

**Evidências (bullets):**
- FILAH e TROUT têm menos interações que o dataset completo
- Ambos mostram sentimento mais negativo que o JOURNALIST
- FILAH omitiu tópico "concert" (turismo), criando narrativa distorcida
- Espelho do TROUT: ambos usaram cherry-picking na direção oposta

**Print:** `q8_ilustracao_vies_filah.html`

---

## Slide 13 — Reflection questions

**Título:** Reflection questions

**1. O desafio incentivou novas técnicas para representação visual de knowledge graphs?**  

Sim. Foram usadas:

- **Altair** — painel editorial (barras empilhadas, boxplot, cobertura), heatmap membros×tópicos, pizzas comparativas, interface dropdown por membro, histogramas e barras horizontais; paleta padronizada (azul/roxo/verde pastel) em todas as visualizações
- **Network graphs** (PyVis/vis.js) — grafos interativos TROUT, FILAH, JOURNALIST
- **Mapas geográficos** (Leaflet) — lugares visitados, heatmap de viagens
- **SQLite** — modelagem unificada dos 3 knowledge graphs em banco relacional
- Abordagem adequada à exploração de grafos de conhecimento: múltiplas views (painel, heatmap, por pessoa) para detectar viés

**2. Participou do desafio do ano passado? Isso ajudou?**  

[Preencher conforme sua experiência]

**3. Qual foi a parte mais difícil e o que tornaria os dados mais acessíveis?**  

- **Mais difícil:** estrutura multigrafo (place, trip, meeting, person) e junção de tipos de nós; mapear participações (sentiment, industry) aos nós corretos; decidir como normalizar indústrias (tourism vs fishing vs vessel)
- **Para maior acessibilidade:** documentação explícita dos tipos de relação; exemplos de queries SQL; schema formal dos JSONs; lista de atributos por tipo de nó

---

## Slide 14 — Conclusões gerais

**Título:** Conclusões

**Bullets:**
- **TROUT e FILAH:** ambos usaram viés amostral (cherry-picking) para criar narrativas falsas
- **COOTEFOO:** não é enviesada como um todo — comitê balanceado no dataset completo
- **Evidências:** ~81% interações positivas, sentimento médio 0,55, distribuição equilibrada entre indústrias
- **Veredito:** acusações de ambos os grupos foram enfraquecidas pelo dataset completo

---

## Slide 15 — Referências

**Título:** Referências / Repositório

**Texto:**
- VAST Challenge 2025 — Mini-Challenge 2  
- Link do repositório (se houver)  
- [Orientação: Bianchi]

---

## Resumo — Onde pegar cada print

| Slide | Arquivo HTML |
|-------|--------------|
| Q1 | `visualizacoes_finais/q1_painel_vies_datasets.html` |
| Q2 + Como ler heatmap | `visualizacoes_finais/q2_heatmap_atividades.html` |
| Q3 | `visualizacoes_finais/q3_scatter_plot_comparativo.html` |
| Q4 | `visualizacoes_finais/q4_interface_selecao_pessoa.html` |
| Q5 | `visualizacoes_finais/q5_estudo_caso_teddy.html` |
| Q6 | `visualizacoes_finais/q6_evidencias_faltantes_trout.html` |
| Q7 | `visualizacoes_finais/q7_impacto_vies_filah.html` |
| Q8 | `visualizacoes_finais/q8_ilustracao_vies_filah.html` |
| Modelagem | `figuras/modelagem_banco.html` |
