#!/usr/bin/env python3
"""
Script para converter os dados JSON em banco SQLite
VAST Challenge 2025 Mini-Challenge 2

Autor: Rita de Cassia
Data: 2026-02-17
"""

import json
import sqlite3
from datetime import datetime

def criar_database():
    """Cria o banco de dados SQLite"""
    print("🗄️  Criando banco de dados SQLite...")
    
    # Conectar ao banco (cria se não existir)
    conn = sqlite3.connect('MC2_release/cootefoo_analysis.db')
    cursor = conn.cursor()
    
    # Criar tabelas
    print("📋 Criando tabelas...")
    
    # Tabela de datasets
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS datasets (
        id INTEGER PRIMARY KEY,
        nome TEXT UNIQUE NOT NULL,
        descricao TEXT,
        total_nos INTEGER,
        total_links INTEGER,
        data_criacao TEXT
    )
    ''')
    
    # Tabela de nós
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS nos (
        id TEXT PRIMARY KEY,
        dataset TEXT NOT NULL,
        tipo TEXT,
        label TEXT,
        nome TEXT,
        latitude REAL,
        longitude REAL,
        zona TEXT,
        zona_detalhe TEXT,
        short_topic TEXT,
        long_topic TEXT,
        short_title TEXT,
        long_title TEXT,
        plan_type TEXT,
        date TEXT,
        data_json TEXT,
        FOREIGN KEY (dataset) REFERENCES datasets(nome)
    )
    ''')
    
    # Tabela de links/conexões
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset TEXT NOT NULL,
        source TEXT NOT NULL,
        target TEXT NOT NULL,
        role TEXT,
        sentiment REAL,
        reason TEXT,
        industry TEXT,
        status TEXT,
        key_id INTEGER,
        FOREIGN KEY (dataset) REFERENCES datasets(nome)
    )
    ''')
    
    # Tabela de indústrias (normalizada)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS link_industries (
        link_id INTEGER,
        industry TEXT,
        FOREIGN KEY (link_id) REFERENCES links(id)
    )
    ''')
    
    # Tabela de análise de pessoas (membros COOTEFOO)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS membros_cootefoo (
        nome TEXT PRIMARY KEY,
        aparece_trout INTEGER DEFAULT 0,
        aparece_filah INTEGER DEFAULT 0,
        aparece_journalist INTEGER DEFAULT 0,
        sentimento_medio_trout REAL,
        sentimento_medio_filah REAL,
        sentimento_medio_journalist REAL,
        total_conexoes_trout INTEGER DEFAULT 0,
        total_conexoes_filah INTEGER DEFAULT 0,
        total_conexoes_journalist INTEGER DEFAULT 0
    )
    ''')
    
    # Criar índices para consultas rápidas
    print("🔍 Criando índices...")
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_nos_dataset ON nos(dataset)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_nos_tipo ON nos(tipo)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_links_dataset ON links(dataset)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_links_source ON links(source)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_links_target ON links(target)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_links_role ON links(role)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_links_sentiment ON links(sentiment)')
    
    conn.commit()
    return conn, cursor

def inserir_dataset_info(cursor, nome, descricao, total_nos, total_links):
    """Insere informações sobre o dataset"""
    cursor.execute('''
    INSERT OR REPLACE INTO datasets (nome, descricao, total_nos, total_links, data_criacao)
    VALUES (?, ?, ?, ?, ?)
    ''', (nome, descricao, total_nos, total_links, datetime.now().isoformat()))

def inserir_nos(cursor, nodes, dataset_name):
    """Insere nós no banco"""
    print(f"   Inserindo {len(nodes)} nós do dataset {dataset_name}...")
    
    for node in nodes:
        node_id = node.get('id', '')
        # Se não tem id, tentar usar label ou name
        if not node_id:
            node_id = node.get('label') or node.get('name', '')
        
        # Criar um ID único combinando dataset + id
        unique_id = f"{dataset_name}_{node_id}"
        
        cursor.execute('''
        INSERT OR IGNORE INTO nos (
            id, dataset, tipo, label, nome, latitude, longitude,
            zona, zona_detalhe, short_topic, long_topic,
            short_title, long_title, plan_type, date, data_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            unique_id,
            dataset_name,
            node.get('type'),
            node.get('label'),
            node.get('name'),
            node.get('lat'),
            node.get('lon'),
            node.get('zone'),
            node.get('zone_detail'),
            node.get('short_topic'),
            node.get('long_topic'),
            node.get('short_title'),
            node.get('long_title'),
            node.get('plan_type'),
            node.get('date'),
            json.dumps(node)
        ))

