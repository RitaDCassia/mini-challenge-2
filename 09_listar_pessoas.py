#!/usr/bin/env python3
"""
Script para listar todas as pessoas (membros da COOTEFOO) no banco

Autor: Rita de Cassia
Data: 2026-02-18
"""

import sqlite3

def listar_pessoas():
    """Lista todas as pessoas do banco"""
    print("="*60)
    print("👥 MEMBROS DA COOTEFOO NO BANCO DE DADOS")
    print("="*60)
    
    conn = sqlite3.connect('MC2_release/cootefoo_analysis.db')
    cursor = conn.cursor()
    
    # Query para extrair nomes únicos
    cursor.execute('''
    SELECT DISTINCT
        REPLACE(REPLACE(REPLACE(target, 'JOURNALIST_', ''), 'TROUT_', ''), 'FILAH_', '') as nome_pessoa,
        COUNT(DISTINCT CASE WHEN dataset = 'TROUT' THEN dataset END) as em_trout,
        COUNT(DISTINCT CASE WHEN dataset = 'FILAH' THEN dataset END) as em_filah,
        COUNT(DISTINCT CASE WHEN dataset = 'JOURNALIST' THEN dataset END) as em_journalist,
        COUNT(*) as total_mencoes,
        AVG(sentiment) as sentimento_medio
    FROM links
    WHERE role = 'participant'
    GROUP BY nome_pessoa
    ORDER BY total_mencoes DESC
    ''')
    
    pessoas = cursor.fetchall()
    
    print(f"\n📊 TOTAL: {len(pessoas)} pessoas identificadas\n")
    print(f"{'Nº':<4} {'Nome':<35} {'TROUT':<7} {'FILAH':<7} {'JOURN.':<7} {'Total':<7} {'Sent.Médio':<12}")
    print("="*90)
    
    for idx, (nome, trout, filah, journalist, total, sent) in enumerate(pessoas, 1):
        trout_mark = '✓' if trout > 0 else '✗'
        filah_mark = '✓' if filah > 0 else '✗'
        journalist_mark = '✓' if journalist > 0 else '✗'
        sent_str = f"{sent:.3f}" if sent is not None else "N/A"
        
        print(f"{idx:<4} {nome[:33]:<35} {trout_mark:<7} {filah_mark:<7} {journalist_mark:<7} {total:<7} {sent_str:<12}")
    
    conn.close()
    
    print("\n" + "="*60)
    print("💡 LEGENDA:")
    print("   ✓ = Aparece no dataset")
    print("   ✗ = Não aparece no dataset")
    print("="*60)

def buscar_pessoa_especifica():
    """Busca detalhes de uma pessoa específica"""
    print("\n" + "="*60)
    print("🔍 BUSCAR PESSOA ESPECÍFICA")
    print("="*60)
    
    nome = input("\n👤 Digite o nome (ou parte dele): ").strip()
    
    if not nome:
        print("❌ Nome vazio!")
        return
    
    conn = sqlite3.connect('MC2_release/cootefoo_analysis.db')
    cursor = conn.cursor()
    
    # Buscar
    cursor.execute('''
    SELECT dataset, sentiment, reason, industry
    FROM links
    WHERE target LIKE ? AND sentiment IS NOT NULL
    ORDER BY dataset, sentiment
    ''', (f'%{nome}%',))
    
    resultados = cursor.fetchall()
    
    if not resultados:
        print(f"\n❌ Nenhuma pessoa encontrada com '{nome}'")
        
        # Sugerir nomes similares
        cursor.execute('''
        SELECT DISTINCT REPLACE(REPLACE(REPLACE(target, 'JOURNALIST_', ''), 'TROUT_', ''), 'FILAH_', '')
        FROM links WHERE role = 'participant' LIMIT 20
        ''')
        sugestoes = [r[0] for r in cursor.fetchall()]
        print("\n💡 Pessoas disponíveis:")
        for sug in sugestoes:
            print(f"   • {sug}")
    else:
        print(f"\n✅ Encontrado: {len(resultados)} registros\n")
        
        # Estatísticas
        cursor.execute('''
        SELECT 
            dataset,
            COUNT(*) as total,
            AVG(sentiment) as sent_medio,
            MIN(sentiment) as sent_min,
            MAX(sentiment) as sent_max
        FROM links
        WHERE target LIKE ? AND sentiment IS NOT NULL
        GROUP BY dataset
        ''', (f'%{nome}%',))
        
        stats = cursor.fetchall()
        
        print(f"{'Dataset':<12} {'Total':<8} {'Média':<10} {'Min':<8} {'Max':<8}")
        print("-"*50)
        for dataset, total, media, minimo, maximo in stats:
            print(f"{dataset:<12} {total:<8} {media:<10.3f} {minimo:<8.1f} {maximo:<8.1f}")
        
        print("\n📝 DETALHES DAS INTERAÇÕES:\n")
        print(f"{'Dataset':<12} {'Sent.':<7} {'Razão'[:50]}")
        print("-"*70)
        for dataset, sent, reason, industry in resultados[:10]:
            reason_short = (reason[:45] + '...') if reason and len(reason) > 45 else (reason or 'N/A')
            print(f"{dataset:<12} {sent:<7.1f} {reason_short}")
    
    conn.close()

def main():
    """Menu principal"""
    while True:
        print("\n" + "="*60)
        print("👥 GERENCIADOR DE PESSOAS - COOTEFOO")
        print("="*60)
        print("\n1. Listar todas as pessoas")
        print("2. Buscar pessoa específica")
        print("3. Sair")
        
        escolha = input("\n👉 Escolha (1-3): ").strip()
        
        if escolha == '1':
            listar_pessoas()
        elif escolha == '2':
            buscar_pessoa_especifica()
        elif escolha == '3':
            print("\n👋 Até logo!")
            break
        else:
            print("\n❌ Opção inválida!")
        
        input("\n⏸️  Pressione ENTER para continuar...")

if __name__ == "__main__":
    main()
