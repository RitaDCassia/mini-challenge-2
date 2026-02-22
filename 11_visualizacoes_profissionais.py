#!/usr/bin/env python3
"""
Visualizações PROFISSIONAIS para Knowledge Graphs
VAST Challenge 2025 Mini-Challenge 2

Foco: Visualizações adequadas para GRAFOS DE CONHECIMENTO
- Network graphs interativos
- Heatmaps de conexões
- Sankey diagrams
- Scatter plots
- Matrix views

Autor: Rita de Cassia
Data: 2026-02-18
"""

import sqlite3
import pandas as pd
import altair as alt
import os

OUTPUT_DIR = "visualizacoes_finais"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Configurar Altair - tema profissional
alt.data_transformers.disable_max_rows()


def tema_profissional():
    return {
        "config": {
            "view": {"continuousWidth": 400, "continuousHeight": 300},
            "title": {"font": "DM Sans", "fontSize": 15, "fontWeight": 600},
            "axis": {"labelFont": "DM Sans", "titleFont": "DM Sans", "labelFontSize": 11},
            "legend": {"labelFont": "DM Sans", "titleFont": "DM Sans"},
        }
    }


try:
    alt.themes.register("profissional", tema_profissional)
    alt.themes.enable("profissional")
except Exception:
    pass  # fallback para tema padrão

# OS 6 MEMBROS REAIS DA COOTEFOO (não incluir organizações!)
MEMBROS_COOTEFOO = [
    'Seal',           # Committee Chair
    'Ed Helpsford',   # Vice Chair
    'Teddy Goldstein',# Treasurer
    'Simone Kat',     # Member
    'Tante Titan',    # Member
    'Carol Limpet'    # Member
]

# Paleta padronizada (Q1, Q2, Q3, Q4...)
CORES_DATASET = {
    'TROUT': '#93c5fd',     # azul pastel
    'FILAH': '#c4b5fd',     # roxo pastel
    'JOURNALIST': '#86efac' # verde pastel
}

def conectar_db():
    """Conecta ao banco"""
    return sqlite3.connect('MC2_release/cootefoo_analysis.db')

# ============================================================================
# QUESTÃO 1: Painel de Viés nos Datasets (substitui network graphs)
# ============================================================================

