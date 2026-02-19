#!/bin/bash
# Script para gerar dashboard completo Altair
# VAST Challenge 2025 MC2

clear
echo "════════════════════════════════════════════════════════════"
echo "   🎨 GERANDO DASHBOARD ALTAIR COMPLETO"
echo "   VAST Challenge 2025 - Mini-Challenge 2"
echo "════════════════════════════════════════════════════════════"
echo ""

# Ativar ambiente virtual
echo "📦 Ativando ambiente virtual..."
source venv/bin/activate

# Executar script
echo "🎨 Gerando visualizações Altair..."
echo ""
python3 08_dashboard_completo_altair.py

echo ""
echo "════════════════════════════════════════════════════════════"
echo "✅ DASHBOARD GERADO COM SUCESSO!"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "📁 Arquivo criado: DASHBOARD_COMPLETO_ALTAIR.html"
ls -lh DASHBOARD_COMPLETO_ALTAIR.html
echo ""
echo "🌐 Para visualizar, execute:"
echo "   open DASHBOARD_COMPLETO_ALTAIR.html"
echo ""
echo "💡 Ou clique duas vezes no arquivo!"
echo ""
