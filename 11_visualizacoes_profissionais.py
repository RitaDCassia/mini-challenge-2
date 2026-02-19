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
import json
import networkx as nx
from pyvis.network import Network
import altair as alt
import os

OUTPUT_DIR = "visualizacoes_finais"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Configurar Altair
alt.data_transformers.disable_max_rows()

# OS 6 MEMBROS REAIS DA COOTEFOO (não incluir organizações!)
MEMBROS_COOTEFOO = [
    'Seal',           # Committee Chair
    'Ed Helpsford',   # Vice Chair
    'Teddy Goldstein',# Treasurer
    'Simone Kat',     # Member
    'Tante Titan',    # Member
    'Carol Limpet'    # Member
]

CORES_DATASET = {
    'TROUT': '#FF6B6B',
    'FILAH': '#4ECDC4',
    'JOURNALIST': '#95E1D3'
}

def conectar_db():
    """Conecta ao banco"""
    return sqlite3.connect('MC2_release/cootefoo_analysis.db')

# ============================================================================
# QUESTÃO 1: Network Graph Comparativo - Viés nos Datasets
# ============================================================================

def criar_network_graph_Q1():
    """
    QUESTÃO 1: Network graph mostrando conexões entre membros e tópicos
    Compara os 3 datasets lado a lado
    """
    print("\n🔗 Criando NETWORK GRAPH - Questão 1...")
    
    conn = conectar_db()
    
    # Carregar dados dos 3 datasets
    df = pd.read_sql_query('''
    SELECT 
        l.dataset,
        REPLACE(REPLACE(REPLACE(l.target, 'JOURNALIST_', ''), 'TROUT_', ''), 'FILAH_', '') as pessoa,
        n.short_topic as topico,
        l.sentiment,
        li.industry
    FROM links l
    LEFT JOIN nos n ON l.source LIKE '%' || n.short_topic || '%' AND n.dataset = l.dataset
    LEFT JOIN link_industries li ON l.id = li.link_id
    WHERE l.role = 'participant' 
      AND l.sentiment IS NOT NULL
      AND n.tipo = 'topic'
    ''', conn)
    
    conn.close()
    
    # Filtrar apenas membros reais
    df = df[df['pessoa'].isin(MEMBROS_COOTEFOO)]
    
    # Criar 3 network graphs (um por dataset)
    for dataset_name in ['TROUT', 'FILAH', 'JOURNALIST']:
        df_dataset = df[df['dataset'] == dataset_name]
        
        if len(df_dataset) == 0:
            continue
        
        # Criar grafo com NetworkX
        G = nx.Graph()
        
        # Adicionar nós de pessoas
        for pessoa in df_dataset['pessoa'].unique():
            G.add_node(pessoa, 
                      node_type='person',
                      title=pessoa,
                      color='#e74c3c' if pessoa in ['Teddy Goldstein'] else '#3498db',
                      size=30)
        
        # Adicionar nós de tópicos
        for topico in df_dataset['topico'].dropna().unique():
            G.add_node(topico,
                      node_type='topic',
                      title=topico,
                      color='#f39c12',
                      size=20,
                      shape='square')
        
        # Adicionar arestas (conexões)
        for _, row in df_dataset.iterrows():
            if pd.notna(row['topico']):
                # Cor da aresta baseada em sentimento
                sent = row['sentiment']
                if sent > 0.5:
                    color = '#27ae60'  # Verde (positivo)
                elif sent < -0.5:
                    color = '#e74c3c'  # Vermelho (negativo)
                else:
                    color = '#95a5a6'  # Cinza (neutro)
                
                width = abs(sent) * 3 + 1
                
                G.add_edge(row['pessoa'], row['topico'],
                          weight=abs(sent),
                          color=color,
                          width=width,
                          title=f"Sentiment: {sent:.2f}")
        
        # Criar visualização interativa com PyVis
        net = Network(height='600px', width='100%', bgcolor='#ffffff', font_color='black')
        net.from_nx(G)
        
        # Configurações de física para melhor layout
        net.set_options('''
        {
          "physics": {
            "forceAtlas2Based": {
              "gravitationalConstant": -50,
              "centralGravity": 0.01,
              "springLength": 150,
              "springConstant": 0.08
            },
            "maxVelocity": 50,
            "solver": "forceAtlas2Based",
            "timestep": 0.35,
            "stabilization": {"iterations": 150}
          }
        }
        ''')
        
        # Salvar
        output_file = f'{OUTPUT_DIR}/network_graph_{dataset_name.lower()}.html'
        net.save_graph(output_file)
        
        print(f"   ✅ Network graph {dataset_name}: {len(G.nodes())} nós, {len(G.edges())} arestas")
    
    print(f"   📊 3 network graphs criados (compare visualmente!)")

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
    
    # Criar heatmap com Altair
    heatmap = alt.Chart(df).mark_rect().encode(
        x=alt.X('topico:N', title='Tópico', axis=alt.Axis(labelAngle=-45)),
        y=alt.Y('pessoa:N', title='Membro da COOTEFOO'),
        color=alt.Color('sent_medio:Q', 
                       title='Sentimento',
                       scale=alt.Scale(scheme='redyellowgreen', domain=[-1, 1])),
        tooltip=['pessoa', 'topico', alt.Tooltip('sent_medio:Q', format='.2f')]
    ).properties(
        width=800,
        height=400,
        title='Questão 2: Como Cada Membro se Posiciona em Cada Tópico (Heatmap)'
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
    base = alt.Chart(df).add_selection(selection).transform_filter(selection)
    
    # Gráfico 1: Distribuição de sentimentos (Violin plot simulado com density)
    c1 = base.mark_point(filled=True, size=60).encode(
        x=alt.X('dataset:N', title='Dataset'),
        y=alt.Y('sentiment:Q', title='Sentimento', scale=alt.Scale(domain=[-1, 1])),
        color=alt.Color('dataset:N', 
                       scale=alt.Scale(domain=list(CORES_DATASET.keys()),
                                     range=list(CORES_DATASET.values())),
                       legend=None),
        tooltip=['pessoa', 'dataset', alt.Tooltip('sentiment:Q', format='.2f'), 'reason']
    ).properties(width=250, height=300, title='Distribuição de Sentimentos')
    
    # Gráfico 2: Contagem
    c2 = base.mark_bar().encode(
        x=alt.X('dataset:N', title='Dataset'),
        y=alt.Y('count():Q', title='Número de Menções'),
        color=alt.Color('dataset:N',
                       scale=alt.Scale(domain=list(CORES_DATASET.keys()),
                                     range=list(CORES_DATASET.values())),
                       legend=None),
        tooltip=['dataset', 'count()']
    ).properties(width=250, height=300, title='Total de Menções')
    
    # Gráfico 3: Sentimento médio
    c3 = base.mark_bar().encode(
        x=alt.X('dataset:N', title='Dataset'),
        y=alt.Y('mean(sentiment):Q', title='Sentimento Médio',
               scale=alt.Scale(domain=[-1, 1])),
        color=alt.Color('dataset:N',
                       scale=alt.Scale(domain=list(CORES_DATASET.keys()),
                                     range=list(CORES_DATASET.values())),
                       legend=None),
        tooltip=['dataset', alt.Tooltip('mean(sentiment):Q', format='.3f')]
    ).properties(width=250, height=300, title='Sentimento Médio')
    
    final = (c1 | c2 | c3).properties(
        title=alt.TitleParams(
            text='Questão 4: Análise Individual por Membro - USE O DROPDOWN!',
            fontSize=16,
            fontWeight='bold'
        )
    )
    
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
    
    # Seleção para hover (passar o mouse)
    sel_cov = alt.selection_point(fields=['dataset'], on='mouseover', empty='none')
    sel_sent = alt.selection_point(fields=['tipo'], on='mouseover', empty='none')
    
    # Pizza 1: interativa - destaque no hover (opacidade + borda grossa)
    pizza_cov = alt.Chart(df).mark_arc(
        innerRadius=0, outerRadius=120,
        stroke='white', strokeWidth=1
    ).encode(
        theta=alt.Theta('total:Q', stack=True),
        color=alt.Color('dataset:N', scale=alt.Scale(
            domain=['TROUT', 'FILAH', 'JOURNALIST'],
            range=['#e74c3c', '#3498db', '#27ae60'])),
        opacity=alt.condition(sel_cov, alt.value(1), alt.value(0.55)),
        strokeWidth=alt.condition(sel_cov, alt.value(3), alt.value(1)),
        tooltip=['dataset', alt.Tooltip('total:Q', title='Interações')]
    ).add_params(sel_cov).properties(
        width=260, height=260,
        title='Cobertura: volume por fonte (passe o mouse!)'
    )
    
    # Pizza 2: interativa
    pizza_sent = alt.Chart(df_comp).mark_arc(
        innerRadius=0, outerRadius=120,
        stroke='white', strokeWidth=1
    ).encode(
        theta=alt.Theta('qtd:Q', stack=True),
        color=alt.Color('tipo:N', scale=alt.Scale(
            domain=['Positivo', 'Neutro', 'Negativo'],
            range=['#27ae60', '#95a5a6', '#e74c3c'])),
        opacity=alt.condition(sel_sent, alt.value(1), alt.value(0.55)),
        strokeWidth=alt.condition(sel_sent, alt.value(3), alt.value(1)),
        tooltip=['tipo', alt.Tooltip('qtd:Q', title='Interações')]
    ).add_params(sel_sent).properties(
        width=260, height=260,
        title='JOURNALIST: positivos vs negativos (passe o mouse!)'
    )
    
    # Texto de conclusão
    ref = df[df['dataset'] == 'JOURNALIST'].iloc[0]
    t_trout = df[df['dataset'] == 'TROUT']['total'].values
    t_filah = df[df['dataset'] == 'FILAH']['total'].values
    pct_trout = (t_trout[0] / ref['total'] * 100) if len(t_trout) > 0 else 0
    pct_filah = (t_filah[0] / ref['total'] * 100) if len(t_filah) > 0 else 0
    
    final = (pizza_cov | pizza_sent).properties(
        title=alt.TitleParams(
            text='Questão 3: Acusações ENFRAQUECIDAS — TROUT e FILAH têm menos dados',
            subtitle=f'TROUT = {pct_trout:.0f}% e FILAH = {pct_filah:.0f}% do dataset completo. Pizza esquerda: volume por fonte.',
            fontSize=14
        )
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
    df_tj = df[df['dataset'].isin(['TROUT', 'JOURNALIST'])]
    c1 = alt.Chart(df_tj).mark_bar(opacity=0.8).encode(
        x=alt.X('sentiment:Q', bin=alt.Bin(step=0.25)), y='count():Q',
        color='dataset:N', column='dataset:N'
    ).properties(width=180, height=220, title='Teddy: TROUT vs JOURNALIST')
    df_agg = df.groupby('dataset').agg(sent_medio=('sentiment', 'mean')).reset_index()
    c2 = alt.Chart(df_agg).mark_bar().encode(
        x='dataset:N', y=alt.Y('sent_medio:Q', scale=alt.Scale(domain=[-1, 1])),
        color='dataset:N'
    ).properties(width=250, height=220, title='Sentimento médio')
    final = (c1 | c2).properties(title='Q5: Teddy Goldstein (acusado por TROUT)')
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
        chart = alt.Chart(pivot).mark_bar().encode(
            x='faltando:Q', y=alt.Y('industry:N', sort='-x'), color=alt.value('#e74c3c')
        ).properties(width=450, height=280, title='Q6: Interações em JOURNALIST ausentes em TROUT')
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
    pivot = df.pivot(index='pessoa', columns='dataset', values='sent_medio')
    if 'FILAH' in pivot.columns and 'JOURNALIST' in pivot.columns:
        pivot['diferenca'] = abs(pivot['FILAH'] - pivot['JOURNALIST'])
        pivot = pivot.reset_index().sort_values('diferenca', ascending=False)
        chart = alt.Chart(pivot).mark_bar().encode(
            x='diferenca:Q', y=alt.Y('pessoa:N', sort='-x'), color='diferenca:Q'
        ).properties(width=450, height=280, title='Q7: Membros mais impactados pelo viés FILAH')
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
    c1 = alt.Chart(df).mark_bar().encode(
        x='dataset:N', y='total:Q', color='dataset:N'
    ).properties(width=220, height=220, title='Cobertura')
    c2 = alt.Chart(df).mark_bar().encode(
        x='dataset:N', y=alt.Y('sent_medio:Q', scale=alt.Scale(domain=[-1, 1])), color='dataset:N'
    ).properties(width=220, height=220, title='Sentimento médio')
    (c1 | c2).properties(title='Q8: Viés FILAH vs dataset completo').save(
        f'{OUTPUT_DIR}/q8_ilustracao_vies_filah.html')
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
        criar_network_graph_Q1()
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
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