def criar_painel_vies_Q1():
    """
    QUESTÃO 1: Painel editorial — paleta pastel unificada, hierarquia clara, legendas explícitas.
    Gráfico principal: membros × pesca/turismo por dataset.
    Suporte: cobertura, indústria, sentimento, % positivas.
    """
    print("\n📊 Criando PAINEL VIÉS - Questão 1...")

    conn = conectar_db()

    df_nos = pd.read_sql_query("SELECT dataset, COUNT(*) as total FROM nos GROUP BY dataset", conn)
    df_links = pd.read_sql_query(
        """SELECT dataset, COUNT(*) as total FROM links
           WHERE role = 'participant' AND sentiment IS NOT NULL GROUP BY dataset""",
        conn,
    )
    df_nos["tipo"] = "Nós"
    df_links["tipo"] = "Links"
    df_cobertura = pd.concat([
        df_nos.rename(columns={"total": "quantidade"}),
        df_links.rename(columns={"total": "quantidade"}),
    ], ignore_index=True)

    df_ind = pd.read_sql_query("""
        SELECT l.dataset, li.industry, COUNT(*) as total
        FROM links l JOIN link_industries li ON l.id = li.link_id
        WHERE l.role = 'participant'
        GROUP BY l.dataset, li.industry
    """, conn)
    df_ind["ind_cat"] = df_ind["industry"].apply(
        lambda x: "turismo" if "tourism" in str(x).lower() else
                  "pesca" if "fishing" in str(x).lower() or "vessel" in str(x).lower() else "outro"
    )
    df_ind = df_ind.groupby(["dataset", "ind_cat"], as_index=False)["total"].sum()

    df_sent_raw = pd.read_sql_query(
        "SELECT dataset, sentiment FROM links WHERE role = 'participant' AND sentiment IS NOT NULL",
        conn,
    )

    df_pos = pd.read_sql_query("""
        SELECT dataset,
               SUM(CASE WHEN sentiment > 0 THEN 1 ELSE 0 END) as positivos,
               COUNT(*) as total
        FROM links WHERE role = 'participant' AND sentiment IS NOT NULL
        GROUP BY dataset
    """, conn)
    df_pos["pct_positivo"] = (df_pos["positivos"] / df_pos["total"] * 100).round(1)

    membros_str = ",".join([f"'{m}'" for m in MEMBROS_COOTEFOO])
    df_membro_ind = pd.read_sql_query(f"""
        SELECT REPLACE(REPLACE(REPLACE(l.target, 'JOURNALIST_', ''), 'TROUT_', ''), 'FILAH_', '') as pessoa,
               l.dataset, li.industry, COUNT(*) as total
        FROM links l JOIN link_industries li ON l.id = li.link_id
        WHERE l.role = 'participant'
          AND REPLACE(REPLACE(REPLACE(l.target, 'JOURNALIST_', ''), 'TROUT_', ''), 'FILAH_', '') IN ({membros_str})
        GROUP BY pessoa, l.dataset, li.industry
    """, conn)
    df_membro_ind["ind_cat"] = df_membro_ind["industry"].apply(
        lambda x: "turismo" if "tourism" in str(x).lower() else
                  "pesca" if "fishing" in str(x).lower() or "vessel" in str(x).lower() else "outro"
    )
    df_membro_ind = df_membro_ind.groupby(["pessoa", "dataset", "ind_cat"], as_index=False)["total"].sum()
    conn.close()

    # Paletas pastel distintas — zero sobreposição:
    # Datasets: azul pastel, roxo pastel, verde pastel
    # Indústria: teal pastel, âmbar pastel (cores diferentes dos datasets)
    scale_dataset = alt.Scale(
        domain=["TROUT", "FILAH", "JOURNALIST"],
        range=["#93c5fd", "#c4b5fd", "#86efac"],
    )
    scale_ind = alt.Scale(
        domain=["turismo", "pesca", "outro"],
        range=["#67e8f9", "#fde68a", "#e2e8f0"],
    )

    # Estilo editorial: grid leve para ajudar leitura
    axis_config = alt.Axis(
        domain=True,
        domainColor="#e2e8f0",
        grid=True,
        gridColor="#e2e8f0",
        gridOpacity=0.9,
        tickSize=0,
        labelFont="DM Sans",
        labelFontSize=11,
        titleFont="DM Sans",
        titleFontSize=12,
    )

    # Filtrar "outro" do hero
    df_membro_hero = df_membro_ind[df_membro_ind["ind_cat"] != "outro"].copy()
    if len(df_membro_hero) == 0:
        df_membro_hero = df_membro_ind

    # === GRÁFICO PRINCIPAL (hero) — foco total, mais espaço ===
    c_hero = alt.Chart(df_membro_hero).mark_bar(size=24, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("pessoa:N", title="Membro", sort=MEMBROS_COOTEFOO, axis=axis_config),
        y=alt.Y("total:Q", title="Atividades", stack="zero", axis=axis_config),
        color=alt.Color(
            "ind_cat:N",
            scale=scale_ind,
            legend=alt.Legend(title="Indústria", orient="top", direction="horizontal", symbolSize=100),
        ),
        tooltip=["pessoa", "dataset", "ind_cat", "total"],
        row=alt.Row("dataset:N", sort=["TROUT", "FILAH", "JOURNALIST"], header=alt.Header(titleFontSize=13, titleFontWeight=500)),
    ).properties(width=480, height=200)

    # === Apenas 2 suportes: Cobertura + Sentimento (layout limpo) ===
    c_cov = alt.Chart(df_cobertura).mark_bar(size=18, cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
        x=alt.X("quantidade:Q", title="Quantidade", axis=axis_config),
        y=alt.Y("dataset:N", sort=["TROUT", "FILAH", "JOURNALIST"], axis=axis_config),
        color=alt.Color("dataset:N", scale=scale_dataset, legend=alt.Legend(title="Dataset")),
        row=alt.Row("tipo:N", title=None, header=alt.Header(labelFontSize=10)),
        tooltip=["dataset", "tipo", "quantidade"],
    ).properties(width=260, height=75, title=alt.TitleParams("Cobertura dos dados", fontSize=13))

    c_sent = alt.Chart(df_sent_raw).mark_boxplot(size=30, extent="min-max").encode(
        x=alt.X("dataset:N", sort=["TROUT", "FILAH", "JOURNALIST"], title=None, axis=axis_config),
        y=alt.Y("sentiment:Q", title="Sentimento", scale=alt.Scale(domain=[-1.1, 1.1]), axis=axis_config),
        color=alt.Color("dataset:N", scale=scale_dataset, legend=None),
        tooltip=["dataset", alt.Tooltip("sentiment:Q", format=".2f")],
    ).properties(width=260, height=180, title=alt.TitleParams("Sentimento por dataset", fontSize=13))

    # Layout reduzido: hero grande + 1 linha com 2 suportes
    row_support = c_cov | c_sent

    painel = alt.vconcat(
        c_hero,
        row_support,
        spacing=48,
    ).resolve_scale(color="independent").resolve_legend(color="independent").properties(
        title=alt.TitleParams(
            text="Evidência de viés nos datasets TROUT e FILAH",
            subtitle="Compare como cada dataset retrata o equilíbrio pesca/turismo dos membros.",
            fontSize=18,
            fontWeight=600,
            subtitleFontSize=12,
            subtitleColor="#64748b",
        ),
        padding=48,
    ).configure_axis(
        grid=True,
        gridColor="#e2e8f0",
        gridOpacity=0.8,
        domain=True,
        domainColor="#e2e8f0",
        tickSize=0,
        labelFont="DM Sans",
        labelFontSize=11,
        titleFont="DM Sans",
        titleFontSize=12,
    ).configure_view(strokeWidth=0).configure_concat(spacing=30)

    output_file = f"{OUTPUT_DIR}/q1_painel_vies_datasets.html"
    painel.save(output_file)
    print(f"   ✅ Painel Q1 salvo: {output_file}")

