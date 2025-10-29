#!/bin/bash

# Script pour construire et pousser les images Docker vers un registry
# Usage: ./docker-push.sh [REGISTRY_URL] [TAG]
# Exemple: ./docker-push.sh docker.io/username latest
# Exemple: ./docker-push.sh ghcr.io/username v1.0.0

set -e  # Arrêter le script en cas d'erreur

# Configuration par défaut
DEFAULT_REGISTRY="registry.amiddlewares.com"
DEFAULT_TAG="latest"
PROJECT_NAME="ami"

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction pour afficher les messages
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

# Fonction d'aide
show_help() {
    echo "Usage: $0 [REGISTRY_URL] [TAG]"
    echo ""
    echo "Arguments:"
    echo "  REGISTRY_URL    URL du registry Docker (défaut: docker.io)"
    echo "  TAG            Tag pour les images (défaut: latest)"
    echo ""
    echo "Exemples:"
    echo "  $0                                    # docker.io/ami:latest"
    echo "  $0 docker.io/username                # docker.io/username/ami:latest"
    echo "  $0 ghcr.io/username v1.0.0          # ghcr.io/username/ami:v1.0.0"
    echo "  $0 registry.gitlab.com/user/repo     # registry.gitlab.com/user/repo/ami:latest"
    echo ""
    echo "Note: Assurez-vous d'être connecté au registry avec 'docker login'"
}

# Vérifier si Docker est installé et en cours d'exécution
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker n'est pas installé"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        print_error "Docker n'est pas en cours d'exécution"
        exit 1
    fi
}

# Parser les arguments
if [[ "$1" == "-h" || "$1" == "--help" ]]; then
    show_help
    exit 0
fi

REGISTRY=${1:-$DEFAULT_REGISTRY}
TAG=${2:-$DEFAULT_TAG}

# Enlever le trailing slash si présent
REGISTRY=${REGISTRY%/}

# Si le registry ne contient pas de slash et n'est pas un registry personnalisé, on assume que c'est docker.io/username
if [[ $REGISTRY != *"/"* && $REGISTRY != "docker.io" && $REGISTRY != *"."* ]]; then
    REGISTRY="docker.io/$REGISTRY"
fi

# Noms complets des images
BACKEND_IMAGE="$REGISTRY/$PROJECT_NAME-backend:$TAG"
FRONTEND_IMAGE="$REGISTRY/$PROJECT_NAME-frontend:$TAG"

print_info "Configuration:"
print_info "Registry: $REGISTRY"
print_info "Tag: $TAG"
print_info "Backend image: $BACKEND_IMAGE"
print_info "Frontend image: $FRONTEND_IMAGE"
echo ""

# Vérifier Docker
check_docker

# Vérifier que les Dockerfiles existent
if [[ ! -f "backend/Dockerfile.backend" ]]; then
    print_error "Dockerfile du backend non trouvé: backend/Dockerfile.backend"
    exit 1
fi

if [[ ! -f "frontend/Dockerfile.frontend" ]]; then
    print_error "Dockerfile du frontend non trouvé: frontend/Dockerfile.frontend"
    exit 1
fi

# Demander confirmation
read -p "Voulez-vous continuer? (y/N): " confirm
if [[ ! $confirm =~ ^[Yy]$ ]]; then
    print_warning "Opération annulée"
    exit 0
fi

echo ""

# Construire l'image backend
print_info "🏗️  Construction de l'image backend..."
cd backend
if docker build -t "$BACKEND_IMAGE" -f Dockerfile.backend .; then
    print_success "Image backend construite: $BACKEND_IMAGE"
else
    print_error "Échec de la construction de l'image backend"
    exit 1
fi
cd ..

echo ""

# Construire l'image frontend
print_info "🏗️  Construction de l'image frontend..."
cd frontend
if docker build -t "$FRONTEND_IMAGE" -f Dockerfile.frontend .; then
    print_success "Image frontend construite: $FRONTEND_IMAGE"
else
    print_error "Échec de la construction de l'image frontend"
    exit 1
fi
cd ..

echo ""

# Pousser les images
print_info "📤 Push de l'image backend vers le registry..."
if docker push "$BACKEND_IMAGE"; then
    print_success "Image backend poussée: $BACKEND_IMAGE"
else
    print_error "Échec du push de l'image backend"
    exit 1
fi

echo ""

print_info "📤 Push de l'image frontend vers le registry..."
if docker push "$FRONTEND_IMAGE"; then
    print_success "Image frontend poussée: $FRONTEND_IMAGE"
else
    print_error "Échec du push de l'image frontend"
    exit 1
fi

echo ""
print_success "🎉 Toutes les images ont été construites et poussées avec succès!"
print_info "Pour déployer, vous pouvez utiliser:"
print_info "docker pull $BACKEND_IMAGE"
print_info "docker pull $FRONTEND_IMAGE"

echo ""
print_info "💡 Pour mettre à jour votre docker-compose.yml en production:"
echo "services:"
echo "  backend:"
echo "    image: $BACKEND_IMAGE"
echo "  frontend:"
echo "    image: $FRONTEND_IMAGE"