def inserir_links(cursor, links, dataset_name):
    """Insere links no banco"""
    print(f"   Inserindo {len(links)} links do dataset {dataset_name}...")
    
    for link in links:
        # Inserir link principal
        cursor.execute('''
        INSERT INTO links (
            dataset, source, target, role, sentiment, reason,
            industry, status, key_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            dataset_name,
            f"{dataset_name}_{link.get('source', '')}",
            f"{dataset_name}_{link.get('target', '')}",
            link.get('role'),
            link.get('sentiment'),
            link.get('reason'),
            None if not link.get('industry') else (
                json.dumps(link['industry']) if isinstance(link['industry'], list) 
                else link['industry']
            ),
            link.get('status'),
            link.get('key')
        ))
        
        # Se tem indústrias, inserir na tabela normalizada
        link_id = cursor.lastrowid
        industries = link.get('industry', [])
        if industries:
            if isinstance(industries, list):
                for industry in industries:
                    cursor.execute('''
                    INSERT INTO link_industries (link_id, industry)
                    VALUES (?, ?)
                    ''', (link_id, industry))
            else:
                cursor.execute('''
                INSERT INTO link_industries (link_id, industry)
                VALUES (?, ?)
                ''', (link_id, industries))

def processar_dataset(conn, cursor, filename, dataset_name, descricao):
    """Processa um dataset JSON completo"""
    print(f"\n📦 Processando {dataset_name}...")
    
    # Carregar JSON
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    nodes = data.get('nodes', [])
    links = data.get('links', [])
    
    # Inserir info do dataset
    inserir_dataset_info(cursor, dataset_name, descricao, len(nodes), len(links))
    
    # Inserir nós e links
    inserir_nos(cursor, nodes, dataset_name)
    inserir_links(cursor, links, dataset_name)
    
    conn.commit()
    print(f"✅ {dataset_name} processado com sucesso!")

def criar_views_uteis(cursor):
    """Cria views úteis para análise"""
    print("\n📊 Criando views de análise...")
    
    # View: Sentimento por pessoa e dataset
    cursor.execute('''
    CREATE VIEW IF NOT EXISTS v_sentimentos_por_pessoa AS
    SELECT 
        dataset,
        target as pessoa,
        COUNT(*) as total_conexoes,
        AVG(sentiment) as sentimento_medio,
        MIN(sentiment) as sentimento_min,
        MAX(sentiment) as sentimento_max,
        SUM(CASE WHEN sentiment > 0 THEN 1 ELSE 0 END) as positivos,
        SUM(CASE WHEN sentiment < 0 THEN 1 ELSE 0 END) as negativos,
        SUM(CASE WHEN sentiment = 0 THEN 1 ELSE 0 END) as neutros
    FROM links
    WHERE sentiment IS NOT NULL AND role = 'participant'
    GROUP BY dataset, target
    ''')
    
    # View: Contagem de indústrias por dataset
    cursor.execute('''
    CREATE VIEW IF NOT EXISTS v_industrias_por_dataset AS
    SELECT 
        l.dataset,
        li.industry,
        COUNT(*) as total
    FROM links l
    JOIN link_industries li ON l.id = li.link_id
    GROUP BY l.dataset, li.industry
    ORDER BY l.dataset, total DESC
    ''')
    
    # View: Tópicos por dataset
    cursor.execute('''
    CREATE VIEW IF NOT EXISTS v_topicos_por_dataset AS
    SELECT 
        dataset,
        tipo,
        short_topic,
        long_topic,
        COUNT(*) as ocorrencias
    FROM nos
    WHERE tipo = 'topic'
    GROUP BY dataset, short_topic
    ''')
    
    # View: Comparação de cobertura entre datasets
    cursor.execute('''
    CREATE VIEW IF NOT EXISTS v_cobertura_nos AS
    SELECT 
        label,
        tipo,
        SUM(CASE WHEN dataset = 'TROUT' THEN 1 ELSE 0 END) as em_trout,
        SUM(CASE WHEN dataset = 'FILAH' THEN 1 ELSE 0 END) as em_filah,
        SUM(CASE WHEN dataset = 'JOURNALIST' THEN 1 ELSE 0 END) as em_journalist
    FROM nos
    WHERE label IS NOT NULL
    GROUP BY label, tipo
    ''')
    
    print("✅ Views criadas!")

def adicionar_road_map(conn, cursor):
    """Adiciona dados do road_map.json ao banco"""
    print("\n🗺️  Adicionando dados geográficos (road_map.json)...")
    
    # Verificar se já existe
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='mapa_pontos'")
    if cursor.fetchone():
        print("   ℹ️  Tabela mapa_pontos já existe. Pulando...")
        return
    
    # Criar tabela
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS mapa_pontos (
        id INTEGER PRIMARY KEY,
        zona TEXT,
        cidade TEXT,
        longitude REAL,
        latitude REAL
    )
    ''')
    
    # Criar índices
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_mapa_zona ON mapa_pontos(zona)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_mapa_cidade ON mapa_pontos(cidade)')
    
    # Carregar road_map.json
    try:
        with open('MC2_release/road_map.json', 'r') as f:
            road_data = json.load(f)
    except FileNotFoundError:
        print("   ⚠️  road_map.json não encontrado. Pulando dados geográficos...")
        return
    
    nodes = road_data.get('nodes', [])
    print(f"   📦 {len(nodes):,} pontos encontrados no mapa")
    
    # Inserir em batches (com validação de tipos)
    batch_size = 1000
    inserted = 0
    
    for i in range(0, len(nodes), batch_size):
        batch = nodes[i:i+batch_size]
        values = []
        
        for node in batch:
            node_id = node.get('id')
            # Converter ID para int se possível
            if node_id is not None:
                try:
                    node_id = int(node_id)
                    lat = node.get('latitude')
                    lon = node.get('longitude')
                    
                    # Validar que lat/lon são números
                    if lat is not None:
                        lat = float(lat)
                    if lon is not None:
                        lon = float(lon)
                    
                    values.append((
                        node_id,
                        node.get('zone'),
                        node.get('city_name'),
                        lon,
                        lat
                    ))
                except (ValueError, TypeError):
                    # Pular nós com IDs inválidos
                    continue
        
        if values:
            cursor.executemany('''
            INSERT OR IGNORE INTO mapa_pontos (id, zona, cidade, longitude, latitude)
            VALUES (?, ?, ?, ?, ?)
            ''', values)
        
        inserted += len(batch)
        if inserted % 10000 == 0:
            print(f"   💾 {inserted:,}/{len(nodes):,} pontos processados...")
    
    conn.commit()
    
    # Estatísticas
    cursor.execute('SELECT COUNT(*) FROM mapa_pontos')
    total = cursor.fetchone()[0]
    print(f"   ✅ {total:,} pontos geográficos adicionados!")
    
    cursor.execute('SELECT zona, COUNT(*) FROM mapa_pontos WHERE zona IS NOT NULL GROUP BY zona ORDER BY COUNT(*) DESC')
    print(f"\n   📊 Distribuição por zona:")
    for zona, count in cursor.fetchall():
        print(f"      {zona}: {count:,} pontos")

