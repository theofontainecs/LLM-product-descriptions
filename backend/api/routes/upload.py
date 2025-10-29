"""File upload route handlers."""

import os
import tempfile
import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile
import pandas as pd

from ..api_utils import uploaded_files
from ..schemas.upload import UploadResponse

router = APIRouter()


@router.post("/upload-excel", response_model=UploadResponse)
async def upload_excel(file: UploadFile = File(...)):
    """Upload an Excel file and return its information."""
    # Verify the file format
    if not file.filename.endswith((".xlsx")):
        raise HTTPException(status_code=400, detail="Format non supporté")

    # Generate a unique job ID for this upload
    job_id = str(uuid.uuid4())

    try:
        # Create a temporary directory to store the uploaded file
        temp_dir = tempfile.mkdtemp()
        input_path = os.path.join(temp_dir, file.filename)

        # Save the uploaded file to the temporary directory
        with open(input_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        df = pd.read_excel(input_path)

        # Store file metadata in the uploaded_files dictionary
        # This simulates a database or persistent storage
        uploaded_files[job_id] = {
            "filename": file.filename,
            "path": input_path,
            "rows": len(df),
            "columns": list(df.columns),
            "processed_files": {
                "main": None,  # Pour translations_completed.xlsx
                "detailed": None,  # Pour translation_completed_detailed_results.xlsx
            },
        }

        return {
            "job_id": job_id,
            "filename": file.filename,
            "rows": len(df),
            "columns": list(df.columns),
            "message": "Fichier uploadé avec succès",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur d'upload: {str(e)}")