# ============================================================================
# QUESTÃO 2: Heatmap Matrix - Atividades dos Membros
# ============================================================================

def criar_heatmap_matrix_Q2():
    """
    QUESTÃO 2: Heatmap mostrando como cada membro se posiciona em cada tópico
    """
    print("\n🔥 Criando HEATMAP MATRIX - Questão 2...")
    
    conn = conectar_db()
    
    df = pd.read_sql_query('''
    SELECT 
        REPLACE(REPLACE(REPLACE(l.target, 'JOURNALIST_', ''), 'TROUT_', ''), 'FILAH_', '') as pessoa,
        n.short_topic as topico,
        AVG(l.sentiment) as sent_medio
    FROM links l
    LEFT JOIN nos n ON l.source LIKE '%' || n.short_topic || '%' AND n.dataset = l.dataset
    WHERE l.role = 'participant'
      AND l.dataset = 'JOURNALIST'
      AND l.sentiment IS NOT NULL
      AND n.tipo = 'topic'
      AND n.short_topic IS NOT NULL
    GROUP BY pessoa, topico
    ''', conn)
    
    conn.close()
    
    # Filtrar apenas membros reais
    df = df[df['pessoa'].isin(MEMBROS_COOTEFOO)]
    
    # Paleta divergente alinhada ao Q1: azul pastel (neg) → cinza (neutro) → verde pastel (pos)
    scale_sentimento = alt.Scale(
        domain=[-1, 0, 1],
        range=['#93c5fd', '#e2e8f0', '#86efac'],  # mesma família pastel do Q1
    )
    
    axis_config = alt.Axis(
        domain=True,
        domainColor='#e2e8f0',
        grid=True,
        gridColor='#e2e8f0',
        gridOpacity=0.9,
        tickSize=0,
        labelFont='DM Sans',
        labelFontSize=11,
        titleFont='DM Sans',
        titleFontSize=12,
    )
    
    axis_x = alt.Axis(
        domain=True,
        domainColor='#e2e8f0',
        grid=True,
        gridColor='#e2e8f0',
        gridOpacity=0.9,
        tickSize=0,
        labelAngle=-60,
        labelLimit=120,
        labelPadding=12,
        titlePadding=20,
        labelFont='DM Sans',
        labelFontSize=10,
        titleFont='DM Sans',
        titleFontSize=12,
    )
    
    axis_y = alt.Axis(
        domain=True,
        domainColor='#e2e8f0',
        grid=True,
        gridColor='#e2e8f0',
        gridOpacity=0.9,
        tickSize=0,
        labelLimit=140,
        labelPadding=12,
        titlePadding=25,
        labelFont='DM Sans',
        labelFontSize=11,
        titleFont='DM Sans',
        titleFontSize=12,
    )
    
    heatmap = alt.Chart(df).mark_rect(stroke='#e2e8f0', strokeWidth=0.5).encode(
        x=alt.X('topico:N', title='Tópico', sort=None, axis=axis_x),
        y=alt.Y('pessoa:N', title='Membro da COOTEFOO', sort=MEMBROS_COOTEFOO, axis=axis_y),
        color=alt.Color('sent_medio:Q',
                       title='Sentimento',
                       scale=scale_sentimento,
                       legend=alt.Legend(orient='right', titleLimit=120, padding=20, tickCount=5)),
        tooltip=['pessoa', 'topico', alt.Tooltip('sent_medio:Q', format='.2f', title='Sent. médio')],
    ).properties(
        width=1200,
        height=480,
        title=alt.TitleParams(
            text='COOTEFOO é enviesada como um todo? — Não.',
            subtitle='Sentimento médio de cada membro em cada tópico (dataset JOURNALIST completo).',
            fontSize=16,
            fontWeight=600,
            subtitleFontSize=12,
            subtitleColor='#64748b',
        ),
    ).configure_view(strokeWidth=0).configure(
        padding={'left': 60, 'top': 40, 'right': 90, 'bottom': 100},
    ).configure_axis(
        grid=True,
        gridColor='#e2e8f0',
        gridOpacity=0.8,
        domain=True,
        domainColor='#e2e8f0',
        tickSize=0,
        labelFont='DM Sans',
        labelFontSize=11,
        titleFont='DM Sans',
        titleFontSize=12,
    ).configure_legend(
        padding=25,
        labelLimit=100,
    )
    
    output_file = f'{OUTPUT_DIR}/q2_heatmap_atividades.html'
    heatmap.save(output_file)
    
    print(f"   ✅ Heatmap matrix salvo: {output_file}")
    print(f"   📊 {len(df)} interações visualizadas")

# ============================================================================
# QUESTÃO 4: Interface Interativa para Selecionar Pessoa
# ============================================================================

