#!/usr/bin/env python3
"""
Demonstração das relações integradas: Pessoa ↔ Viagem ↔ Lugar ↔ Reunião
VAST Challenge 2025 Mini-Challenge 2

Estruturas conectadas:
- Pessoa (entity.person): name, role, id
- Viagem da pessoa: source=trip_X, target=person
- Detalhes da viagem: source=trip_X, target=place_id/name, time
- Localizações (place): lat, lon, zone, zone_detail
- Reuniões: source=meeting, target=person, role, sentiment, reason, industry

Autor: Rita de Cassia
"""

import json
import os

OUTPUT_DIR = "visualizacoes_finais"
os.makedirs(OUTPUT_DIR, exist_ok=True)

MEMBROS_COOTEFOO = ['Seal', 'Ed Helpsford', 'Teddy Goldstein', 'Simone Kat', 'Tante Titan', 'Carol Limpet']


def carregar_dados():
    """Carrega dados do journalist.json"""
    with open('MC2_release/journalist.json', 'r', encoding='utf-8') as f:
        return json.load(f)


def build_indices(data):
    """Constrói índices de nós e links"""
    nodes = {n.get('id'): n for n in data['nodes']}
    places = {n['id']: n for n in data['nodes'] if n.get('type') == 'place'}
    # Índice alternativo por str(id) para lookup quando target vem como int ou str
    places_by_str = {str(k): v for k, v in places.items()}
    people = {n['id']: n for n in data['nodes'] if n.get('type') == 'entity.person'}
    
    def get_place_name(place_id):
        p = places.get(place_id) or places_by_str.get(str(place_id))
        if p:
            return p.get('name') or f"Lugar #{place_id}"
        return f"ID {place_id}"
    
    return nodes, places, places_by_str, people, get_place_name


def extrair_conexoes(data):
    """Extrai todas as conexões por pessoa"""
    nodes, places, places_by_str, people, get_place_name = build_indices(data)
    links = data.get('links', [])
    
    # pessoa -> lista de trips
    pessoa_trips = {}
    # trip -> {pessoa, lugares: [{target, time, ...}]}
    trip_detail = {}
    # pessoa -> lista de reuniões
    pessoa_reunioes = {}
    
    for link in links:
        src, tgt = link.get('source'), link.get('target')
        if not src or not tgt:
            continue
        
        # Link trip -> pessoa (viagem da pessoa)
        if src.startswith('trip_') and tgt in people:
            pessoa_trips.setdefault(tgt, []).append(src)
            trip_detail.setdefault(src, {'pessoa': tgt, 'lugares': []})
        
        # Link trip -> lugar (detalhe da viagem, com time)
        if src.startswith('trip_') and 'time' in link:
            trip_detail.setdefault(src, {'pessoa': None, 'lugares': []})
            pl = places.get(tgt) or places_by_str.get(str(tgt))
            trip_detail[src]['lugares'].append({
                'target_id': tgt,
                'target_name': get_place_name(tgt),
                'time': link['time'],
                'lat': pl.get('lat') if pl else None,
                'lon': pl.get('lon') if pl else None,
                'zone': pl.get('zone') if pl else None,
                'zone_detail': pl.get('zone_detail') if pl else None,
            })
        
        # Link reunião -> pessoa (role, sentiment, reason, industry)
        if tgt in people and (link.get('role') or link.get('sentiment') is not None or link.get('reason') or link.get('industry')):
            pessoa_reunioes.setdefault(tgt, []).append({
                'source': src,
                'role': link.get('role'),
                'sentiment': link.get('sentiment'),
                'reason': link.get('reason'),
                'industry': link.get('industry'),
                'status': link.get('status'),
            })
    
    # Preencher pessoa nos trips que faltam
    for trip_id, info in trip_detail.items():
        if info['pessoa'] is None:
            for p, trips in pessoa_trips.items():
                if trip_id in trips:
                    info['pessoa'] = p
                    break
    
    return {
        'pessoa_trips': pessoa_trips,
        'trip_detail': trip_detail,
        'pessoa_reunioes': pessoa_reunioes,
        'people': people,
        'places': places,
        'get_place_name': get_place_name,
    }


