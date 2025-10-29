"""Pydantic schemas for job status responses."""

from datetime import datetime

from pydantic import BaseModel


class StatusResponse(BaseModel):
    """Response model for job status requests."""

    status: str
    progress: int
    message: str
    job_id: str
    last_update: str = (
        datetime.now().isoformat()
    )  # Default to current time in ISO format
    files: list[str] = []  # List of files associated with the job, if any
