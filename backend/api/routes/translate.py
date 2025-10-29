"""Translation route handlers."""

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Optional

from ..api_utils import translate_file_background, uploaded_files
from ..schemas.translate import TranslateResponse

router = APIRouter()


class TranslateRequest(BaseModel):
    custom_name: Optional[str] = None


@router.post("/translate/{job_id}", response_model=TranslateResponse)
async def translate_file(job_id: str, background_tasks: BackgroundTasks, request: TranslateRequest = None):
    """Lance le traitement en arrière-plan."""
    if job_id not in uploaded_files:
        raise HTTPException(status_code=404, detail="Fichier non trouvé")

    # Ajouter le nom personnalisé au job_id data
    if request and request.custom_name:
        uploaded_files[job_id]["custom_name"] = request.custom_name.strip()

    # Run in the background
    background_tasks.add_task(translate_file_background, job_id)

    return {
        "job_id": job_id,
        "status": "started",
        "message": "Traitement lancé en arrière-plan",
        "status_url": f"/api/status/{job_id}",
    }