def gerar_relatorio_inicial(cursor):
    """Gera um relatório inicial do banco"""
    print("\n" + "="*60)
    print("📊 RELATÓRIO DO BANCO DE DADOS")
    print("="*60)
    
    # Datasets
    cursor.execute('SELECT nome, total_nos, total_links FROM datasets ORDER BY nome')
    print("\n📚 DATASETS:")
    for row in cursor.fetchall():
        print(f"   {row[0]}: {row[1]} nós, {row[2]} links")
    
    # Total de registros
    cursor.execute('SELECT COUNT(*) FROM nos')
    total_nos = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM links')
    total_links = cursor.fetchone()[0]
    
    print(f"\n📈 TOTAL NO BANCO:")
    print(f"   Nós: {total_nos:,}")
    print(f"   Links: {total_links:,}")
    
    # Verificar se mapa existe
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='mapa_pontos'")
    if cursor.fetchone():
        cursor.execute('SELECT COUNT(*) FROM mapa_pontos')
        total_mapa = cursor.fetchone()[0]
        print(f"   Pontos do mapa: {total_mapa:,}")
    
    # Indústrias por dataset
    cursor.execute('SELECT * FROM v_industrias_por_dataset')
    print(f"\n🏭 INDÚSTRIAS POR DATASET:")
    current_dataset = None
    for row in cursor.fetchall():
        if row[0] != current_dataset:
            current_dataset = row[0]
            print(f"   {current_dataset}:")
        print(f"      - {row[1]}: {row[2]}")
    
    # Sentimentos
    cursor.execute('''
    SELECT dataset, 
           COUNT(*) as total,
           AVG(sentiment) as media,
           MIN(sentiment) as min,
           MAX(sentiment) as max
    FROM links 
    WHERE sentiment IS NOT NULL
    GROUP BY dataset
    ORDER BY dataset
    ''')
    print(f"\n💭 SENTIMENTOS:")
    for row in cursor.fetchall():
        print(f"   {row[0]}: média={row[2]:.3f}, min={row[3]:.1f}, max={row[4]:.1f} (n={row[1]})")

