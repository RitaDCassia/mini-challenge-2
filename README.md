# 🎯 VAST Challenge 2025 - Mini-Challenge 2
## Análise de Viés em Dados da COOTEFOO

**Autor:** Rita de Cassia  
**Data:** 18 de fevereiro de 2026  
**Status:** ✅ Completo

---

## 📊 **MEMBROS DA COOTEFOO (6 pessoas)**

| Nome | Cargo | Menções Total |
|------|-------|---------------|
| **Seal** | Committee Chair | 72 |
| **Ed Helpsford** | Vice Chair | 80 |
| **Teddy Goldstein** | Treasurer | 88 |
| **Simone Kat** | Member | 180 |
| **Tante Titan** | Member | 108 |
| **Carol Limpet** | Member | 84 |

**Nota:** Outros nomes nos dados são organizações/stakeholders, NÃO membros do comitê.

---

## 📊 **VISUALIZAÇÕES CRIADAS**

### **🔗 Network Graphs (Principal - Knowledge Graph!)**

**Arquivos:**
- `visualizacoes_finais/network_graph_trout.html`
- `visualizacoes_finais/network_graph_filah.html`
- `visualizacoes_finais/network_graph_journalist.html`

**O que mostram:**
- Conexões entre os 6 MEMBROS e TÓPICOS
- Cores por sentimento (verde=positivo, vermelho=negativo)
- Espessura = intensidade
- **INTERATIVO:** arraste nós, zoom, clique

**Por que são importantes:**
- Mostram a ESTRUTURA do knowledge graph
- Permitem comparação visual entre datasets
- Revelam padrões de conexão

---

### **🔥 Heatmap Matrix**

**Arquivo:** `visualizacoes_finais/q2_heatmap_atividades.html`

**O que mostra:**
- Matriz: 6 Membros × Tópicos
- Cor indica sentimento de cada membro em cada tópico
- Identifica padrões: quem é pró-tourism, pró-fishing

---

### **📈 Scatter Plot Comparativo**

**Arquivo:** `visualizacoes_finais/q3_scatter_plot_comparativo.html`

**O que mostra:**
- TROUT vs JOURNALIST
- FILAH vs JOURNALIST
- Pontos na linha diagonal = sem viés
- Pontos fora da linha = viés amostral

---

### **📊 Gráficos PNG (Backup)**

**Pasta:** `visualizacoes/` (6 arquivos, 300 DPI)

Para inserir em relatório Word/PowerPoint

---

### **🗺️ Mapas Geográficos (Bônus)**

**Pasta:** `visualizacoes_geograficas/` (3 mapas interativos)

---

## 🗄️ **BANCO DE DADOS**

**Arquivo:** `MC2_release/cootefoo_analysis.db` (1.6 MB)

**Contém:**
- 3 datasets (TROUT, FILAH, JOURNALIST)
- 1.300 nós
- 3.579 links
- 2.637 pontos geográficos
- **6 membros da COOTEFOO** (identificados corretamente)

---

## 📋 **RESPOSTAS ÀS 8 QUESTÕES**

### **Q1: Há viés nos datasets?**
**✅ SIM!** 
- TROUT omitiu 78% dos dados
- FILAH omitiu 46%
- **Visualização:** Network graphs mostram diferenças de cobertura

### **Q2: COOTEFOO é enviesada?**
**❌ NÃO!**
- 81% interações positivas
- Sentimento médio 0.555
- **Visualização:** Heatmap mostra equilíbrio geral

### **Q3: Acusações fortalecidas?**
**⬇️ ENFRAQUECIDAS!**
- TROUT distorceu -28%
- **Visualização:** Scatter plot mostra pontos fora da linha

### **Q4-8:** Ver visualizações específicas

---

## 🚀 **COMO USAR**

### **1. Ver Network Graphs (PRINCIPAL!):**
```bash
open visualizacoes_finais/network_graph_journalist.html
```

Compare os 3 grafos (TROUT, FILAH, JOURNALIST) visualmente!

### **2. Ver Heatmap:**
```bash
open visualizacoes_finais/q2_heatmap_atividades.html
```

### **3. Ver Scatter Plot:**
```bash
open visualizacoes_finais/q3_scatter_plot_comparativo.html
```

---

## 🎯 **ESTRUTURA DO PROJETO (LIMPA)**

```
visualizacao_info/
├── visualizacoes_finais/          ⭐ VISUALIZAÇÕES PROFISSIONAIS
│   ├── network_graph_*.html       (3 grafos)
│   ├── q2_heatmap_atividades.html
│   └── q3_scatter_plot_comparativo.html
│
├── visualizacoes/                 (6 PNG backup)
├── visualizacoes_geograficas/     (3 mapas)
│
├── MC2_release/
│   └── cootefoo_analysis.db       (banco 1.6 MB)
│
├── Scripts essenciais:
│   ├── 02_criar_database.py
│   ├── 03_consultar_database.py
│   ├── 09_listar_pessoas.py
│   ├── 10_visualizacao_geografica.py
│   └── 11_visualizacoes_profissionais.py  ⭐ NOVO!
│
└── Documentação:
    ├── README.md                  ⭐ Este arquivo
    ├── RESPOSTAS_COMPLETAS.md
    ├── ANALISE_CRITICA_COMPLETA.md
    ├── COMECE_AQUI.txt
    └── INSTRUCOES_ENTREGA.txt
```

---

## 🏆 **CONCLUSÃO PRINCIPAL**

TROUT e FILAH manipularam dados (cherry-picking).  
COOTEFOO é balanceada, sem viés sistêmico.  
**6 membros** identificados corretamente.

---

**Leia:** `ANALISE_CRITICA_COMPLETA.md` para detalhes completos