def criar_interface_selecao_pessoa_Q4():
    """
    QUESTÃO 4: Interface para selecionar pessoa e ver diferenças entre datasets
    Usa Altair com dropdown FUNCIONAL
    """
    print("\n👤 Criando INTERFACE INTERATIVA - Questão 4...")
    
    conn = conectar_db()
    
    df = pd.read_sql_query('''
    SELECT 
        REPLACE(REPLACE(REPLACE(target, 'JOURNALIST_', ''), 'TROUT_', ''), 'FILAH_', '') as pessoa,
        dataset,
        sentiment,
        industry,
        reason
    FROM links
    WHERE role = 'participant' AND sentiment IS NOT NULL
    ''', conn)
    
    conn.close()
    
    # Filtrar apenas membros reais
    df = df[df['pessoa'].isin(MEMBROS_COOTEFOO)]
    
    # Criar dropdown - Altair v5+ exige value como Sequence (lista)
    dropdown = alt.binding_select(
        options=MEMBROS_COOTEFOO,
        name='Selecione Membro da COOTEFOO: '
    )
    
    selection = alt.selection_point(
        fields=['pessoa'],
        bind=dropdown,
        value=[{'pessoa': MEMBROS_COOTEFOO[0]}]
    )
    
    # Dados filtrados
    base = alt.Chart(df).add_params(selection).transform_filter(selection)
    
    scale_dataset = alt.Scale(
        domain=list(CORES_DATASET.keys()),
        range=list(CORES_DATASET.values()),
    )
    
    axis_config = alt.Axis(
        domain=True,
        domainColor='#e2e8f0',
        grid=True,
        gridColor='#e2e8f0',
        gridOpacity=0.9,
        tickSize=0,
        labelFont='DM Sans',
        labelFontSize=11,
        titleFont='DM Sans',
        titleFontSize=12,
    )
    
    # Gráfico 1: Distribuição de sentimentos
    c1 = base.mark_point(filled=True, size=60).encode(
        x=alt.X('dataset:N', title='Dataset', sort=['TROUT', 'FILAH', 'JOURNALIST'], axis=axis_config),
        y=alt.Y('sentiment:Q', title='Sentimento', scale=alt.Scale(domain=[-1.1, 1.1]), axis=axis_config),
        color=alt.Color('dataset:N', scale=scale_dataset, legend=None),
        tooltip=['pessoa', 'dataset', alt.Tooltip('sentiment:Q', format='.2f'), 'reason']
    ).properties(width=260, height=320, title='Distribuição de Sentimentos')
    
    # Gráfico 2: Contagem
    c2 = base.mark_bar(size=32, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X('dataset:N', title='Dataset', sort=['TROUT', 'FILAH', 'JOURNALIST'], axis=axis_config),
        y=alt.Y('count():Q', title='Número de Menções', axis=axis_config),
        color=alt.Color('dataset:N', scale=scale_dataset, legend=None),
        tooltip=['dataset', 'count()']
    ).properties(width=260, height=320, title='Total de Menções')
    
    # Gráfico 3: Sentimento médio
    c3 = base.mark_bar(size=32, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X('dataset:N', title='Dataset', sort=['TROUT', 'FILAH', 'JOURNALIST'], axis=axis_config),
        y=alt.Y('mean(sentiment):Q', title='Sentimento Médio',
               scale=alt.Scale(domain=[-1.1, 1.1]), axis=axis_config),
        color=alt.Color('dataset:N', scale=scale_dataset, legend=None),
        tooltip=['dataset', alt.Tooltip('mean(sentiment):Q', format='.3f')]
    ).properties(width=260, height=320, title='Sentimento Médio')
    
    final = (c1 | c2 | c3).properties(
        title=alt.TitleParams(
            text='Q4: Análise individual por membro',
            subtitle='Selecione um membro no dropdown e compare TROUT vs FILAH vs JOURNALIST.',
            fontSize=16,
            fontWeight=600,
            subtitleFontSize=12,
            subtitleColor='#64748b',
        ),
        padding=40,
    ).configure_axis(
        grid=True,
        gridColor='#e2e8f0',
        gridOpacity=0.8,
        domain=True,
        domainColor='#e2e8f0',
        tickSize=0,
        labelFont='DM Sans',
        labelFontSize=11,
        titleFont='DM Sans',
        titleFontSize=12,
    ).configure_view(strokeWidth=0)
    
    output_file = f'{OUTPUT_DIR}/q4_interface_selecao_pessoa.html'
    final.save(output_file)
    
    print(f"   ✅ Interface interativa salva: {output_file}")
    print(f"   👥 {len(MEMBROS_COOTEFOO)} membros disponíveis no dropdown")

# ============================================================================
# QUESTÃO 3: Acusações fortalecidas ou enfraquecidas?
# ============================================================================

