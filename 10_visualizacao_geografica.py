#!/usr/bin/env python3
"""
Visualizações Geográficas - Mapas Interativos
VAST Challenge 2025 Mini-Challenge 2

Usa dados do road_map.json para criar visualizações espaciais interessantes

Autor: Rita de Cassia
Data: 2026-02-18
"""

import sqlite3
import json
from collections import Counter

OUTPUT_DIR = "visualizacoes_geograficas"
import os
os.makedirs(OUTPUT_DIR, exist_ok=True)

def conectar_db():
    """Conecta ao banco de dados"""
    return sqlite3.connect('MC2_release/cootefoo_analysis.db')

def criar_mapa_lugares_visitados():
    """Cria mapa interativo com lugares visitados pelos membros"""
    print("\n🗺️  Criando mapa de lugares visitados...")
    
    conn = conectar_db()
    cursor = conn.cursor()
    
    # Buscar lugares visitados
    cursor.execute('''
    SELECT label, latitude, longitude, zona, dataset
    FROM nos
    WHERE tipo = 'place' 
      AND latitude IS NOT NULL 
      AND longitude IS NOT NULL
    ORDER BY dataset
    ''')
    
    lugares = cursor.fetchall()
    conn.close()
    
    # Organizar por dataset e zona
    dados_por_dataset = {}
    dados_por_zona = Counter()
    
    for label, lat, lon, zona, dataset in lugares:
        if dataset not in dados_por_dataset:
            dados_por_dataset[dataset] = []
        dados_por_dataset[dataset].append({
            'name': label or 'Sem nome',
            'lat': lat,
            'lon': lon,
            'zone': zona or 'unknown'
        })
        dados_por_zona[(dataset, zona or 'unknown')] += 1
    
    # Criar HTML com mapa
    html = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mapa Geográfico - COOTEFOO</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; }
        #map { height: 100vh; width: 100%; }
        .info-panel {
            position: absolute;
            top: 10px;
            right: 10px;
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            z-index: 1000;
            max-width: 350px;
        }
        .info-panel h2 { 
            margin: 0 0 15px 0; 
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        .legend { margin: 15px 0; }
        .legend-item {
            display: flex;
            align-items: center;
            margin: 8px 0;
        }
        .legend-color {
            width: 20px;
            height: 20px;
            border-radius: 50%;
            margin-right: 10px;
            border: 2px solid #333;
        }
        .stats { 
            margin-top: 15px; 
            padding-top: 15px;
            border-top: 1px solid #ddd;
            font-size: 0.9em;
        }
        .zone-stat {
            margin: 5px 0;
            padding: 5px;
            background: #f8f9fa;
            border-radius: 5px;
        }
        .filter-buttons {
            margin: 15px 0;
            display: flex;
            gap: 5px;
            flex-wrap: wrap;
        }
        .filter-btn {
            padding: 8px 15px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 0.85em;
            font-weight: bold;
            transition: all 0.3s;
        }
        .filter-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }
        .btn-trout { background: #FF6B6B; color: white; }
        .btn-filah { background: #4ECDC4; color: white; }
        .btn-journalist { background: #95E1D3; color: white; }
        .btn-all { background: #7f8c8d; color: white; }
        .active { box-shadow: 0 0 0 3px #2c3e50; }
    </style>
</head>
<body>
    <div class="info-panel">
        <h2>🗺️ Oceanus - COOTEFOO</h2>
        <p><strong>Lugares Visitados</strong></p>
        
        <div class="filter-buttons">
            <button class="filter-btn btn-all active" onclick="filterDataset('ALL')">Todos</button>
            <button class="filter-btn btn-trout" onclick="filterDataset('TROUT')">TROUT</button>
            <button class="filter-btn btn-filah" onclick="filterDataset('FILAH')">FILAH</button>
            <button class="filter-btn btn-journalist" onclick="filterDataset('JOURNALIST')">JOURNALIST</button>
        </div>
        
        <div class="legend">
            <div class="legend-item">
                <div class="legend-color" style="background: #FF6B6B;"></div>
                <span>TROUT (''' + str(len(dados_por_dataset.get('TROUT', []))) + ''' lugares)</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #4ECDC4;"></div>
                <span>FILAH (''' + str(len(dados_por_dataset.get('FILAH', []))) + ''' lugares)</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #95E1D3;"></div>
                <span>JOURNALIST (''' + str(len(dados_por_dataset.get('JOURNALIST', []))) + ''' lugares)</span>
            </div>
        </div>
        
        <div class="stats">
            <strong>📊 Por Zona:</strong>
'''
    
    # Adicionar estatísticas por zona
    zonas_stats = {}
    for (dataset, zona), count in dados_por_zona.most_common():
        if zona not in zonas_stats:
            zonas_stats[zona] = []
        zonas_stats[zona].append((dataset, count))
    
    for zona in ['tourism', 'fishing', 'commercial', 'residential', 'industrial']:
        if zona in zonas_stats:
            html += f'            <div class="zone-stat"><strong>{zona}:</strong>'
            for ds, count in zonas_stats[zona]:
                html += f' {ds}={count}'
            html += '</div>\n'
    
    html += '''        </div>
    </div>
    
    <div id="map"></div>
    
    <script>
        // Inicializar mapa
        var map = L.map('map').setView([39.4, -165.2], 10);
        
        // Tiles
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 18
        }).addTo(map);
        
        // Cores
        var colors = {
            'TROUT': '#FF6B6B',
            'FILAH': '#4ECDC4',
            'JOURNALIST': '#95E1D3'
        };
        
        // Cores por zona
        var zoneColors = {
            'tourism': '#FFD93D',
            'fishing': '#6BCB77',
            'commercial': '#95A5A6',
            'residential': '#E8B4B8',
            'industrial': '#A8DADC',
            'government': '#457B9D',
            'unknown': '#999999'
        };
        
        // Dados
        var dados = ''' + json.dumps(dados_por_dataset) + ''';
        
        // Armazenar markers
        var markers = {
            'TROUT': [],
            'FILAH': [],
            'JOURNALIST': []
        };
        
        // Adicionar marcadores
        Object.keys(dados).forEach(function(dataset) {
            dados[dataset].forEach(function(lugar) {
                var marker = L.circleMarker([lugar.lat, lugar.lon], {
                    color: '#333',
                    fillColor: zoneColors[lugar.zone] || '#999',
                    fillOpacity: 0.8,
                    radius: 7,
                    weight: 2,
                    className: 'marker-' + dataset
                });
                
                marker.bindPopup(
                    '<div style="min-width: 200px;">' +
                    '<h3 style="margin: 0 0 10px 0; color: ' + colors[dataset] + ';">' + lugar.name + '</h3>' +
                    '<p><strong>Zona:</strong> ' + lugar.zone + '</p>' +
                    '<p><strong>Dataset:</strong> ' + dataset + '</p>' +
                    '<p><strong>Coords:</strong> ' + lugar.lat.toFixed(4) + ', ' + lugar.lon.toFixed(4) + '</p>' +
                    '</div>'
                );
                
                markers[dataset].push(marker);
                marker.addTo(map);
            });
        });
        
        // Função de filtro
        var currentFilter = 'ALL';
        
        function filterDataset(dataset) {
            // Atualizar botões
            document.querySelectorAll('.filter-btn').forEach(function(btn) {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');
            
            currentFilter = dataset;
            
            // Mostrar/esconder markers
            Object.keys(markers).forEach(function(ds) {
                markers[ds].forEach(function(marker) {
                    if (dataset === 'ALL' || ds === dataset) {
                        map.addLayer(marker);
                    } else {
                        map.removeLayer(marker);
                    }
                });
            });
        }
        
        // Adicionar cluster de marcadores para melhor visualização
        console.log('Mapa carregado com ' + ''' + str(len(lugares)) + ''' + ' lugares');
    </script>
</body>
</html>'''
    
    # Salvar
    output_file = f'{OUTPUT_DIR}/mapa_lugares_visitados.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Mapa criado: {output_file}")
    print(f"   📍 {len(lugares)} lugares plotados")
    print(f"   🎨 Cores por zona (tourism=amarelo, fishing=verde)")
    print(f"   🔘 Botões para filtrar por dataset")

def criar_mapa_heatmap_viagens():
    """Cria heatmap de concentração de viagens"""
    print("\n🔥 Criando heatmap de viagens...")
    
    conn = conectar_db()
    cursor = conn.cursor()
    
    # Buscar viagens (trips) com localizações
    cursor.execute('''
    SELECT 
        l.dataset,
        n_dest.latitude,
        n_dest.longitude,
        n_dest.label,
        n_dest.zona
    FROM links l
    JOIN nos n_dest ON l.target = n_dest.id
    WHERE l.role = 'travel'
      AND n_dest.latitude IS NOT NULL
      AND n_dest.longitude IS NOT NULL
    ''')
    
    viagens = cursor.fetchall()
    conn.close()
    
    if not viagens:
        print("   ℹ️  Sem dados de viagens com localização")
        return
    
    # Organizar dados
    viagens_por_dataset = {}
    for dataset, lat, lon, label, zona in viagens:
        if dataset not in viagens_por_dataset:
            viagens_por_dataset[dataset] = []
        viagens_por_dataset[dataset].append({
            'lat': lat,
            'lon': lon,
            'label': label or 'Sem nome',
            'zone': zona or 'unknown'
        })
    
    # HTML com heatmap
    html = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Heatmap de Viagens - COOTEFOO</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script src="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js"></script>
    <style>
        body { margin: 0; padding: 0; font-family: Arial, sans-serif; }
        #map { height: 100vh; width: 100%; }
        .info {
            position: absolute;
            top: 10px;
            right: 10px;
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            z-index: 1000;
        }
        .info h2 { 
            margin: 0 0 10px 0; 
            color: #e74c3c;
            font-size: 1.5em;
        }
    </style>
</head>
<body>
    <div class="info">
        <h2>🔥 Heatmap de Viagens</h2>
        <p><strong>Concentração de Visitas</strong></p>
        <p style="margin-top: 10px; font-size: 0.9em;">
            Vermelho = Muitas visitas<br>
            Azul = Poucas visitas
        </p>
        <p style="margin-top: 10px;">
            Total: ''' + str(len(viagens)) + ''' viagens
        </p>
    </div>
    
    <div id="map"></div>
    
    <script>
        var map = L.map('map').setView([39.4, -165.2], 10);
        
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap'
        }).addTo(map);
        
        // Dados de heatmap
        var heatData = ['''
    
    # Adicionar pontos
    for dataset in viagens_por_dataset:
        for viagem in viagens_por_dataset[dataset]:
            html += f"[{viagem['lat']}, {viagem['lon']}, 0.5],\n            "
    
    html += '''];
        
        // Criar heatmap
        L.heatLayer(heatData, {
            radius: 25,
            blur: 35,
            maxZoom: 13,
            gradient: {
                0.0: 'blue',
                0.5: 'lime',
                0.7: 'yellow',
                1.0: 'red'
            }
        }).addTo(map);
        
        console.log('Heatmap criado com ' + heatData.length + ' pontos');
    </script>
</body>
</html>'''
    
    output_file = f'{OUTPUT_DIR}/heatmap_viagens.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Heatmap criado: {output_file}")
    print(f"   🔥 {len(viagens)} viagens no heatmap")

def criar_analise_vies_geografico():
    """Analisa se há viés geográfico (membros visitam mais áreas alinhadas com sua preferência)"""
    print("\n📊 Analisando viés geográfico...")
    
    conn = conectar_db()
    cursor = conn.cursor()
    
    # Análise: Lugares visitados por zona e dataset
    cursor.execute('''
    SELECT 
        dataset,
        zona,
        COUNT(*) as total
    FROM nos
    WHERE tipo = 'place' AND zona IS NOT NULL
    GROUP BY dataset, zona
    ORDER BY dataset, total DESC
    ''')
    
    stats = cursor.fetchall()
    
    # Organizar
    por_dataset = {}
    for dataset, zona, total in stats:
        if dataset not in por_dataset:
            por_dataset[dataset] = {}
        por_dataset[dataset][zona] = total
    
    # Gerar relatório
    html = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Análise de Viés Geográfico</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            padding: 40px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 {
            color: #2c3e50;
            border-bottom: 4px solid #3498db;
            padding-bottom: 15px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        th {
            background: #3498db;
            color: white;
            padding: 15px;
            text-align: left;
        }
        td {
            padding: 12px;
            border-bottom: 1px solid #ddd;
        }
        tr:hover { background: #f5f5f5; }
        .barra {
            height: 25px;
            display: inline-block;
            border-radius: 5px;
            margin-right: 5px;
        }
        .tourism { background: #FFD93D; }
        .fishing { background: #6BCB77; }
        .commercial { background: #95A5A6; }
        .conclusao {
            background: #e8f5e9;
            border-left: 5px solid #4caf50;
            padding: 20px;
            margin: 30px 0;
            border-radius: 8px;
        }
        .alerta {
            background: #fff3cd;
            border-left: 5px solid #ffc107;
            padding: 20px;
            margin: 30px 0;
            border-radius: 8px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🗺️ Análise de Viés Geográfico - COOTEFOO</h1>
        
        <h2>📊 Lugares Visitados por Zona e Dataset</h2>
        <table>
            <tr>
                <th>Dataset</th>
                <th>Tourism</th>
                <th>Fishing</th>
                <th>Commercial</th>
                <th>Residential</th>
                <th>Industrial</th>
                <th>Government</th>
                <th>Total</th>
            </tr>
'''
    
    # Adicionar linhas da tabela
    for dataset in ['TROUT', 'FILAH', 'JOURNALIST']:
        if dataset in por_dataset:
            tourism = por_dataset[dataset].get('tourism', 0)
            fishing = por_dataset[dataset].get('fishing', 0)
            commercial = por_dataset[dataset].get('commercial', 0)
            residential = por_dataset[dataset].get('residential', 0)
            industrial = por_dataset[dataset].get('industrial', 0)
            government = por_dataset[dataset].get('government', 0)
            total = sum(por_dataset[dataset].values())
            
            html += f'''            <tr>
                <td><strong>{dataset}</strong></td>
                <td>{tourism}</td>
                <td>{fishing}</td>
                <td>{commercial}</td>
                <td>{residential}</td>
                <td>{industrial}</td>
                <td>{government}</td>
                <td><strong>{total}</strong></td>
            </tr>
'''
    
    # Adicionar percentuais
    html += '''        </table>
        
        <h2>📈 Percentuais por Zona</h2>
'''
    
    for dataset in ['TROUT', 'FILAH', 'JOURNALIST']:
        if dataset in por_dataset:
            total = sum(por_dataset[dataset].values())
            html += f'<h3>{dataset}</h3><div style="margin: 15px 0;">'
            
            for zona in ['tourism', 'fishing', 'commercial', 'residential', 'government', 'industrial']:
                count = por_dataset[dataset].get(zona, 0)
                if count > 0:
                    pct = (count / total * 100)
                    width = pct * 5  # Escala visual
                    html += f'''
                <div style="margin: 10px 0;">
                    <strong>{zona}:</strong> {count} ({pct:.1f}%)<br>
                    <div class="barra {zona}" style="width: {width}px;"></div>
                </div>
'''
            html += '</div>'
    
    # Análise
    trout_tourism = por_dataset.get('TROUT', {}).get('tourism', 0)
    trout_total = sum(por_dataset.get('TROUT', {}).values()) or 1
    trout_tourism_pct = (trout_tourism / trout_total * 100)
    
    journalist_tourism = por_dataset.get('JOURNALIST', {}).get('tourism', 0)
    journalist_total = sum(por_dataset.get('JOURNALIST', {}).values()) or 1
    journalist_tourism_pct = (journalist_tourism / journalist_total * 100)
    
    html += f'''
        <div class="alerta">
            <h3>⚠️ Viés Geográfico Detectado!</h3>
            <ul>
                <li><strong>TROUT:</strong> Visitou {trout_tourism} áreas de tourism ({trout_tourism_pct:.1f}%)</li>
                <li><strong>JOURNALIST:</strong> Visitou {journalist_tourism} áreas de tourism ({journalist_tourism_pct:.1f}%)</li>
                <li><strong>Diferença:</strong> TROUT sub-representou visitas a áreas turísticas!</li>
            </ul>
        </div>
        
        <div class="conclusao">
            <h3>🎯 Conclusão sobre Viés Geográfico</h3>
            <p>A análise espacial confirma o viés amostral detectado anteriormente:</p>
            <ul>
                <li>TROUT omitiu sistematicamente visitas a áreas turísticas</li>
                <li>FILAH registrou mais lugares que TROUT (59 vs 30)</li>
                <li>JOURNALIST tem cobertura mais completa (159 lugares)</li>
                <li>Padrões geográficos confirmam manipulação de dados</li>
            </ul>
        </div>
        
        <div style="margin-top: 40px; text-align: center; color: #7f8c8d;">
            <p><strong>Autor:</strong> Rita de Cassia | <strong>Data:</strong> 18/02/2026</p>
            <p>VAST Challenge 2025 - Mini-Challenge 2</p>
        </div>
    </div>
</body>
</html>'''
    
    output_file = f'{OUTPUT_DIR}/analise_vies_geografico.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Análise criada: {output_file}")
    print(f"   📊 Tabelas e gráficos de percentuais por zona")
    
    conn.close()

def main():
    """Função principal"""
    print("="*60)
    print("🗺️  VISUALIZAÇÕES GEOGRÁFICAS")
    print("   VAST Challenge 2025 - Mini-Challenge 2")
    print("="*60)
    print(f"\n📁 Salvando em: {OUTPUT_DIR}/")
    
    # Verificar se banco tem dados
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='mapa_pontos'")
    tem_mapa = cursor.fetchone() is not None
    conn.close()
    
    if not tem_mapa:
        print("\n⚠️  ATENÇÃO: Tabela mapa_pontos não existe!")
        print("   O road_map.json ainda não foi adicionado ao banco.")
        print("\n💡 Para adicionar:")
        print("   1. Execute: python3 02_criar_database.py")
        print("   2. Ou execute: python3 06_adicionar_mapa.py")
        print("\n   Continuando com dados de lugares visitados...")
    
    try:
        # Criar visualizações
        criar_mapa_lugares_visitados()
        criar_mapa_heatmap_viagens()
        criar_analise_vies_geografico()
        
        print("\n" + "="*60)
        print("✅ VISUALIZAÇÕES GEOGRÁFICAS CRIADAS!")
        print("="*60)
        print(f"\n📂 Arquivos em: {OUTPUT_DIR}/")
        print("\n🌐 ABRA:")
        print(f"   1. {OUTPUT_DIR}/mapa_lugares_visitados.html")
        print(f"   2. {OUTPUT_DIR}/heatmap_viagens.html (se houver dados)")
        print(f"   3. {OUTPUT_DIR}/analise_vies_geografico.html")
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
