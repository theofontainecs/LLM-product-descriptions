#!/bin/bash

# install_linting.sh - Script d'installation des outils de linting

set -e

echo "🔧 Installation des outils de linting pour le backend Python"
echo "============================================================="

# Fonction pour vérifier si une commande existe
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Vérification de Python
if ! command_exists python3; then
    echo "❌ Python 3 n'est pas installé !"
    exit 1
fi

echo "✅ Python détecté : $(python3 --version)"

# Vérification de pip
if ! command_exists pip3; then
    echo "❌ pip3 n'est pas installé !"
    exit 1
fi

echo "✅ pip détecté : $(pip3 --version)"

# Installation des packages de linting
echo ""
echo "📦 Installation des packages de linting..."

packages=(
    "flake8>=7.0.0"
    "flake8-docstrings>=1.7.0"
    "flake8-import-order>=0.18.2"
    "flake8-bugbear>=23.0.0"
    "ruff>=0.1.0"
)

for package in "${packages[@]}"; do
    echo "  - Installation de $package..."
    pip3 install "$package"
done

echo ""
echo "🎉 Installation terminée !"
echo ""

# Vérification des installations
echo "🔍 Vérification des installations..."
echo "  - flake8: $(flake8 --version 2>/dev/null || echo 'NON INSTALLÉ')"
echo "  - ruff: $(ruff --version 2>/dev/null || echo 'NON INSTALLÉ')"

echo ""
echo "📖 Utilisation :"
echo "  - Pour linter tout le projet : ./lint.sh all"
echo "  - Pour voir l'aide : ./lint.sh help"
echo "  - Pour utiliser Make : make lint"
echo ""
echo "📝 Consultez LINTING.md pour plus d'informations."
