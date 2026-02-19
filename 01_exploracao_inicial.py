#!/usr/bin/env python3
"""
Script de Exploração Inicial - VAST Challenge 2025 Mini-Challenge 2
Análise dos datasets TROUT, FILAH e Journalist

Autor: Rita de Cassia
Data: 2026-02-17
"""

import json
from collections import Counter, defaultdict

def load_data(filename):
    """Carrega um arquivo JSON"""
    with open(filename, 'r', encoding='utf-8') as f:
        return json.load(f)

def analyze_dataset(data, dataset_name):
    """Analisa a estrutura básica de um dataset"""
    print(f"\n{'='*60}")
    print(f"📊 ANÁLISE: {dataset_name}")
    print(f"{'='*60}")
    
    nodes = data['nodes']
    links = data['links']
    
    print(f"\n📈 ESTATÍSTICAS GERAIS:")
    print(f"   - Total de nós: {len(nodes)}")
    print(f"   - Total de links: {len(links)}")
    
    # Contar tipos de nós
    node_types = Counter()
    for node in nodes:
        if 'type' in node:
            node_types[node['type']] += 1
    
    print(f"\n🔍 TIPOS DE NÓS:")
    for node_type, count in node_types.most_common():
        print(f"   - {node_type}: {count}")
    
    # Contar tipos de links/roles
    link_roles = Counter()
    for link in links:
        if 'role' in link:
            link_roles[link['role']] += 1
    
    print(f"\n🔗 TIPOS DE CONEXÕES:")
    for role, count in link_roles.most_common():
        print(f"   - {role}: {count}")
    
    # Identificar pessoas (membros da COOTEFOO)
    pessoas = []
    for node in nodes:
        # Pessoas podem ter diferentes identificadores
        if node.get('type') == 'person':
            pessoas.append(node.get('label') or node.get('name') or node.get('id'))
        elif 'type' not in node and ('name' in node or 'label' in node):
            # Alguns nós de pessoas podem não ter type explícito
            name = node.get('label') or node.get('name') or node.get('id')
            if name and not any(x in str(name).lower() for x in ['meeting', 'plan', 'topic']):
                pessoas.append(name)
    
    pessoas = list(set(pessoas))  # remover duplicatas
    
    if pessoas:
        print(f"\n👥 PESSOAS IDENTIFICADAS ({len(pessoas)}):")
        for pessoa in sorted(pessoas)[:10]:  # mostrar primeiras 10
            print(f"   - {pessoa}")
        if len(pessoas) > 10:
            print(f"   ... e mais {len(pessoas) - 10} pessoas")
    
    # Identificar tópicos
    topicos = []
    for node in nodes:
        if node.get('type') == 'topic':
            topicos.append({
                'short': node.get('short_topic', ''),
                'long': node.get('long_topic', '')
            })
    
    if topicos:
        print(f"\n📋 TÓPICOS DISCUTIDOS ({len(topicos)}):")
        for topico in topicos[:5]:  # mostrar primeiros 5
            print(f"   - {topico['short']}: {topico['long']}")
        if len(topicos) > 5:
            print(f"   ... e mais {len(topicos) - 5} tópicos")
    
    # Analisar sentimentos (se existir)
    sentiments = []
    industries = []
    for link in links:
        if 'sentiment' in link and link['sentiment'] is not None:
            sentiments.append(link['sentiment'])
        if 'industry' in link and link['industry'] is not None:
            if isinstance(link['industry'], list):
                industries.extend(link['industry'])
            else:
                industries.append(link['industry'])
    
    if sentiments:
        avg_sentiment = sum(sentiments) / len(sentiments)
        print(f"\n💭 ANÁLISE DE SENTIMENTO:")
        print(f"   - Total de conexões com sentimento: {len(sentiments)}")
        print(f"   - Sentimento médio: {avg_sentiment:.3f}")
        print(f"   - Sentimento mínimo: {min(sentiments):.3f}")
        print(f"   - Sentimento máximo: {max(sentiments):.3f}")
    
    if industries:
        industry_count = Counter(industries)
        print(f"\n🏭 INDÚSTRIAS MENCIONADAS:")
        for industry, count in industry_count.most_common():
            print(f"   - {industry}: {count} menções")
    
    return {
        'nodes': len(nodes),
        'links': len(links),
        'node_types': dict(node_types),
        'link_roles': dict(link_roles),
        'pessoas': pessoas,
        'topicos': topicos,
        'sentiments': sentiments,
        'industries': industries
    }

