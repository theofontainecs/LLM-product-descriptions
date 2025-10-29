from fastapi import APIRouter, UploadFile, File, Form, Query
from fastapi.responses import JSONResponse
from pathlib import Path
from typing import List, Optional
import os
import shutil

router = APIRouter()

UPLOAD_DIR = Path("data/packshots")


@router.post("/upload-packshots")
async def upload_packshots(files: list[UploadFile] = File(...)):
    uploaded_count = 0
    for file in files:
        rel_path = file.filename
        save_path = UPLOAD_DIR / rel_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        uploaded_count += 1
    return JSONResponse({"uploaded_count": uploaded_count})


@router.get("/packshots")
async def list_packshots(search: Optional[str] = Query(None, description="Rechercher par nom de fichier")):
    """Liste les packshots avec recherche optionnelle"""

    if not UPLOAD_DIR.exists():
        return {
            "total_count": 0,
            "filtered_count": 0,
            "packshots": [],
            "search_term": search
        }

    try:
        # Extensions d'images supportées
        image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}

        # Lister tous les fichiers images
        all_packshots = []
        for file_path in UPLOAD_DIR.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in image_extensions:
                relative_path = file_path.relative_to(UPLOAD_DIR)
                all_packshots.append({
                    "name": file_path.name,
                    "path": str(relative_path),
                    "size": file_path.stat().st_size
                })

        total_count = len(all_packshots)

        # Filtrer par recherche si fournie
        if search:
            search_lower = search.lower()
            filtered_packshots = [
                p for p in all_packshots
                if p["name"].lower().startswith(search_lower)
            ]
        else:
            filtered_packshots = all_packshots

        # Trier par nom
        filtered_packshots.sort(key=lambda x: x["name"])

        return {
            "total_count": total_count,
            "filtered_count": len(filtered_packshots),
            "packshots": filtered_packshots,
            "search_term": search
        }

    except Exception as e:
        return {
            "total_count": 0,
            "filtered_count": 0,
            "packshots": [],
            "search_term": search,
            "error": f"Erreur lors de la lecture des packshots: {str(e)}"
        }


@router.get("/packshots/stats")
async def get_packshots_stats():
    """Statistiques des packshots"""

    if not UPLOAD_DIR.exists():
        return {
            "total_count": 0,
            "total_size": 0,
            "extensions": {}
        }

    try:
        image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}

        total_count = 0
        total_size = 0
        extensions_count = {}

        for file_path in UPLOAD_DIR.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in image_extensions:
                total_count += 1
                total_size += file_path.stat().st_size
                ext = file_path.suffix.lower()
                extensions_count[ext] = extensions_count.get(ext, 0) + 1

        return {
            "total_count": total_count,
            "total_size": total_size,
            "extensions": extensions_count
        }

    except Exception as e:
        return {
            "total_count": 0,
            "total_size": 0,
            "extensions": {},
            "error": f"Erreur lors du calcul des statistiques: {str(e)}"
        }
