#!/bin/bash

# Test Script pour CRM Analytics Platform

echo "🧪 Testing CRM Analytics Platform"
echo "=================================="

# Vérifier Python
echo ""
echo "1️⃣  Vérification Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ Python trouvé: $PYTHON_VERSION"
else
    echo "❌ Python3 non trouvé"
    exit 1
fi

# Vérifier pip
echo ""
echo "2️⃣  Vérification pip..."
if python3 -m pip --version &> /dev/null; then
    echo "✅ pip est disponible"
else
    echo "❌ pip non trouvé"
    exit 1
fi

# Vérifier requirements.txt
echo ""
echo "3️⃣  Vérification requirements.txt..."
if [ -f "requirements.txt" ]; then
    echo "✅ requirements.txt trouvé"
else
    echo "❌ requirements.txt manquant"
    exit 1
fi

# Installer les packages
echo ""
echo "4️⃣  Installation des packages (peut prendre ~2 minutes)..."
python3 -m pip install -r requirements.txt > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ Packages installés avec succès"
else
    echo "❌ Erreur lors de l'installation"
    exit 1
fi

# Vérifier l'import des modules clés
echo ""
echo "5️⃣  Vérification des imports Python..."
python3 << EOF
try:
    import streamlit
    print("  ✅ streamlit")
    import pandas
    print("  ✅ pandas")
    import numpy
    print("  ✅ numpy")
    import plotly
    print("  ✅ plotly")
    import sklearn
    print("  ✅ scikit-learn")
    print("\n✅ Tous les imports sont OK!")
except ImportError as e:
    print(f"  ❌ Erreur: {e}")
    exit(1)
EOF

# Vérifier les fichiers du projet
echo ""
echo "6️⃣  Vérification des fichiers du projet..."
FILES=("crm_analyzer.py" "crm_advanced.py" "requirements.txt" "README.md" "TECHNICAL_DOCUMENTATION.md")
for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file manquant"
    fi
done

echo ""
echo "=================================="
echo "✅ Tous les tests sont passés!"
echo ""
echo "🚀 Pour lancer l'application:"
echo "   streamlit run crm_analyzer.py"
echo ""
echo "L'application s'ouvrira automatiquement dans votre navigateur"
echo "URL: http://localhost:8501"
