#!/bin/bash

# lint.sh - Script de linting pour le backend Python

set -e

# Couleurs pour la sortie
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonctions pour affichage coloré
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCÈS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[ATTENTION]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERREUR]${NC} $1"
}

# Fonction pour vérifier si une commande existe
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Fonction pour exécuter flake8
run_flake8() {
    print_status "Exécution du linting flake8..."
    if command_exists flake8; then
        if flake8 .; then
            print_success "flake8 : aucun problème détecté !"
        else
            print_error "flake8 a trouvé des problèmes !"
            return 1
        fi
    else
        print_warning "flake8 non trouvé. Installer avec : pip install flake8"
        return 1
    fi
}

# Fonction pour exécuter ruff
run_ruff() {
    print_status "Exécution du linting ruff..."
    if command_exists ruff; then
        if ruff check .; then
            print_success "ruff check : aucun problème détecté !"
        else
            print_error "ruff a trouvé des problèmes !"
            return 1
        fi
    else
        print_warning "ruff non trouvé. Installer avec : pip install ruff"
        return 1
    fi
}

# Fonction pour vérifier le formatage avec ruff
run_ruff_format_check() {
    print_status "Vérification du formatage avec ruff..."
    if command_exists ruff; then
        if ruff format --check .; then
            print_success "Formatage du code correct !"
        else
            print_error "Problèmes de formatage trouvés ! Exécuter 'ruff format .' pour corriger."
            return 1
        fi
    else
        print_warning "ruff non trouvé. Installer avec : pip install ruff"
        return 1
    fi
}

# Fonction pour auto-corriger les problèmes
auto_fix() {
    print_status "Auto-correction des problèmes avec ruff..."
    if command_exists ruff; then
        ruff check --fix .
        ruff format .
        print_success "Auto-correction terminée !"
    else
        print_warning "ruff non trouvé. Installer avec : pip install ruff"
        return 1
    fi
}

# Fonction pour installer les dépendances
install_deps() {
    print_status "Installation des dépendances de développement..."
    pip install -e .
    print_success "Dépendances installées !"
}

# Logique principale du script
case "${1:-all}" in
    "flake8")
        run_flake8
        ;;
    "ruff")
        run_ruff
        ;;
    "format-check")
        run_ruff_format_check
        ;;
    "fix")
        auto_fix
        ;;
    "install")
        install_deps
        ;;
    "all")
        print_status "Exécution de toutes les vérifications de linting..."
        ERRORS=0
        
        run_flake8 || ERRORS=$((ERRORS + 1))
        run_ruff || ERRORS=$((ERRORS + 1))
        run_ruff_format_check || ERRORS=$((ERRORS + 1))
        
        if [ $ERRORS -eq 0 ]; then
            print_success "Toutes les vérifications de linting sont passées !"
        else
            print_error "$ERRORS problème(s) de linting trouvé(s) !"
            exit 1
        fi
        ;;
    "help"|"-h"|"--help")
        echo "Usage: $0 [commande]"
        echo ""
        echo "Commandes :"
        echo "  all           Exécuter toutes les vérifications (défaut)"
        echo "  flake8        Exécuter flake8 uniquement"
        echo "  ruff          Exécuter ruff check uniquement"
        echo "  format-check  Vérifier le formatage du code"
        echo "  fix           Auto-corriger les problèmes et formater le code"
        echo "  install       Installer les dépendances de développement"
        echo "  help          Afficher ce message d'aide"
        ;;
    *)
        print_error "Commande inconnue : $1"
        echo "Exécuter '$0 help' pour l'aide."
        exit 1
        ;;
esac