def main():
    """Função principal"""
    print("="*60)
    print("🚀 CRIANDO BANCO DE DADOS SQLite")
    print("="*60)
    
    # Criar banco e tabelas
    conn, cursor = criar_database()
    
    try:
        # Processar cada dataset
        processar_dataset(
            conn, cursor,
            'MC2_release/TROUT.json',
            'TROUT',
            'Dataset do grupo TROUT (pró-turismo)'
        )
        
        processar_dataset(
            conn, cursor,
            'MC2_release/FILAH.json',
            'FILAH',
            'Dataset do grupo FILAH (pró-pesca)'
        )
        
        processar_dataset(
            conn, cursor,
            'MC2_release/journalist.json',
            'JOURNALIST',
            'Dataset completo da jornalista Edwina Moray'
        )
        
        # Criar views úteis
        criar_views_uteis(cursor)
        
        # Adicionar dados do mapa (road_map.json)
        adicionar_road_map(conn, cursor)
        
        # Gerar relatório
        gerar_relatorio_inicial(cursor)
        
        print("\n" + "="*60)
        print("✅ BANCO CRIADO COM SUCESSO!")
        print("="*60)
        print(f"\n📁 Arquivo: MC2_release/cootefoo_analysis.db")
        print(f"💾 Tamanho: ", end='')
        
        # Commit final
        conn.commit()
        
        # Mostrar exemplos de queries
        print("\n\n💡 EXEMPLOS DE QUERIES SQL:")
        print("\n1️⃣  Ver todos os datasets:")
        print("   SELECT * FROM datasets;")
        
        print("\n2️⃣  Comparar sentimentos entre datasets:")
        print("   SELECT * FROM v_sentimentos_por_pessoa;")
        
        print("\n3️⃣  Ver indústrias mais mencionadas:")
        print("   SELECT * FROM v_industrias_por_dataset;")
        
        print("\n4️⃣  Buscar pessoa específica:")
        print("   SELECT * FROM links WHERE target LIKE '%Goldstein%';")
        
        print("\n5️⃣  Tópicos que aparecem em um dataset mas não em outro:")
        print("   SELECT * FROM v_cobertura_nos WHERE em_trout = 1 AND em_journalist = 0;")
        
        print("\n📘 Para explorar o banco, use:")
        print("   sqlite3 MC2_release/cootefoo_analysis.db")
        print("   ou")
        print("   python 03_consultar_database.py")
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
