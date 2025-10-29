"""Pydantic schemas for translation responses."""

from pydantic import BaseModel


class TranslateResponse(BaseModel):
    """Response model for translation requests."""

    job_id: str
    status: str
    message: str
    status_url: str