def criar_scatter_plot_Q3():
    """
    QUESTÃO 3: TROUT/FILAH vs dataset completo.
    Pizza (cobertura) + pizza (sentimento: pos/neg/neutro) para cada dataset.
    """
    print("\n📈 Criando Q3 - Acusações fortalecidas ou enfraquecidas?...")
    
    conn = conectar_db()
    
    df = pd.read_sql_query('''
    SELECT dataset, AVG(sentiment) as sent_medio, COUNT(*) as total,
           SUM(CASE WHEN sentiment > 0 THEN 1 ELSE 0 END) as positivos,
           SUM(CASE WHEN sentiment < 0 THEN 1 ELSE 0 END) as negativos,
           SUM(CASE WHEN sentiment = 0 THEN 1 ELSE 0 END) as neutros
    FROM links
    WHERE role = 'participant' AND sentiment IS NOT NULL
    GROUP BY dataset
    ''', conn)
    
    df_comp = pd.read_sql_query('''
    SELECT CASE WHEN sentiment > 0 THEN 'Positivo' 
                WHEN sentiment < 0 THEN 'Negativo' ELSE 'Neutro' END as tipo,
           COUNT(*) as qtd
    FROM links
    WHERE role = 'participant' AND sentiment IS NOT NULL 
      AND dataset = 'JOURNALIST'
    GROUP BY tipo
    ''', conn)
    conn.close()
    
    # Labels com valores para PNG (legível em print)
    total_geral = df['total'].sum()
    df['label'] = df.apply(lambda r: f"{int(r['total'])} ({r['total']/total_geral*100:.0f}%)", axis=1)
    total_j = df_comp['qtd'].sum()
    df_comp['label'] = df_comp.apply(lambda r: f"{int(r['qtd'])} ({r['qtd']/total_j*100:.0f}%)", axis=1)
    
    # Seleção para hover (passar o mouse)
    sel_cov = alt.selection_point(fields=['dataset'], on='mouseover', empty='none')
    sel_sent = alt.selection_point(fields=['tipo'], on='mouseover', empty='none')
    
    # Paleta padronizada (mesma do Q1 e Q2)
    scale_dataset = alt.Scale(
        domain=['TROUT', 'FILAH', 'JOURNALIST'],
        range=['#93c5fd', '#c4b5fd', '#86efac'],
    )
    # Cores distintas do gráfico de datasets (evitar verde = JOURNALIST e Positivo)
    scale_sentimento = alt.Scale(
        domain=['Positivo', 'Neutro', 'Negativo'],
        range=['#22c55e', '#94a3b8', '#f87171'],  # verde, cinza, vermelho
    )
    
    # Pizza 1: cobertura por dataset (com valores nas fatias)
    base_cov = alt.Chart(df)
    pizza_cov = base_cov.mark_arc(
        innerRadius=0, outerRadius=120,
        stroke='white', strokeWidth=1
    ).encode(
        theta=alt.Theta('total:Q', stack=True),
        color=alt.Color('dataset:N', scale=scale_dataset, legend=alt.Legend(title='Dataset')),
        opacity=alt.condition(sel_cov, alt.value(1), alt.value(0.55)),
        strokeWidth=alt.condition(sel_cov, alt.value(3), alt.value(1)),
        tooltip=['dataset', alt.Tooltip('total:Q', title='Interações')]
    ).add_params(sel_cov)
    text_cov = base_cov.mark_text(radius=140, size=11, fontWeight=600).encode(
        theta=alt.Theta('total:Q', stack=True),
        text=alt.Text('label:N'),
        color=alt.value('#1e293b'),
    )
    
    # Pizza 2: sentimento JOURNALIST (com valores nas fatias)
    base_sent = alt.Chart(df_comp)
    pizza_sent = base_sent.mark_arc(
        innerRadius=0, outerRadius=120,
        stroke='white', strokeWidth=1
    ).encode(
        theta=alt.Theta('qtd:Q', stack=True),
        color=alt.Color('tipo:N', scale=scale_sentimento, legend=alt.Legend(title='Sentimento')),
        opacity=alt.condition(sel_sent, alt.value(1), alt.value(0.55)),
        strokeWidth=alt.condition(sel_sent, alt.value(3), alt.value(1)),
        tooltip=['tipo', alt.Tooltip('qtd:Q', title='Interações')]
    ).add_params(sel_sent)
    text_sent = base_sent.mark_text(radius=140, size=11, fontWeight=600).encode(
        theta=alt.Theta('qtd:Q', stack=True),
        text=alt.Text('label:N'),
        color=alt.value('#1e293b'),
    )
    
    # Texto de conclusão
    ref = df[df['dataset'] == 'JOURNALIST'].iloc[0]
    t_trout = df[df['dataset'] == 'TROUT']['total'].values
    t_filah = df[df['dataset'] == 'FILAH']['total'].values
    pct_trout = (t_trout[0] / ref['total'] * 100) if len(t_trout) > 0 else 0
    pct_filah = (t_filah[0] / ref['total'] * 100) if len(t_filah) > 0 else 0
    
    # Cada pizza com sua legenda separada (evita confusão de cores)
    # Tamanho maior para acomodar labels fora do gráfico (radius=140)
    chart_cov = (pizza_cov + text_cov).properties(
        width=340, height=340,
        title='Cobertura: volume por fonte'
    )
    chart_sent = (pizza_sent + text_sent).properties(
        width=340, height=340,
        title='JOURNALIST: positivos vs negativos'
    )
    
    final = (chart_cov | chart_sent).resolve_scale(color='independent').resolve_legend(color='independent').properties(
        title=alt.TitleParams(
            text='Acusações de TROUT — Fortalecidas ou enfraquecidas? Enfraquecidas.',
            subtitle=f'TROUT = {pct_trout:.0f}% e FILAH = {pct_filah:.0f}% do dataset completo.',
            fontSize=16,
            fontWeight=600,
            subtitleFontSize=12,
            subtitleColor='#64748b',
        ),
        padding=48,
    ).configure(
        padding={'left': 40, 'top': 20, 'right': 40, 'bottom': 20},
    ).configure_legend(
        labelFont='DM Sans',
        titleFont='DM Sans',
        labelLimit=100,
    )
    
    output_file = f'{OUTPUT_DIR}/q3_scatter_plot_comparativo.html'
    final.save(output_file)
    print(f"   ✅ Q3 salvo: {output_file}")

