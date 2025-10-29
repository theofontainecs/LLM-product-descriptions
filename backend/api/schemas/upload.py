"""Pydantic schemas for file upload responses."""

from pydantic import BaseModel


class UploadResponse(BaseModel):
    """Response model for file upload requests."""

    job_id: str
    filename: str
    rows: int
    columns: list[str]
    message: str
