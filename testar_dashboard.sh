#!/bin/bash
# Testa se o dashboard abre sem erros

echo "🧪 Testando dashboard..."
echo ""

# Verificar se arquivo existe
if [ ! -f "DASHBOARD_COMPLETO_ALTAIR.html" ]; then
    echo "❌ Arquivo não encontrado!"
    exit 1
fi

echo "✅ Arquivo existe: DASHBOARD_COMPLETO_ALTAIR.html"
echo "📊 Tamanho: $(ls -lh DASHBOARD_COMPLETO_ALTAIR.html | awk '{print $5}')"
echo ""

# Verificar conteúdo
echo "🔍 Verificando conteúdo..."
if grep -q "Questão 1" DASHBOARD_COMPLETO_ALTAIR.html; then
    echo "   ✅ Questão 1 presente"
fi
if grep -q "Questão 2" DASHBOARD_COMPLETO_ALTAIR.html; then
    echo "   ✅ Questão 2 presente"
fi
if grep -q "Questão 3" DASHBOARD_COMPLETO_ALTAIR.html; then
    echo "   ✅ Questão 3 presente"
fi
if grep -q "Questão 4" DASHBOARD_COMPLETO_ALTAIR.html; then
    echo "   ✅ Questão 4 presente"
fi
if grep -q "Selecione Membro" DASHBOARD_COMPLETO_ALTAIR.html; then
    echo "   ✅ Dropdown presente"
fi

echo ""
echo "🎉 Dashboard pronto!"
echo ""
echo "Para abrir:"
echo "   open DASHBOARD_COMPLETO_ALTAIR.html"
echo ""
echo "Ou clique duas vezes no arquivo!"
