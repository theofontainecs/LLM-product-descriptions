"""Description generation route handlers."""

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Optional

from ..api_utils import process_generate_description_background, uploaded_files
from ..schemas.description import DescriptionResponse

router = APIRouter()


class DescriptionRequest(BaseModel):
    custom_name: Optional[str] = None


@router.post("/generate-description/{job_id}", response_model=DescriptionResponse)
async def generate_description(job_id: str, background_tasks: BackgroundTasks, request: DescriptionRequest = None):
    """Lance la génération de description en arrière-plan."""
    if job_id not in uploaded_files:
        raise HTTPException(status_code=404, detail="Fichier non trouvé")
    
    # Ajouter le nom personnalisé au job_id data
    if request and request.custom_name:
        uploaded_files[job_id]["custom_name"] = request.custom_name.strip()
    
    background_tasks.add_task(process_generate_description_background, job_id)
    return {
        "job_id": job_id,
        "status": "started",
        "message": "Génération de description lancée en arrière-plan",
        "status_url": f"/api/status/{job_id}",
    }