# ============================================================================
# QUESTÕES 5-8
# ============================================================================

def criar_estudo_caso_teddy_Q5():
    """Q5: Teddy Goldstein (acusado por TROUT) - como mudou com dataset completo"""
    print("\n📌 Criando Q5 - Estudo de caso Teddy...")
    conn = conectar_db()
    df = pd.read_sql_query('''
    SELECT dataset, sentiment FROM links
    WHERE target LIKE '%Teddy Goldstein%' AND role = 'participant' AND sentiment IS NOT NULL
    ''', conn)
    conn.close()
    scale_dataset = alt.Scale(
        domain=['TROUT', 'JOURNALIST'],
        range=[CORES_DATASET['TROUT'], CORES_DATASET['JOURNALIST']],
    )
    axis_config = alt.Axis(
        domain=True, domainColor='#e2e8f0', grid=True, gridColor='#e2e8f0',
        gridOpacity=0.9, tickSize=0, labelFont='DM Sans', labelFontSize=11,
        titleFont='DM Sans', titleFontSize=12,
    )
    
    df_tj = df[df['dataset'].isin(['TROUT', 'JOURNALIST'])]
    c1 = alt.Chart(df_tj).mark_bar(opacity=0.85, cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
        x=alt.X('sentiment:Q', bin=alt.Bin(step=0.25), title='Sentimento', axis=axis_config),
        y=alt.Y('count():Q', title='Quantidade', axis=axis_config),
        color=alt.Color('dataset:N', scale=scale_dataset),
        column=alt.Column('dataset:N', sort=['TROUT', 'JOURNALIST']),
    ).properties(width=200, height=240, title='Distribuição de sentimentos')
    
    df_agg = df.groupby('dataset').agg(sent_medio=('sentiment', 'mean')).reset_index()
    df_agg = df_agg[df_agg['dataset'].isin(['TROUT', 'JOURNALIST'])]
    c2 = alt.Chart(df_agg).mark_bar(size=48, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X('dataset:N', title='Dataset', sort=['TROUT', 'JOURNALIST'], axis=axis_config),
        y=alt.Y('sent_medio:Q', title='Sentimento médio', scale=alt.Scale(domain=[-1.1, 1.1]), axis=axis_config),
        color=alt.Color('dataset:N', scale=scale_dataset),
        tooltip=['dataset', alt.Tooltip('sent_medio:Q', format='.3f')],
    ).properties(width=280, height=240, title='Sentimento médio por dataset')
    
    final = (c1 | c2).properties(
        title=alt.TitleParams(
            text='Q5: Teddy Goldstein — Acusado por TROUT de ser pró-pesca',
            subtitle='TROUT vs JOURNALIST: mesmo volume (80 menções), mesma média. TROUT omitiu contexto, não dados.',
            fontSize=16, fontWeight=600, subtitleFontSize=12, subtitleColor='#64748b',
        ),
        padding=40,
    ).configure_axis(
        grid=True, gridColor='#e2e8f0', gridOpacity=0.8, domain=True, domainColor='#e2e8f0',
        tickSize=0, labelFont='DM Sans', labelFontSize=11, titleFont='DM Sans', titleFontSize=12,
    ).configure_view(strokeWidth=0)
    
    final.save(f'{OUTPUT_DIR}/q5_estudo_caso_teddy.html')
    print(f"   ✅ Q5 salvo")

