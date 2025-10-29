"""FastAPI main application for translation and description generation."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

print("📦 Import des modules routes...")

try:
    from .routes import (
        upload,
        translate,
        status,
        download,
        description,
        glossary,
        languages,
        login,
        rules,
        training_book,
        context_cache,
        packshots,
        combined,
    )
    print("✅ Import des routes réussi")
except ImportError as e:
    print(f"❌ Erreur import routes: {e}")
    raise
from dotenv import load_dotenv


load_dotenv()


app = FastAPI(title="AMI Connection API")

print("🚀 Démarrage de l'application FastAPI...")
print("📦 Chargement des routers...")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("VITE_API_BASE_URL", "https://origami-dev.amiparis.com"),
        "http://localhost:3000",  # Frontend en développement
        "http://localhost:5173",  # Vite dev server par défaut
        "http://localhost:8000",  # Backend pour tests
        "http://localhost:8001",  # Backend pour tests
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8000",
        "http://127.0.0.1:8001",
        "https://origami-dev.amiparis.com",  # Votre domaine de production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers for the API endpoints
print("📥 Inclusion des routers...")
app.include_router(upload.router, prefix="/api")
app.include_router(translate.router, prefix="/api")
app.include_router(status.router, prefix="/api")
print("📥 Inclusion du router download...")
app.include_router(download.router, prefix="/api")
app.include_router(description.router, prefix="/api")
app.include_router(training_book.router, prefix="/api")
app.include_router(context_cache.router, prefix="/api")
app.include_router(packshots.router, prefix="/api")
app.include_router(login.router, prefix="/api")
app.include_router(languages.router, prefix="/api")
app.include_router(glossary.router, prefix="/api")
app.include_router(rules.router, prefix="/api")
app.include_router(combined.router, prefix="/api")

print("✅ Tous les routers inclus avec succès!")
print("🔗 Endpoints disponibles:")
print("  - /api/test (test download router)")
print("  - /api/all-files (liste des fichiers)")
print("  - /api/download-direct/{filename}")
print("  - /api/delete-file/{filename}")

@app.get("/api/")
async def root():
    """Root endpoint pour vérifier que l'API fonctionne"""
    return {"status": "ok", "message": "AMI Connection API is running"}

@app.get("/api/health")
async def health():
    """Endpoint de santé"""
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/api/debug")
async def debug():
    """Endpoint de debug pour vérifier le routage"""
    import os
    return {
        "status": "ok", 
        "cwd": os.getcwd(),
        "message": "Debug endpoint working",
        "data_dir_exists": os.path.exists("data"),
        "outs_dir_exists": os.path.exists("data/outs")
    }

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
