#!/usr/bin/env python3
"""
Aplica o wrapper profissional a todas as visualizações existentes.
Execute após gerar as visualizações com 11_visualizacoes_profissionais.py
"""

import os
import re

# Mapeamento: arquivo -> (titulo, subtitle, question)
VIS_META = {
    "visualizacoes_finais/q1_painel_vies_datasets.html": (
        "Painel: Viés nos Datasets TROUT e FILAH",
        "Cobertura, indústria, sentimento e % positivas — evidência direta de viés amostral",
        "Questão 1",
    ),
    "visualizacoes_finais/q2_heatmap_atividades.html": (
        "Heatmap: Membros × Tópicos",
        "Sentimento médio de cada membro em cada tópico (dataset completo)",
        "Questão 2",
    ),
    "visualizacoes_finais/q3_scatter_plot_comparativo.html": (
        "Comparativo: Acusações Enfraquecidas",
        "TROUT e FILAH vs dataset completo — cobertura e sentimento",
        "Questão 3",
    ),
    "visualizacoes_finais/q4_interface_selecao_pessoa.html": (
        "Análise Individual por Membro",
        "Selecione um membro e compare a narrativa de cada dataset",
        "Questão 4",
    ),
    "visualizacoes_finais/q5_estudo_caso_teddy.html": (
        "Estudo de Caso: Teddy Goldstein",
        "Membro acusado por TROUT — TROUT vs dataset completo",
        "Questão 5",
    ),
    "visualizacoes_finais/q6_evidencias_faltantes_trout.html": (
        "Evidências Omitidas pelo TROUT",
        "Interações presentes no dataset completo e ausentes no TROUT",
        "Questão 6",
    ),
    "visualizacoes_finais/q7_impacto_vies_filah.html": (
        "Impacto do Viés do FILAH",
        "Membros mais distorcidos pela amostragem parcial do FILAH",
        "Questão 7",
    ),
    "visualizacoes_finais/q8_ilustracao_vies_filah.html": (
        "Ilustração do Viés FILAH",
        "Cobertura e sentimento médio: FILAH vs dataset completo",
        "Questão 8",
    ),
    "visualizacoes_finais/conexao_pessoa_viagem_reuniao.html": (
        "Relações: Pessoa ↔ Viagem ↔ Lugar ↔ Reunião",
        "Conexões integradas no knowledge graph",
        "Bônus",
    ),
}


def wrap_vega(html_path: str, title: str, subtitle: str, question: str) -> None:
    """Wrapper para HTML gerado por Vega/Altair."""
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    head_match = re.search(r"<head[^>]*>(.*?)</head>", content, re.DOTALL | re.IGNORECASE)
    head_content = head_match.group(1) if head_match else ""

    body_match = re.search(r"<body[^>]*>(.*?)</body>", content, re.DOTALL | re.IGNORECASE)
    body_content = body_match.group(1).strip() if body_match else content

    q_badge = f'<span style="font-size:0.75rem;background:#e2e8f0;padding:4px 8px;border-radius:4px;color:#64748b;">{question}</span>' if question else ""

    wrapped = f'''<!DOCTYPE html>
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
        <p class="subtitle">{subtitle}</p>
        <div class="breadcrumb">{q_badge} <a href="../INDEX.html">← Voltar ao índice</a></div>
    </header>
    <main class="viz-content">{body_content}</main>
    <footer class="viz-footer">VAST Challenge 2025 — Mini-Challenge 2 · Rita de Cassia</footer>
</body>
</html>'''

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(wrapped)


def wrap_network(html_path: str, title: str, subtitle: str, question: str) -> None:
    """Wrapper para HTML gerado por PyVis (network). Injeta header após body e footer antes de fechar."""
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Injetar header após <body> e fontes no head
    header_html = f'''<header class="viz-header">
        <h1>{title}</h1>
        <p class="subtitle">{subtitle}</p>
        <div class="breadcrumb"><span style="font-size:0.75rem;background:#e2e8f0;padding:4px 8px;border-radius:4px;color:#64748b;">{question}</span> <a href="../INDEX.html">← Voltar ao índice</a></div>
    </header>'''

    footer_html = '<footer class="viz-footer">VAST Challenge 2025 — Mini-Challenge 2 · Rita de Cassia</footer>'

    # Adicionar fontes e CSS no head
    if 'theme_profissional.css' not in content:
        head_insert = '''<link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="../lib/theme_profissional.css">'''
        content = content.replace("</head>", head_insert + "\n    </head>", 1)

    # Injetar header após <body>
    content = re.sub(r"<body[^>]*>", lambda m: m.group(0) + "\n    " + header_html, content, count=1, flags=re.I)

    # Injetar footer antes de </body>
    content = content.replace("</body>", "\n    " + footer_html + "\n</body>", 1)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)


def wrap_custom(html_path: str, title: str, subtitle: str, question: str) -> None:
    """Wrapper para HTML custom (conexao_pessoa_viagem_reuniao)."""
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Esse arquivo tem estrutura própria com container. Injetar header no topo do body.
    header_html = f'''<header class="viz-header">
        <h1>{title}</h1>
        <p class="subtitle">{subtitle}</p>
        <div class="breadcrumb"><a href="../INDEX.html">← Voltar ao índice</a></div>
    </header>'''

    if 'theme_profissional.css' not in content:
        content = content.replace("</head>",
            '<link rel="stylesheet" href="../lib/theme_profissional.css">\n    </head>', 1)
    content = re.sub(r"<body[^>]*>", lambda m: m.group(0) + "\n    " + header_html, content, count=1, flags=re.I)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base)

    vega_files = [
        "q1_painel_vies_datasets.html", "q2_heatmap_atividades.html", "q3_scatter_plot_comparativo.html",
        "q4_interface_selecao_pessoa.html", "q5_estudo_caso_teddy.html",
        "q6_evidencias_faltantes_trout.html", "q7_impacto_vies_filah.html",
        "q8_ilustracao_vies_filah.html",
    ]
    network_files = []  # Q1 agora usa painel (vega)
    custom_files = ["conexao_pessoa_viagem_reuniao.html"]

    for rel_path, (title, subtitle, question) in VIS_META.items():
        if not os.path.exists(rel_path):
            print(f"   ⏭ Pulando {rel_path} (não existe)")
            continue
        name = os.path.basename(rel_path)
        if name in vega_files:
            wrap_vega(rel_path, title, subtitle, question)
        elif name in network_files:
            wrap_network(rel_path, title, subtitle, question)
        elif name in custom_files:
            wrap_custom(rel_path, title, subtitle, question)
        print(f"   ✅ {name}")

    print("\n✅ Wrapper aplicado a todas as visualizações.")


if __name__ == "__main__":
    main()
