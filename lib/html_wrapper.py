#!/usr/bin/env python3
"""
Wrapper HTML profissional para visualizações.
Envolve o conteúdo gerado com header, footer e estilo consistente.
"""

import re
import os

# Caminho relativo ao projeto
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)

def wrap_visualization(html_path: str, title: str, subtitle: str = "", question: str = "") -> None:
    """
    Lê um arquivo HTML, envolve o conteúdo com template profissional e sobrescreve.
    Preserva o conteúdo entre <body> e </body> (ou todo o body).
    """
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Extrair o que vai no "content" - para Vega/Altair é geralmente <div id="vis">
    # Para PyVis pode ser <div id="mynetwork"> dentro de body
    # Estratégia: extrair tudo entre <body> e </body>, ou o body inteiro
    
    body_match = re.search(r"<body[^>]*>(.*?)</body>", content, re.DOTALL | re.IGNORECASE)
    if body_match:
        body_content = body_match.group(1)
    else:
        body_content = content  # fallback
    
    # Remover espaços em branco excessivos
    body_content = body_content.strip()
    
    # Detectar se é Vega (tem div#vis) ou PyVis (tem div#mynetwork ou mynetwork)
    is_vega = 'id="vis"' in content or "vega-embed" in content
    is_network = "mynetwork" in content
    
    # Construir novo HTML
    back_link = "../INDEX.html" if "visualizacoes_finais" in html_path else "INDEX.html"
    if "visualizacoes_geograficas" in html_path:
        back_link = "../INDEX.html"
    
    q_badge = f'<span style="font-size:0.75rem;background:#e2e8f0;padding:4px 8px;border-radius:4px;color:#64748b;">{question}</span>' if question else ""
    
    wrapper = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | VAST MC2</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="../lib/theme_profissional.css">
    <style>
        body {{ margin: 0; padding: 0; min-height: 100vh; display: flex; flex-direction: column; }}
        .viz-content {{ flex: 1; }}
    </style>
</head>
<body>
    <header class="viz-header">
        <h1>{title}</h1>
        {f'<p class="subtitle">{subtitle}</p>' if subtitle else ''}
        <div class="breadcrumb">
            {q_badge}
            <a href="{back_link}">← Voltar ao índice</a>
        </div>
    </header>
    <main class="viz-content">
        {body_content}
    </main>
    <footer class="viz-footer">
        VAST Challenge 2025 — Mini-Challenge 2 · Análise de Viés COOTEFOO · Rita de Cassia
    </footer>
</body>
</html>'''
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(wrapper)


def wrap_vega_html(html_path: str, title: str, subtitle: str = "", question: str = "") -> None:
    """
    Para arquivos Vega/Altair: preserva head (scripts) e body, mas adiciona header/footer.
    O Altair gera HTML com scripts no head e div#vis no body. Precisamos manter os scripts.
    """
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Extrair head e scripts
    head_match = re.search(r"<head[^>]*>(.*?)</head>", content, re.DOTALL | re.IGNORECASE)
    head_content = head_match.group(1) if head_match else ""
    
    body_match = re.search(r"<body[^>]*>(.*?)</body>", content, re.DOTALL | re.IGNORECASE)
    body_content = body_match.group(1).strip() if body_match else content
    
    back_link = "../INDEX.html"
    q_badge = f'<span style="font-size:0.75rem;background:#e2e8f0;padding:4px 8px;border-radius:4px;color:#64748b;">{question}</span>' if question else ""
    
    wrapper = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | VAST MC2</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="../lib/theme_profissional.css">
    {head_content}
</head>
<body>
    <header class="viz-header">
        <h1>{title}</h1>
        {f'<p class="subtitle">{subtitle}</p>' if subtitle else ''}
        <div class="breadcrumb">{q_badge} <a href="{back_link}">← Voltar ao índice</a></div>
    </header>
    <main class="viz-content">
        {body_content}
    </main>
    <footer class="viz-footer">
        VAST Challenge 2025 — Mini-Challenge 2 · Rita de Cassia
    </footer>
</body>
</html>'''
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(wrapper)
