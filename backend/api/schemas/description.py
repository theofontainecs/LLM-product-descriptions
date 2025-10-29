"""Pydantic schemas for description generation responses."""

from datetime import datetime

from pydantic import BaseModel


class DescriptionResponse(BaseModel):
    """Response model for description generation requests."""

    job_id: str
    status: str
    message: str
    description: str = None  # Optional field for the description of the job
    files: list[str] = []  # List of file URLs or paths associated with the job
    last_update: str = (
        datetime.now().isoformat()
    )  # Default to current time in ISO format