def gerar_html_conexoes():
    """Gera HTML interativo com conexões pessoa-viagem-lugar-reunião"""
    print("\n🔗 Gerando visualização de conexões integradas...")
    
    data = carregar_dados()
    cx = extrair_conexoes(data)
    
    # Filtrar apenas membros COOTEFOO
    pessoas = [p for p in MEMBROS_COOTEFOO if p in cx['people']]
    
    # Preparar JSON para o frontend
    conexoes_por_pessoa = {}
    for p in pessoas:
        trips = cx['pessoa_trips'].get(p, [])
        reunioes = cx['pessoa_reunioes'].get(p, [])
        
        trips_info = []
        for t in trips:
            td = cx['trip_detail'].get(t, {})
            lugares = td.get('lugares', [])
            lugares_sorted = sorted(lugares, key=lambda x: x.get('time') or '')
            trips_info.append({
                'id': t,
                'lugares': lugares_sorted,
            })
        
        conexoes_por_pessoa[p] = {
            'pessoa': cx['people'].get(p, {}),
            'trips': trips_info,
            'reunioes': reunioes[:50],
        }
    
    
    html_content = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relações Pessoa ↔ Viagem ↔ Lugar ↔ Reunião</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: #1a1a2e; color: #eee; min-height: 100vh; }}
        .container {{ display: grid; grid-template-columns: 340px 1fr; grid-template-rows: auto 1fr; gap: 0; height: 100vh; }}
        header {{ grid-column: 1 / -1; background: #16213e; padding: 16px 24px; border-bottom: 2px solid #0f3460; }}
        header h1 {{ font-size: 1.3rem; color: #e94560; }}
        header p {{ font-size: 0.9rem; color: #a0a0a0; margin-top: 4px; }}
        .sidebar {{ background: #16213e; padding: 16px; overflow-y: auto; border-right: 1px solid #0f3460; }}
        .main {{ padding: 16px; overflow-y: auto; }}
        select {{ width: 100%; padding: 12px; font-size: 1rem; background: #0f3460; color: #fff; border: 1px solid #e94560; border-radius: 8px; cursor: pointer; margin-bottom: 16px; }}
        select option {{ background: #16213e; color: #fff; }}
        .card {{ background: #0f3460; border-radius: 10px; padding: 14px; margin-bottom: 12px; border-left: 4px solid #e94560; }}
        .card h3 {{ font-size: 0.9rem; color: #e94560; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.5px; }}
        .card .role {{ font-size: 0.85rem; color: #a0a0a0; margin-bottom: 10px; }}
        .trip {{ background: rgba(233,69,96,0.15); border-radius: 8px; padding: 10px; margin: 8px 0; border: 1px solid rgba(233,69,96,0.3); }}
        .trip-id {{ font-weight: bold; color: #e94560; margin-bottom: 6px; }}
        .lugar {{ display: flex; justify-content: space-between; align-items: center; padding: 6px 0; font-size: 0.9rem; border-bottom: 1px solid rgba(255,255,255,0.05); }}
        .lugar:last-child {{ border-bottom: none; }}
        .lugar .time {{ color: #7fdbda; font-size: 0.8rem; }}
        .lugar .zone {{ color: #a0a0a0; font-size: 0.75rem; }}
        .reuniao {{ padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 0.9rem; }}
        .reuniao:last-child {{ border-bottom: none; }}
        .reuniao .source {{ color: #7fdbda; font-size: 0.8rem; word-break: break-all; }}
        .reuniao .reason {{ color: #ddd; margin: 4px 0; font-style: italic; }}
        .sentiment {{ display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 0.8rem; }}
        .sentiment.pos {{ background: #27ae60; color: white; }}
        .sentiment.neg {{ background: #e74c3c; color: white; }}
        .sentiment.neu {{ background: #95a5a6; color: white; }}
        #map {{ height: 100%; min-height: 350px; border-radius: 10px; background: #0f3460; }}
        .map-container {{ height: 100%; min-height: 350px; }}
        .empty {{ color: #666; font-style: italic; padding: 20px; text-align: center; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🔗 Relações Integradas: Pessoa ↔ Viagem ↔ Lugar ↔ Reunião</h1>
            <p>Selecione uma pessoa para ver suas viagens (com lugares, tempo, zona), localizações no mapa e participação em reuniões (papel, sentimento, indústria, justificativa)</p>
        </header>
        <div class="sidebar">
            <select id="selPessoa" onchange="atualizarPessoa()">
                <option value="">-- Selecione uma pessoa --</option>
                {''.join(f'<option value="{p}">{p}</option>' for p in pessoas)}
            </select>
            <div id="painelPessoa"></div>
        </div>
        <div class="main">
            <div class="map-container">
                <div id="map"></div>
            </div>
        </div>
    </div>

    <script>
        const DADOS = {json.dumps(conexoes_por_pessoa, ensure_ascii=False)};
        let map = null;
        let markers = [];

        function initMap() {{
            map = L.map('map').setView([39.2, -165.5], 8);
            L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                attribution: '© OpenStreetMap'
            }}).addTo(map);
        }}

        function limparMarcadores() {{
            markers.forEach(m => m.remove());
            markers = [];
        }}

        function addMarcador(lat, lon, titulo, popup) {{
            if (lat == null || lon == null) return;
            const m = L.marker([lat, lon]).addTo(map);
            m.bindPopup(`<b>${{titulo}}</b><br>${{popup || ''}}`);
            markers.push(m);
        }}

        function atualizarPessoa() {{
            const nome = document.getElementById('selPessoa').value;
            if (!nome) {{
                document.getElementById('painelPessoa').innerHTML = '<p class="empty">Selecione uma pessoa</p>';
                limparMarcadores();
                return;
            }}

            const info = DADOS[nome];
            if (!info) return;

            const p = info.pessoa || {{}};
            const role = p.role || '-';
            let html = `
                <div class="card">
                    <h3>${{nome}}</h3>
                    <div class="role">Papel no COOTEFOO: ${{role}}</div>
                </div>
            `;

            // Viagens
            const trips = info.trips || [];
            if (trips.length === 0) {{
                html += '<div class="card"><h3>Viagens</h3><p class="empty">Nenhuma viagem registrada</p></div>';
            }} else {{
                html += '<div class="card"><h3>Viagens (' + trips.length + ')</h3>';
                trips.slice(0, 5).forEach(t => {{
                    html += '<div class="trip"><div class="trip-id">' + t.id + '</div>';
                    (t.lugares || []).forEach(l => {{
                        const zone = (l.zone || '') + (l.zone_detail ? ' / ' + l.zone_detail : '');
                        html += '<div class="lugar"><div><span>' + (l.target_name || l.target_id) + '</span><br><span class="zone">' + zone + '</span></div><span class="time">' + (l.time || '') + '</span></div>';
                    }});
                    html += '</div>';
                }});
                if (trips.length > 5) html += '<p style="margin-top:8px;color:#888">+ ' + (trips.length - 5) + ' viagens</p>';
                html += '</div>';
            }}

            // Reuniões
            const reunioes = info.reunioes || [];
            if (reunioes.length === 0) {{
                html += '<div class="card"><h3>Reuniões</h3><p class="empty">Nenhuma reunião</p></div>';
            }} else {{
                html += '<div class="card"><h3>Reuniões (amostra)</h3>';
                reunioes.slice(0, 8).forEach(r => {{
                    let sentClass = 'neu';
                    if (r.sentiment != null) {{
                        if (r.sentiment > 0) sentClass = 'pos'; else if (r.sentiment < 0) sentClass = 'neg';
                    }}
                    const sentStr = r.sentiment != null ? '<span class="sentiment ' + sentClass + '">' + r.sentiment + '</span>' : '';
                    const ind = Array.isArray(r.industry) ? r.industry.join(', ') : (r.industry || '');
                    html += '<div class="reuniao"><div class="source">' + (r.source || '').substring(0, 60) + '...</div>' +
                        '<div>Papel: ' + (r.role || '-') + ' ' + sentStr + ' ' + (ind ? ' [' + ind + ']' : '') + '</div>' +
                        (r.reason ? '<div class="reason">' + r.reason + '</div>' : '') + '</div>';
                }});
                html += '</div>';
            }}

            document.getElementById('painelPessoa').innerHTML = html;

            // Mapa: todos os lugares das viagens
            limparMarcadores();
            const lugs = [];
            trips.forEach(t => (t.lugares || []).forEach(l => {{
                if (l.lat != null && l.lon != null) lugs.push(l);
            }}));
            lugs.forEach(l => addMarcador(l.lat, l.lon, l.target_name || l.target_id, (l.zone || '') + (l.zone_detail ? ' - ' + l.zone_detail : '') + '<br>' + (l.time || '')));
            if (lugs.length > 0) {{
                const bounds = L.latLngBounds(lugs.map(x => [x.lat, x.lon]));
                map.fitBounds(bounds, {{ padding: [30, 30] }});
            }}
        }}

        document.addEventListener('DOMContentLoaded', () => {{
            initMap();
            if (document.getElementById('selPessoa').value) atualizarPessoa();
        }});
    </script>
</body>
</html>
'''
    
    out_path = os.path.join(OUTPUT_DIR, 'conexao_pessoa_viagem_reuniao.html')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ Salvo em: {out_path}")
    return out_path


if __name__ == '__main__':
    gerar_html_conexoes()
