"""File download route handlers."""

from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

print("📦 Import du module download.py...")

try:
    from ..api_utils import uploaded_files
    print("✅ Import api_utils réussi")
except ImportError as e:
    print(f"❌ Erreur import api_utils: {e}")
    uploaded_files = {}

router = APIRouter()
print("✅ Router download créé")


@router.get("/test")
async def test_endpoint():
    """Test endpoint to verify router is working"""
    return {"status": "ok", "message": "Download router is working"}


@router.delete("/delete-file/{filename}")
async def delete_file(filename: str):
    """
    Delete a file from the outs directory by filename
    """
    
    # Sécurité : vérifier que le filename ne contient pas de caractères dangereux
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Nom de fichier invalide")
    
    outs_dir = Path("data/outs")
    file_path = outs_dir / filename
    completed_file_path = outs_dir / f"{filename}.completed"
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Fichier non trouvé")
    
    if not file_path.suffix.lower() == ".xlsx":
        raise HTTPException(status_code=400, detail="Type de fichier non autorisé")
    
    try:
        # Supprimer le fichier principal
        file_path.unlink()
        
        # Supprimer le fichier .completed s'il existe
        if completed_file_path.exists():
            completed_file_path.unlink()
            
        return {"message": f"Fichier {filename} supprimé avec succès"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la suppression: {str(e)}")


@router.get("/download-direct/{filename}")
async def download_direct(filename: str):
    """
    Download a file directly from the outs directory by filename
    """
    
    # Sécurité : vérifier que le filename ne contient pas de caractères dangereux
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Nom de fichier invalide")
    
    outs_dir = Path("data/outs")
    file_path = outs_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Fichier non trouvé")
    
    if not file_path.suffix.lower() == ".xlsx":
        raise HTTPException(status_code=400, detail="Type de fichier non autorisé")
    
    return FileResponse(
        str(file_path),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename,
    )


@router.get("/all-files")
async def list_all_files():
    """List all available processed files from the outs directory - only finalized files"""
    
    try:
        print("🔍 Endpoint /all-files appelé")
        
        # Utiliser un chemin absolu depuis le répertoire de travail
        import os
        current_dir = os.getcwd()
        print(f"📁 Répertoire de travail actuel: {current_dir}")
        
        outs_dir = Path(current_dir) / "data" / "outs"
        outs_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 Répertoire outs: {outs_dir.absolute()}")
        print(f"📁 Répertoire outs existe: {outs_dir.exists()}")
        
        if not outs_dir.exists():
            print("❌ Répertoire outs n'existe pas")
            return {"files": [], "error": "Directory not found"}
        
        files = []
        
        # Parcourir tous les fichiers Excel dans outs/
        for file_path in outs_dir.glob("*.xlsx"):
            try:
                filename = file_path.name
                
                # Vérifier s'il y a un fichier .completed correspondant
                completed_file = outs_dir / f"{filename}.completed"
                if not completed_file.exists():
                    # Si pas de fichier .completed, ignorer ce fichier
                    continue
                
                file_size = file_path.stat().st_size
                modification_time = file_path.stat().st_mtime
                
                # Déterminer le type de fichier basé sur le nom
                file_type = "unknown"
                if "translation-main" in filename and "detailed" not in filename:
                    file_type = "translation_main"
                elif "translation-main" in filename and "detailed" in filename:
                    file_type = "translation_detailed"
                elif "description-main" in filename:
                    file_type = "description_main"
                elif "combined" in filename:
                    file_type = "combined_main"
                
                files.append({
                    "filename": filename,
                    "type": file_type,
                    "size": file_size,
                    "modified": modification_time,
                    "download_url": f"/api/download-direct/{filename}"
                })
                
            except Exception as e:
                print(f"⚠️ Erreur avec le fichier {file_path}: {e}")
                continue
        
        # Trier par date de modification (plus récent en premier)
        files.sort(key=lambda x: x["modified"], reverse=True)
        
        print(f"✅ Fichiers trouvés: {len(files)}")
        for file in files:
            print(f"  📄 {file['filename']} ({file['type']})")
        
        return {"files": files}

    except Exception as e:
        print(f"❌ Erreur dans /all-files: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")
