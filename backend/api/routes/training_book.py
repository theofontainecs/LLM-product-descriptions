from fastapi import APIRouter, UploadFile, File, HTTPException
from ..api_utils import uploaded_files
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent / "description"))
from description.training_book.context_manager import ContextManager
import tempfile
import os

router = APIRouter()


@router.post("/upload-training-book/{collection_name}")
async def upload_training_book(collection_name: str, file: UploadFile = File(...)):
    """
    Upload et traitement d'un training book pour extraire le contexte de collection
    """

    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=400, detail="Seuls les fichiers PDF sont acceptés"
        )

    try:
        # Sauvegarde temporaire du PDF
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_pdf_path = temp_file.name

        # Extraction et mise en cache du contexte
        context_manager = ContextManager()
        context_data = context_manager.extract_and_cache_context(
            temp_pdf_path, collection_name
        )
        # Nettoyage du fichier temporaire
        os.unlink(temp_pdf_path)
        static_context = context_data.get("static_context", {})
        search_chunks = context_data.get("search_chunks", {})
        
        static_sections = list(static_context.keys()) if static_context else []
        searchable_sections = list(search_chunks.keys()) if search_chunks else []
        
        return {
            "message": f"Training book pour {collection_name} traité avec succès",
            "collection_name": collection_name,
            "sections_extracted": len(static_sections) + len(searchable_sections),
            "static_sections": static_sections,
            "searchable_sections": searchable_sections,
        }

    except Exception as e:
        # Nettoyage en cas d'erreur
        if "temp_pdf_path" in locals() and os.path.exists(temp_pdf_path):
            os.unlink(temp_pdf_path)
        raise HTTPException(
            status_code=500, detail=f"Erreur lors du traitement: {str(e)}"
        )


@router.get("/collections")
async def list_collections():
    """Liste les collections disponibles avec leur contexte"""
    context_manager = ContextManager()
    cache_dir = context_manager.cache_dir

    collections = []
    for cache_file in cache_dir.glob("*_context.json"):
        collection_name = cache_file.stem.replace("_context", "")
        collections.append(
            {
                "name": collection_name,
                "cache_file": str(cache_file),
                "has_context": cache_file.exists(),
            }
        )

    return {"collections": collections}


@router.get("/collection/{collection_name}/context")
async def get_collection_context(collection_name: str):
    """Récupère le contexte statique d'une collection"""
    context_manager = ContextManager()
    static_context = context_manager.get_static_context(collection_name)

    if not static_context:
        raise HTTPException(
            status_code=404, detail=f"Contexte non trouvé pour {collection_name}"
        )

    return {"collection_name": collection_name, "static_context": static_context}
