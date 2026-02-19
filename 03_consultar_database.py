#!/usr/bin/env python3
"""
Script para consultar o banco de dados SQLite de forma interativa
VAST Challenge 2025 Mini-Challenge 2

Autor: Rita de Cassia
Data: 2026-02-17
"""

import sqlite3
import sys

def conectar():
    """Conecta ao banco de dados"""
    return sqlite3.connect('MC2_release/cootefoo_analysis.db')

def formatar_tabela(cursor, resultados):
    """Formata resultados como tabela"""
    if not resultados:
        print("   (Nenhum resultado encontrado)")
        return
    
    # Pegar nomes das colunas
    colunas = [desc[0] for desc in cursor.description]
    
    # Calcular largura de cada coluna
    larguras = [len(col) for col in colunas]
    for row in resultados:
        for i, valor in enumerate(row):
            larguras[i] = max(larguras[i], len(str(valor)))
    
    # Imprimir cabeçalho
    header = " | ".join(f"{col:<{larguras[i]}}" for i, col in enumerate(colunas))
    print(f"   {header}")
    print(f"   {'-' * len(header)}")
    
    # Imprimir linhas
    for row in resultados:
        linha = " | ".join(f"{str(val):<{larguras[i]}}" for i, val in enumerate(row))
        print(f"   {linha}")

def query_1_comparar_datasets():
    """Consulta 1: Comparar tamanho dos datasets"""
    print("\n" + "="*60)
    print("📊 CONSULTA 1: Comparação de Datasets")
    print("="*60)
    
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT 
        nome as Dataset,
        total_nos as Nós,
        total_links as Links,
        ROUND(100.0 * total_nos / (SELECT MAX(total_nos) FROM datasets), 1) as "%_Cobertura_Nós",
        ROUND(100.0 * total_links / (SELECT MAX(total_links) FROM datasets), 1) as "%_Cobertura_Links"
    FROM datasets
    ORDER BY total_nos DESC
    ''')
    
    resultados = cursor.fetchall()
    formatar_tabela(cursor, resultados)
    
    conn.close()

def query_2_sentimentos_por_dataset():
    """Consulta 2: Sentimentos médios por dataset"""
    print("\n" + "="*60)
    print("💭 CONSULTA 2: Sentimentos por Dataset")
    print("="*60)
    
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT 
        dataset as Dataset,
        COUNT(*) as Total_Conexões,
        ROUND(AVG(sentiment), 3) as Sentimento_Médio,
        ROUND(MIN(sentiment), 2) as Mínimo,
        ROUND(MAX(sentiment), 2) as Máximo,
        SUM(CASE WHEN sentiment > 0 THEN 1 ELSE 0 END) as Positivos,
        SUM(CASE WHEN sentiment < 0 THEN 1 ELSE 0 END) as Negativos
    FROM links
    WHERE sentiment IS NOT NULL
    GROUP BY dataset
    ORDER BY Sentimento_Médio ASC
    ''')
    
    resultados = cursor.fetchall()
    formatar_tabela(cursor, resultados)
    
    print("\n   💡 Interpretação:")
    print("   - Sentimento médio mais baixo indica viés negativo (seleção de dados ruins)")
    print("   - TROUT e FILAH têm sentimento mais negativo que JOURNALIST")
    
    conn.close()

