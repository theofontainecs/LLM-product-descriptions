from pydantic import BaseModel, field_validator
from typing import List, Dict, Literal
from datetime import datetime


class GlossaryEntry(BaseModel):
    language: str
    category: str
    english_version: str
    target_version: str
    status: Literal["pending", "approved", "rejected"] = "pending"

    @field_validator("status")
    @classmethod
    def validate_status(cls, v):
        allowed = {"pending", "approved", "rejected"}
        if v not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        return v


class Glossary(BaseModel):
    language: str
    glossary: Dict[str, List[GlossaryEntry]]
