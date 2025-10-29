"""
Module pour gérer les statuts des jobs.
Créé pour éviter les imports circulaires.
"""

from datetime import datetime

# Variables globales pour stocker les statuts
job_status = {}


def update_job_status(job_id: str, status: str, progress: int, message: str):
    """Helper function to update job status with timestamp"""
    # S'assurer que progress est un entier
    progress = int(progress) if isinstance(progress, (int, float)) else None

    job_status[job_id] = {
        "status": status,
        "progress": progress,
        "message": message,
        "last_update": datetime.now().isoformat(),
    }


def get_job_status(job_id: str):
    """Get job status by ID"""
    return job_status.get(job_id)


def update_status(job_id: str, status: str, progress: int = 0, message: str = ""):
    """Alias pour update_job_status pour compatibilité"""
    # S'assurer que progress est un entier
    progress = int(progress) if isinstance(progress, (int, float)) else 0
    update_job_status(job_id, status, progress, message)
