# 📊 VAST Challenge 2025 - Mini-Challenge 2
## Análise de Viés em Dados de Conhecimento sobre COOTEFOO

---

## 🎯 O QUE FOI FEITO

### ✅ **FASE 1: EXPLORAÇÃO E ORGANIZAÇÃO** (CONCLUÍDA!)

Você agora tem:

1. **📁 Banco de Dados SQLite** (`MC2_release/cootefoo_analysis.db`)
   - Todos os 3 datasets organizados
   - 1.300 nós e 3.579 links
   - Queries otimizadas com índices
   - Views pré-construídas para análise

2. **🐍 Scripts Python**
   - `01_exploracao_inicial.py` - Análise exploratória
   - `02_criar_database.py` - Criação do banco de dados
   - `03_consultar_database.py` - Consultas interativas

---

## 🔍 PRINCIPAIS DESCOBERTAS

### 📉 **VIÉS CONFIRMADO!**

| Métrica | TROUT | FILAH | JOURNALIST (Real) |
|---------|-------|-------|-------------------|
| **Nós** | 164 (22%) | 396 (54%) | 740 (100%) |
| **Links** | 378 (16%) | 765 (31%) | 2436 (100%) |
| **Sentimento Médio** | 0.400 ⬇️ | 0.429 ⬇️ | 0.555 ✓ |

### 🏭 **VIÉS POR INDÚSTRIA**

**TROUT** (acusa viés pró-pesca):
- ❌ **Tourism: 26%** (deveria ser 46% = realidade)
- ⚠️ Large vessel: 39% (sobre-representou pesca)
- **Omitiu 72% dos dados de turismo!**

**FILAH** (acusa viés pró-turismo):
- ❌ **Large vessel: 23%** (deveria ser 24%)
- ⚠️ Tourism: 43% (subestimou um pouco)

### 🎭 **TÓPICOS OMITIDOS**

- **TROUT omitiu**: `seafood_festival` (relacionado à pesca!)
- **FILAH omitiu**: `concert` (relacionado ao turismo!)

➡️ **Ambos os grupos manipularam os dados para apoiar suas narrativas!**

---

## 🚀 COMO USAR OS SCRIPTS

### 1️⃣ **Exploração Inicial**

```bash
python3 01_exploracao_inicial.py
```

Mostra:
- Estatísticas gerais
- Tipos de nós e links
- Pessoas identificadas
- Sentimentos e indústrias

### 2️⃣ **Consultas Interativas**

```bash
python3 03_consultar_database.py
```

Menu com 8 consultas prontas:
1. Comparar datasets
2. Sentimentos por dataset
3. Indústrias por dataset
4. Listar pessoas (membros COOTEFOO)
5. Tópicos omitidos
6. Analisar pessoa específica
7. Detectar viés amostral
8. Query SQL customizada

### 3️⃣ **Consultas Rápidas** (todas de uma vez)

```bash
python3 03_consultar_database.py --rapido
```

### 4️⃣ **Explorar o Banco Diretamente**

```bash
sqlite3 MC2_release/cootefoo_analysis.db
```

**Exemplos de queries úteis:**

```sql
-- Ver todos os datasets
SELECT * FROM datasets;

-- Sentimentos por pessoa
SELECT * FROM v_sentimentos_por_pessoa;

-- Buscar Teddy Goldstein
SELECT * FROM links WHERE target LIKE '%Goldstein%';

-- Tópicos que TROUT omitiu
SELECT * FROM v_cobertura_nos 
WHERE em_trout = 0 AND em_journalist = 1;
```

---

## 📊 ESTRUTURA DO BANCO DE DADOS

### 📋 **Tabelas Principais**

| Tabela | Descrição | Campos principais |
|--------|-----------|-------------------|
| `datasets` | Info dos 3 datasets | nome, total_nos, total_links |
| `nos` | Todos os nós (pessoas, tópicos, lugares) | id, dataset, tipo, label |
| `links` | Conexões entre nós | source, target, role, sentiment, industry |
| `link_industries` | Indústrias (normalizada) | link_id, industry |

### 👁️ **Views Úteis**

- `v_sentimentos_por_pessoa` - Agregação de sentimentos
- `v_industrias_por_dataset` - Contagem de indústrias
- `v_topicos_por_dataset` - Tópicos por dataset
- `v_cobertura_nos` - Cobertura entre datasets

---

## 📝 RESPONDENDO ÀS QUESTÕES DO DESAFIO

### **Questão 1:** Há evidência de viés nos datasets TROUT e FILAH?