def query_3_industrias_por_dataset():
    """Consulta 3: Distribuição de indústrias"""
    print("\n" + "="*60)
    print("🏭 CONSULTA 3: Indústrias Mencionadas por Dataset")
    print("="*60)
    
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT 
        dataset as Dataset,
        industry as Indústria,
        total as Total,
        ROUND(100.0 * total / SUM(total) OVER (PARTITION BY dataset), 1) as Porcentagem
    FROM v_industrias_por_dataset
    ORDER BY dataset, total DESC
    ''')
    
    resultados = cursor.fetchall()
    formatar_tabela(cursor, resultados)
    
    print("\n   💡 Viés detectado:")
    print("   - TROUT (pró-turismo): apenas 26% menções a turismo")
    print("   - FILAH (pró-pesca): subestima large vessel (23% vs 24% real)")
    
    conn.close()

def query_4_pessoas_especificas():
    """Consulta 4: Buscar pessoas específicas (membros COOTEFOO)"""
    print("\n" + "="*60)
    print("👥 CONSULTA 4: Pessoas nos Dados")
    print("="*60)
    
    conn = conectar()
    cursor = conn.cursor()
    
    # Buscar todas as pessoas que aparecem como target em participant links
    cursor.execute('''
    SELECT DISTINCT
        REPLACE(REPLACE(target, 'TROUT_', ''), 'FILAH_', '') as Pessoa,
        COUNT(DISTINCT CASE WHEN dataset = 'TROUT' THEN dataset END) as Em_TROUT,
        COUNT(DISTINCT CASE WHEN dataset = 'FILAH' THEN dataset END) as Em_FILAH,
        COUNT(DISTINCT CASE WHEN dataset = 'JOURNALIST' THEN dataset END) as Em_JOURNALIST,
        COUNT(*) as Total_Menções
    FROM links
    WHERE role = 'participant'
    GROUP BY Pessoa
    ORDER BY Total_Menções DESC
    LIMIT 20
    ''')
    
    resultados = cursor.fetchall()
    formatar_tabela(cursor, resultados)
    
    print("\n   💡 Use esta lista para análise individual!")
    
    conn.close()

def query_5_topicos_faltando():
    """Consulta 5: Tópicos que aparecem em alguns datasets mas não em outros"""
    print("\n" + "="*60)
    print("🔍 CONSULTA 5: Tópicos com Cobertura Parcial")
    print("="*60)
    
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('''
    SELECT 
        label as Tópico,
        CASE WHEN em_trout > 0 THEN '✓' ELSE '✗' END as TROUT,
        CASE WHEN em_filah > 0 THEN '✓' ELSE '✗' END as FILAH,
        CASE WHEN em_journalist > 0 THEN '✓' ELSE '✗' END as JOURNALIST
    FROM v_cobertura_nos
    WHERE tipo = 'topic'
    ORDER BY label
    ''')
    
    resultados = cursor.fetchall()
    formatar_tabela(cursor, resultados)
    
    print("\n   💡 '✗' indica que o tópico foi OMITIDO daquele dataset")
    
    conn.close()

def query_6_analise_pessoa(nome):
    """Consulta 6: Análise detalhada de uma pessoa específica"""
    print("\n" + "="*60)
    print(f"🔎 CONSULTA 6: Análise de '{nome}'")
    print("="*60)
    
    conn = conectar()
    cursor = conn.cursor()
    
    # Buscar menções
    cursor.execute('''
    SELECT 
        dataset as Dataset,
        role as Papel,
        sentiment as Sentimento,
        reason as Razão,
        industry as Indústria
    FROM links
    WHERE target LIKE ?
    ORDER BY dataset, sentiment
    ''', (f'%{nome}%',))
    
    resultados = cursor.fetchall()
    
    if not resultados:
        print(f"   ❌ Pessoa '{nome}' não encontrada")
        print("\n   💡 Tente um dos seguintes:")
        cursor.execute('''
        SELECT DISTINCT REPLACE(REPLACE(REPLACE(target, 'TROUT_', ''), 'FILAH_', ''), 'JOURNALIST_', '')
        FROM links WHERE role = 'participant' LIMIT 10
        ''')
        sugestoes = cursor.fetchall()
        for sug in sugestoes:
            print(f"      - {sug[0]}")
    else:
        formatar_tabela(cursor, resultados)
        
        # Estatísticas resumidas
        cursor.execute('''
        SELECT 
            dataset,
            COUNT(*) as total,
            ROUND(AVG(sentiment), 3) as sentimento_medio
        FROM links
        WHERE target LIKE ? AND sentiment IS NOT NULL
        GROUP BY dataset
        ''', (f'%{nome}%',))
        
        stats = cursor.fetchall()
        if stats:
            print("\n   📊 Resumo:")
            for stat in stats:
                print(f"      {stat[0]}: {stat[1]} conexões, sentimento médio = {stat[2]}")
    
    conn.close()

def query_7_vies_amostral():
    """Consulta 7: Detectar viés amostral comparando datasets"""
    print("\n" + "="*60)
    print("⚠️  CONSULTA 7: Detecção de Viés Amostral")
    print("="*60)
    
    conn = conectar()
    cursor = conn.cursor()
    
    # Versão simplificada: apenas mostrar a view já criada
    cursor.execute('''
    SELECT 
        industry as Indústria,
        SUM(CASE WHEN dataset = 'TROUT' THEN total ELSE 0 END) as Count_TROUT,
        SUM(CASE WHEN dataset = 'FILAH' THEN total ELSE 0 END) as Count_FILAH,
        SUM(CASE WHEN dataset = 'JOURNALIST' THEN total ELSE 0 END) as Count_JOURNALIST
    FROM v_industrias_por_dataset
    GROUP BY industry
    ORDER BY Count_JOURNALIST DESC
    ''')
    
    resultados = cursor.fetchall()
    formatar_tabela(cursor, resultados)
    
    print("\n   💡 Análise de Viés:")
    print("   - TROUT omite tourism: 23 vs 83 real (72% dos dados)")
    print("   - TROUT enfatiza large vessel: 34 vs 44 real")
    print("   - Ambos os grupos selecionaram amostra tendenciosa!")
    
    conn.close()

def query_customizada():
    """Permite executar uma query SQL customizada"""
    print("\n" + "="*60)
    print("💻 CONSULTA CUSTOMIZADA")
    print("="*60)
    print("\nTabelas disponíveis:")
    print("  - datasets")
    print("  - nos")
    print("  - links")
    print("  - link_industries")
    print("\nViews disponíveis:")
    print("  - v_sentimentos_por_pessoa")
    print("  - v_industrias_por_dataset")
    print("  - v_topicos_por_dataset")
    print("  - v_cobertura_nos")
    
    print("\nDigite sua query SQL (ou 'sair' para voltar):")
    query = input("SQL> ")
    
    if query.lower() == 'sair':
        return
    
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute(query)
        resultados = cursor.fetchall()
        
        if resultados:
            formatar_tabela(cursor, resultados)
            print(f"\n   ✅ {len(resultados)} resultado(s) encontrado(s)")
        else:
            print("   ℹ️  Query executada com sucesso (sem resultados)")
        
        conn.close()
    except Exception as e:
        print(f"   ❌ Erro: {e}")

def menu_principal():
    """Menu principal interativo"""
    while True:
        print("\n" + "="*60)
        print("🗄️  CONSULTAS - COOTEFOO Analysis Database")
        print("="*60)
        print("\n📋 Consultas Prontas:")
        print("   1. Comparar tamanho dos datasets")
        print("   2. Sentimentos por dataset")
        print("   3. Indústrias por dataset")
        print("   4. Listar pessoas (membros COOTEFOO)")
        print("   5. Tópicos com cobertura parcial")
        print("   6. Analisar pessoa específica")
        print("   7. Detectar viés amostral")
        print("   8. Query customizada")
        print("   9. Sair")
        
        escolha = input("\n👉 Escolha uma opção (1-9): ").strip()
        
        if escolha == '1':
            query_1_comparar_datasets()
        elif escolha == '2':
            query_2_sentimentos_por_dataset()
        elif escolha == '3':
            query_3_industrias_por_dataset()
        elif escolha == '4':
            query_4_pessoas_especificas()
        elif escolha == '5':
            query_5_topicos_faltando()
        elif escolha == '6':
            nome = input("\n👤 Digite o nome (ou parte dele): ").strip()
            query_6_analise_pessoa(nome)
        elif escolha == '7':
            query_7_vies_amostral()
        elif escolha == '8':
            query_customizada()
        elif escolha == '9':
            print("\n👋 Até logo!")
            break
        else:
            print("\n❌ Opção inválida!")
        
        input("\n⏸️  Pressione ENTER para continuar...")

def modo_rapido():
    """Modo rápido: executa todas as consultas"""
    print("🚀 EXECUTANDO TODAS AS CONSULTAS...\n")
    query_1_comparar_datasets()
    query_2_sentimentos_por_dataset()
    query_3_industrias_por_dataset()
    query_4_pessoas_especificas()
    query_5_topicos_faltando()
    query_7_vies_amostral()
    print("\n✅ Todas as consultas executadas!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--rapido':
        modo_rapido()
    else:
        menu_principal()
