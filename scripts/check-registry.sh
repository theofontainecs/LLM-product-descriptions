#!/bin/bash

# Script pour explorer le registry Docker
# Usage: ./check-registry.sh

set -e

REGISTRY="registry.amiddlewares.com"

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

echo "🔍 Vérification du registry $REGISTRY"
echo ""

# 1. Vérifier les images locales
print_info "Images locales taguées pour ce registry:"
docker images | grep "$REGISTRY" || print_warning "Aucune image locale trouvée pour ce registry"

echo ""

# 2. Vérifier si on peut accéder aux repositories AMI
print_info "Vérification des tags pour ami-backend:"
if curl -s -f "https://$REGISTRY/v2/ami-backend/tags/list" > /dev/null 2>&1; then
    curl -s "https://$REGISTRY/v2/ami-backend/tags/list" | python3 -m json.tool 2>/dev/null || echo "Réponse non-JSON"
else
    print_warning "Impossible d'accéder aux tags ami-backend (authentification requise?)"
fi

echo ""

print_info "Vérification des tags pour ami-frontend:"
if curl -s -f "https://$REGISTRY/v2/ami-frontend/tags/list" > /dev/null 2>&1; then
    curl -s "https://$REGISTRY/v2/ami-frontend/tags/list" | python3 -m json.tool 2>/dev/null || echo "Réponse non-JSON"
else
    print_warning "Impossible d'accéder aux tags ami-frontend (authentification requise?)"
fi

echo ""

# 3. Test de pull pour vérifier que les images existent
print_info "Test de récupération des informations d'images:"

print_info "Vérification de ami-backend:latest..."
if docker manifest inspect "$REGISTRY/ami-backend:latest" > /dev/null 2>&1; then
    print_success "ami-backend:latest existe sur le registry"
    docker manifest inspect "$REGISTRY/ami-backend:latest" | jq -r '.config.digest, .config.size' 2>/dev/null || echo "Digest et taille disponibles"
else
    print_warning "Impossible de vérifier ami-backend:latest"
fi

print_info "Vérification de ami-frontend:latest..."
if docker manifest inspect "$REGISTRY/ami-frontend:latest" > /dev/null 2>&1; then
    print_success "ami-frontend:latest existe sur le registry"
    docker manifest inspect "$REGISTRY/ami-frontend:latest" | jq -r '.config.digest, .config.size' 2>/dev/null || echo "Digest et taille disponibles"
else
    print_warning "Impossible de vérifier ami-frontend:latest"
fi

echo ""

# 4. Historique des pushes récents (basé sur les images locales)
print_info "Historique des images Docker locales:"
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.CreatedAt}}\t{{.Size}}" | grep "$REGISTRY" | head -10

echo ""
print_success "Vérification terminée!"