def criar_evidencias_faltantes_Q6():
    """Q6: Evidências que TROUT omitiu (por indústria)"""
    print("\n🔍 Criando Q6 - Evidências faltantes TROUT...")
    conn = conectar_db()
    df = pd.read_sql_query('''
    SELECT l.dataset, li.industry, COUNT(*) as total
    FROM links l JOIN link_industries li ON l.id = li.link_id
    WHERE l.role = 'participant' AND l.sentiment IS NOT NULL
    GROUP BY l.dataset, li.industry
    ''', conn)
    conn.close()
    pivot = df.pivot(index='industry', columns='dataset', values='total').fillna(0)
    if 'TROUT' in pivot.columns and 'JOURNALIST' in pivot.columns:
        pivot['faltando'] = pivot['JOURNALIST'] - pivot['TROUT']
        pivot = pivot[pivot['JOURNALIST'] > 0].sort_values('faltando', ascending=False).head(10).reset_index()
        
        axis_config = alt.Axis(
            domain=True, domainColor='#e2e8f0', grid=True, gridColor='#e2e8f0',
            gridOpacity=0.9, tickSize=0, labelFont='DM Sans', labelFontSize=11,
            titleFont='DM Sans', titleFontSize=12,
        )
        
        max_val = pivot['faltando'].max()
        x_scale = alt.Scale(domain=[0, max_val * 1.15])  # margem para não cortar a barra
        
        chart = alt.Chart(pivot).mark_bar(
            size=28, cornerRadiusTopLeft=2, cornerRadiusTopRight=2
        ).encode(
            x=alt.X('faltando:Q', title='Interações em JOURNALIST ausentes em TROUT',
                    scale=x_scale, axis=axis_config),
            y=alt.Y('industry:N', title='Indústria', sort='-x', axis=axis_config),
            color=alt.value('#f87171'),
            tooltip=['industry', alt.Tooltip('faltando:Q', title='Omitidas pelo TROUT')],
        ).properties(
            width=520,
            height=340,
            title=alt.TitleParams(
                text='Q6: Evidências omitidas pelo TROUT',
                subtitle='Interações presentes no dataset completo (JOURNALIST) e ausentes no TROUT.',
                fontSize=16, fontWeight=600, subtitleFontSize=12, subtitleColor='#64748b',
            ),
            padding=40,
        ).configure_axis(
            grid=True, gridColor='#e2e8f0', gridOpacity=0.8, domain=True, domainColor='#e2e8f0',
            tickSize=0, labelFont='DM Sans', labelFontSize=11, titleFont='DM Sans', titleFontSize=12,
        ).configure_view(strokeWidth=0)
    else:
        chart = alt.Chart(pd.DataFrame()).mark_text(text='Dados insuficientes')
    chart.save(f'{OUTPUT_DIR}/q6_evidencias_faltantes_trout.html')
    print(f"   ✅ Q6 salvo")

def criar_impacto_vies_filah_Q7():
    """Q7: Membros mais impactados pelo viés do FILAH"""
    print("\n📊 Criando Q7 - Impacto viés FILAH...")
    conn = conectar_db()
    df = pd.read_sql_query('''
    SELECT REPLACE(REPLACE(REPLACE(target, 'JOURNALIST_', ''), 'TROUT_', ''), 'FILAH_', '') as pessoa,
           dataset, AVG(sentiment) as sent_medio
    FROM links WHERE role = 'participant' AND sentiment IS NOT NULL
    GROUP BY pessoa, dataset
    ''', conn)
    conn.close()
    df = df[df['pessoa'].isin(MEMBROS_COOTEFOO)]
    pivot = df.pivot(index='pessoa', columns='dataset', values='sent_medio').fillna(0)
    if 'FILAH' in pivot.columns and 'JOURNALIST' in pivot.columns:
        pivot['diferenca'] = abs(pivot['FILAH'] - pivot['JOURNALIST'])
        pivot = pivot.reset_index().sort_values('diferenca', ascending=False)
        
        axis_config = alt.Axis(
            domain=True, domainColor='#e2e8f0', grid=True, gridColor='#e2e8f0',
            gridOpacity=0.9, tickSize=0, labelFont='DM Sans', labelFontSize=11,
            titleFont='DM Sans', titleFontSize=12,
        )
        max_val = pivot['diferenca'].max()
        x_scale = alt.Scale(domain=[0, max_val * 1.15])
        
        chart = alt.Chart(pivot).mark_bar(
            size=28, cornerRadiusTopLeft=2, cornerRadiusTopRight=2
        ).encode(
            x=alt.X('diferenca:Q', title='|FILAH − JOURNALIST| (magnitude do viés)', scale=x_scale, axis=axis_config),
            y=alt.Y('pessoa:N', title='Membro', sort='-x', axis=axis_config),
            color=alt.value('#c4b5fd'),
            tooltip=['pessoa', alt.Tooltip('diferenca:Q', format='.3f', title='Diferença')],
        ).properties(
            width=520,
            height=340,
            title=alt.TitleParams(
                text='Q7: Membros mais impactados pelo viés do FILAH',
                subtitle='Quanto maior a barra, maior a distorção entre FILAH e o dataset completo.',
                fontSize=16, fontWeight=600, subtitleFontSize=12, subtitleColor='#64748b',
            ),
            padding=40,
        ).configure_axis(
            grid=True, gridColor='#e2e8f0', gridOpacity=0.8, domain=True, domainColor='#e2e8f0',
            tickSize=0, labelFont='DM Sans', labelFontSize=11, titleFont='DM Sans', titleFontSize=12,
        ).configure_view(strokeWidth=0)
    else:
        chart = alt.Chart(pd.DataFrame()).mark_text(text='Dados insuficientes')
    chart.save(f'{OUTPUT_DIR}/q7_impacto_vies_filah.html')
    print(f"   ✅ Q7 salvo")

