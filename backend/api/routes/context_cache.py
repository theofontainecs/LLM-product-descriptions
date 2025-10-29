from fastapi import APIRouter, HTTPException
from pathlib import Path
import json

router = APIRouter()


@router.get("/context-cache")
async def list_context_cache_files():
    """Liste les fichiers JSON disponibles dans data/context_cache"""
    try:
        context_cache_dir = Path("data/context_cache")

        if not context_cache_dir.exists():
            return {"training_books": []}

        json_files = []
        for file_path in context_cache_dir.glob("*.json"):
            try:
                # Lire le contenu pour obtenir des métadonnées
                with open(file_path, "r", encoding="utf-8") as f:
                    content = json.load(f)

                # Calculer le nombre réel de sections extraites
                static_context = content.get("static_context", {})
                search_chunks = content.get("search_chunks", {})
                sections_count = len(static_context) + len(search_chunks) if isinstance(static_context, dict) and isinstance(search_chunks, dict) else 0

                json_files.append(
                    {
                        "filename": file_path.name,
                        "name": file_path.stem,  # nom sans extension
                        "size": file_path.stat().st_size,
                        "modified": file_path.stat().st_mtime,
                        "sections_count": sections_count,
                    }
                )
            except Exception as e:
                # Si erreur de lecture, inclure quand même le fichier
                json_files.append(
                    {
                        "filename": file_path.name,
                        "name": file_path.stem,
                        "size": file_path.stat().st_size,
                        "modified": file_path.stat().st_mtime,
                        "sections_count": 0,
                        "error": str(e),
                    }
                )

        # Trier par date de modification (plus récent en premier)
        json_files.sort(key=lambda x: x["modified"], reverse=True)

        return {"training_books": json_files}

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erreur lors de la lecture du cache: {str(e)}"
        )


@router.delete("/context-cache/{filename}")
async def delete_context_cache_file(filename: str):
    """Supprime un fichier JSON du cache context_cache"""
    try:
        context_cache_dir = Path("data/context_cache")

        if not context_cache_dir.exists():
            raise HTTPException(
                status_code=404, detail="Répertoire de cache non trouvé"
            )

        # Vérifier que le nom de fichier se termine par .json pour la sécurité
        if not filename.endswith(".json"):
            filename += ".json"

        file_path = context_cache_dir / filename

        if not file_path.exists():
            raise HTTPException(
                status_code=404, detail=f"Fichier {filename} non trouvé"
            )

        # Vérifier que le fichier est bien dans le répertoire cache (sécurité)
        if not file_path.resolve().is_relative_to(context_cache_dir.resolve()):
            raise HTTPException(
                status_code=400, detail="Chemin de fichier non autorisé"
            )

        # Supprimer le fichier
        file_path.unlink()

        return {"message": f"Fichier {filename} supprimé avec succès"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erreur lors de la suppression: {str(e)}"
        )