def compare_datasets(trout_stats, filah_stats, journalist_stats):
    """Compara os três datasets"""
    print(f"\n{'='*60}")
    print(f"🔬 COMPARAÇÃO ENTRE DATASETS")
    print(f"{'='*60}")
    
    print(f"\n📊 TAMANHO DOS DATASETS:")
    print(f"   TROUT:      {trout_stats['nodes']:4d} nós, {trout_stats['links']:4d} links")
    print(f"   FILAH:      {filah_stats['nodes']:4d} nós, {filah_stats['links']:4d} links")
    print(f"   JOURNALIST: {journalist_stats['nodes']:4d} nós, {journalist_stats['links']:4d} links")
    
    # Comparar pessoas
    trout_pessoas = set(trout_stats['pessoas'])
    filah_pessoas = set(filah_stats['pessoas'])
    journalist_pessoas = set(journalist_stats['pessoas'])
    
    print(f"\n👥 PESSOAS:")
    print(f"   TROUT:      {len(trout_pessoas)} pessoas")
    print(f"   FILAH:      {len(filah_pessoas)} pessoas")
    print(f"   JOURNALIST: {len(journalist_pessoas)} pessoas")
    
    only_trout = trout_pessoas - filah_pessoas - journalist_pessoas
    only_filah = filah_pessoas - trout_pessoas - journalist_pessoas
    only_journalist = journalist_pessoas - trout_pessoas - filah_pessoas
    
    if only_trout:
        print(f"\n   Apenas em TROUT: {list(only_trout)[:3]}")
    if only_filah:
        print(f"   Apenas em FILAH: {list(only_filah)[:3]}")
    if only_journalist:
        print(f"   Apenas em JOURNALIST: {list(only_journalist)[:3]}")
    
    # Comparar indústrias
    if trout_stats['industries'] and filah_stats['industries']:
        trout_industries = Counter(trout_stats['industries'])
        filah_industries = Counter(filah_stats['industries'])
        journalist_industries = Counter(journalist_stats['industries'])
        
        print(f"\n🏭 VIÉS POR INDÚSTRIA:")
        print(f"   TROUT:")
        for ind, count in trout_industries.most_common():
            pct = (count / len(trout_stats['industries']) * 100)
            print(f"      - {ind}: {count} ({pct:.1f}%)")
        
        print(f"   FILAH:")
        for ind, count in filah_industries.most_common():
            pct = (count / len(filah_stats['industries']) * 100)
            print(f"      - {ind}: {count} ({pct:.1f}%)")
        
        print(f"   JOURNALIST:")
        for ind, count in journalist_industries.most_common():
            pct = (count / len(journalist_stats['industries']) * 100)
            print(f"      - {ind}: {count} ({pct:.1f}%)")
    
    # Comparar sentimentos médios
    if trout_stats['sentiments'] and filah_stats['sentiments']:
        trout_avg = sum(trout_stats['sentiments']) / len(trout_stats['sentiments'])
        filah_avg = sum(filah_stats['sentiments']) / len(filah_stats['sentiments'])
        journalist_avg = sum(journalist_stats['sentiments']) / len(journalist_stats['sentiments'])
        
        print(f"\n💭 SENTIMENTO MÉDIO:")
        print(f"   TROUT:      {trout_avg:.3f}")
        print(f"   FILAH:      {filah_avg:.3f}")
        print(f"   JOURNALIST: {journalist_avg:.3f}")
        
        print(f"\n⚠️  POSSÍVEL VIÉS DETECTADO:")
        if abs(trout_avg - journalist_avg) > 0.1:
            print(f"   - TROUT tem sentimento {'mais positivo' if trout_avg > journalist_avg else 'mais negativo'} que o dataset completo")
        if abs(filah_avg - journalist_avg) > 0.1:
            print(f"   - FILAH tem sentimento {'mais positivo' if filah_avg > journalist_avg else 'mais negativo'} que o dataset completo")

def main():
    """Função principal"""
    print("🚀 INICIANDO ANÁLISE EXPLORATÓRIA...")
    print("📁 Carregando datasets...")
    
    # Carregar dados
    trout = load_data('MC2_release/TROUT.json')
    filah = load_data('MC2_release/FILAH.json')
    journalist = load_data('MC2_release/journalist.json')
    
    # Analisar cada dataset
    trout_stats = analyze_dataset(trout, "TROUT (Pró-Turismo)")
    filah_stats = analyze_dataset(filah, "FILAH (Pró-Pesca)")
    journalist_stats = analyze_dataset(journalist, "JOURNALIST (Completo)")
    
    # Comparar datasets
    compare_datasets(trout_stats, filah_stats, journalist_stats)
    
    print(f"\n{'='*60}")
    print("✅ ANÁLISE CONCLUÍDA!")
    print(f"{'='*60}")
    print("\n💡 PRÓXIMOS PASSOS:")
    print("   1. Execute: python 02_visualizacao_basica.py")
    print("   2. Analise os gráficos gerados")
    print("   3. Identifique padrões de viés")

if __name__ == "__main__":
    main()