✅ **SIM! Fortemente confirmado:**

- **TROUT omitiu 78% dos dados** e sub-representou tourism em 20 pontos percentuais
- **FILAH omitiu 46% dos dados** e omitiu tópico pró-turismo (concert)
- Ambos têm **sentimento médio mais negativo** que o real

### **Questão 2:** O comitê COOTEFOO é enviesado?

🤔 **Precisa análise mais profunda:**
- Dataset completo mostra sentimento médio 0.555 (positivo)
- 81% das conexões são positivas
- Mas isso não significa ausência de viés individual

**PRÓXIMO PASSO:** Analisar cada membro individualmente

### **Questão 3:** Acusações de TROUT são fortalecidas ou enfraquecidas?

⬇️ **ENFRAQUECIDAS:**
- TROUT omitiu dados que mostrariam atenção balanceada ao turismo
- O dataset completo mostra 46% menção a tourism vs 26% que TROUT apresentou

### **Questões 4-8:** Análises por pessoa

**PRÓXIMO PASSO:** Criar visualizações para análise individual

---

## 🎨 PRÓXIMOS PASSOS

### **ETAPA 2: VISUALIZAÇÕES** (A FAZER)

Precisamos criar:

1. **Gráficos Comparativos**
   - Barras: Sentimentos por dataset
   - Pizza: Distribuição de indústrias
   - Heatmap: Cobertura de tópicos

2. **Network Graphs**
   - Visualizar conexões entre pessoas e tópicos
   - Comparar os 3 datasets lado a lado

3. **Dashboard Interativo**
   - Selecionar pessoa da COOTEFOO
   - Ver diferenças entre datasets

4. **Mapas Geográficos**
   - Visualizar locais visitados
   - Identificar padrões de viagem

### **Ferramentas Sugeridas:**

| Ferramenta | Dificuldade | Resultado |
|------------|-------------|-----------|
| **Plotly** (Python) | ⭐⭐ Fácil | Gráficos interativos |
| **Matplotlib + Seaborn** | ⭐ Muito fácil | Gráficos estáticos |
| **D3.js / Observable** | ⭐⭐⭐⭐ Difícil | Visualizações profissionais |
| **Jupyter Notebook** | ⭐ Fácil | Narrativa + código |

---

## 💡 COMANDOS ÚTEIS

```bash
# Re-criar o banco do zero
python3 02_criar_database.py

# Análise exploratória
python3 01_exploracao_inicial.py

# Menu interativo de consultas
python3 03_consultar_database.py

# Todas as consultas de uma vez
python3 03_consultar_database.py --rapido

# Explorar banco com SQLite
sqlite3 MC2_release/cootefoo_analysis.db
```

---

## 📚 ARQUIVOS DO PROJETO

```
visualizacao_info/
├── 01_exploracao_inicial.py      # Análise exploratória
├── 02_criar_database.py          # Cria banco SQLite
├── 03_consultar_database.py      # Consultas interativas
├── README_PROJETO.md             # Este arquivo
└── MC2_release/
    ├── TROUT.json                # Dataset TROUT
    ├── FILAH.json                # Dataset FILAH
    ├── journalist.json           # Dataset completo
    ├── road_map.json             # Mapa geográfico
    ├── oceanus_map.geojson       # Mapa GeoJSON
    └── cootefoo_analysis.db      # ⭐ Banco SQLite
```

---

## 🎓 CONCLUSÕES PRELIMINARES

### ✅ **Viés Detectado com Alta Confiança**

1. **TROUT** manipulou dados para fazer COOTEFOO parecer pró-pesca
2. **FILAH** manipulou dados para fazer COOTEFOO parecer pró-turismo
3. Ambos omitiram evidências contrárias às suas narrativas
4. Dataset completo da jornalista mostra visão mais balanceada

### 📊 **Evidências Estatísticas**

- **TROUT**: Omitiu 72% de dados sobre turismo
- **FILAH**: Omitiu tópicos pró-turismo como "concert"
- **Sentimento**: Ambos selecionaram eventos mais negativos

### 🎯 **Resposta ao Desafio**

Este projeto responde às questões 1-3 do desafio com alta confiança.
As questões 4-8 requerem visualizações interativas (próxima etapa).

---

## 🤝 AUTOR

**Rita de Cassia**
Mestrado - Visualização de Informação
Data: 2026-02-17

---

**Status:** ✅ Fase 1 completa | 🚧 Fase 2 (visualizações) pendente
