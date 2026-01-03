#!/bin/bash

# Script de lancement du CRM Analytics Platform

echo "🚀 Démarrage du CRM Analytics Platform..."
echo "=========================================="

# Vérifier si streamlit est installé
if ! command -v streamlit &> /dev/null; then
    echo "📦 Installation des dépendances..."
    pip install -r requirements.txt
fi

echo "✅ Lancement de l'application Streamlit..."
echo ""
echo "L'application ouvrira dans votre navigateur par défaut."
echo "URL: http://localhost:8501"
echo ""

streamlit run crm_analyzer.py