def criar_ilustracao_vies_filah_Q8():
    """Q8: Ilustrar viés do FILAH vs dataset completo"""
    print("\n📉 Criando Q8 - Ilustração viés FILAH...")
    conn = conectar_db()
    df = pd.read_sql_query('''
    SELECT dataset, COUNT(*) as total, AVG(sentiment) as sent_medio
    FROM links WHERE role = 'participant' AND sentiment IS NOT NULL GROUP BY dataset
    ''', conn)
    conn.close()
    
    scale_dataset = alt.Scale(
        domain=['TROUT', 'FILAH', 'JOURNALIST'],
        range=[CORES_DATASET['TROUT'], CORES_DATASET['FILAH'], CORES_DATASET['JOURNALIST']],
    )
    axis_config = alt.Axis(
        domain=True, domainColor='#e2e8f0', grid=True, gridColor='#e2e8f0',
        gridOpacity=0.9, tickSize=0, labelFont='DM Sans', labelFontSize=11,
        titleFont='DM Sans', titleFontSize=12,
    )
    
    c1 = alt.Chart(df).mark_bar(size=48, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X('dataset:N', title='Dataset', sort=['TROUT', 'FILAH', 'JOURNALIST'], axis=axis_config),
        y=alt.Y('total:Q', title='Interações', axis=axis_config),
        color=alt.Color('dataset:N', scale=scale_dataset),
        tooltip=['dataset', alt.Tooltip('total:Q', format='.0f', title='Interações')],
    ).properties(width=280, height=280, title='Cobertura (volume por fonte)')
    
    c2 = alt.Chart(df).mark_bar(size=48, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X('dataset:N', title='Dataset', sort=['TROUT', 'FILAH', 'JOURNALIST'], axis=axis_config),
        y=alt.Y('sent_medio:Q', title='Sentimento médio', scale=alt.Scale(domain=[-1.1, 1.1]), axis=axis_config),
        color=alt.Color('dataset:N', scale=scale_dataset),
        tooltip=['dataset', alt.Tooltip('sent_medio:Q', format='.3f', title='Sentimento')],
    ).properties(width=280, height=280, title='Sentimento médio')
    
    final = (c1 | c2).properties(
        title=alt.TitleParams(
            text='Q8: Ilustração do viés FILAH no contexto do dataset completo',
            subtitle='FILAH e TROUT com menos dados e sentimento mais negativo que o JOURNALIST.',
            fontSize=16, fontWeight=600, subtitleFontSize=12, subtitleColor='#64748b',
        ),
        padding=40,
    ).configure_axis(
        grid=True, gridColor='#e2e8f0', gridOpacity=0.8, domain=True, domainColor='#e2e8f0',
        tickSize=0, labelFont='DM Sans', labelFontSize=11, titleFont='DM Sans', titleFontSize=12,
    ).configure_view(strokeWidth=0)
    
    final.save(f'{OUTPUT_DIR}/q8_ilustracao_vies_filah.html')
    print(f"   ✅ Q8 salvo")

# ============================================================================
# MAIN: Criar Dashboard Final Profissional
# ============================================================================

def main():
    """Função principal"""
    print("="*60)
    print("🎨 CRIANDO VISUALIZAÇÕES PROFISSIONAIS")
    print("   Para Knowledge Graphs - VAST Challenge 2025 MC2")
    print("="*60)
    print(f"\n📁 Salvando em: {OUTPUT_DIR}/")
    print("\n✅ CORREÇÃO: Apenas 6 MEMBROS da COOTEFOO (não organizações!)")
    print("   1. Seal (Chair)")
    print("   2. Ed Helpsford (Vice Chair)")
    print("   3. Teddy Goldstein (Treasurer)")
    print("   4. Simone Kat (Member)")
    print("   5. Tante Titan (Member)")
    print("   6. Carol Limpet (Member)")
    print("\n🎯 Criando visualizações adequadas para GRAFOS:")
    
    try:
        criar_painel_vies_Q1()
        criar_heatmap_matrix_Q2()
        criar_scatter_plot_Q3()
        criar_interface_selecao_pessoa_Q4()
        criar_estudo_caso_teddy_Q5()
        criar_evidencias_faltantes_Q6()
        criar_impacto_vies_filah_Q7()
        criar_ilustracao_vies_filah_Q8()
        
        print("\n" + "="*60)
        print("✅ VISUALIZAÇÕES CRIADAS! (8 questões)")
        print("="*60)
        print(f"\n📂 Arquivos em: {OUTPUT_DIR}/")
        print("\n📌 Aplicando wrapper profissional...")
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("aplicar_wrapper", os.path.join(os.path.dirname(os.path.abspath(__file__)), "aplicar_wrapper.py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.main()
        except Exception:
            print("   (Execute: python3 aplicar_wrapper.py)")
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
