"""Job status tracking route handlers."""

from datetime import datetime

from fastapi import APIRouter, HTTPException

from ..api_utils import job_status, uploaded_files
from ..schemas.status import StatusResponse
from ..api_utils import uploaded_files
from utils.status_utils import job_status

router = APIRouter()


@router.get("/status/{job_id}", response_model=StatusResponse)
async def get_job_status(job_id: str):
    """Get the status of a job by job ID for tracking progress."""
    if job_id not in job_status:
        raise HTTPException(status_code=404, detail="Job non trouvé")

    status = job_status[job_id]

    if job_id in uploaded_files:
        file_info = uploaded_files[job_id]
        if file_info.get("processed_files", {}).get("main"):
            status["status"] = "completed"

    return {
        "status": status.get("status", "unknown"),
        "progress": status.get("progress", None),
        "message": status.get("message", ""),
        "job_id": job_id,
        "last_update": status.get("last_update", datetime.now().isoformat()),
    }
