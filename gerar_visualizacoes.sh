#!/bin/bash
# Script para gerar visualizações do VAST Challenge 2025 MC2
# Autor: Rita de Cassia

echo "🎨 GERANDO VISUALIZAÇÕES..."
echo ""

# Ativar ambiente virtual
source venv/bin/activate

# Configurar matplotlib para usar diretório temporário
export MPLCONFIGDIR=/tmp/matplotlib

# Executar script
python3 04_visualizacoes.py

# Mostrar resultados
echo ""
echo "📊 ARQUIVOS GERADOS:"
ls -lh visualizacoes/

echo ""
echo "✅ CONCLUÍDO!"
echo ""
echo "💡 Para ver os gráficos:"
echo "   open visualizacoes/q1_vies_datasets.png"
echo "   open visualizacoes/q2_cootefoo_overall.png"
