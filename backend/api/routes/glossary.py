from fastapi import APIRouter, HTTPException, Body
from api.schemas.glossary import Glossary, GlossaryEntry
from utils.glossary import load_glossary_from_excel, save_glossary_to_excel
import logging
import os
import pandas as pd
router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/glossary", response_model=dict)
async def get_glossary_languages_and_categories():
    """Get all available languages and their categories (sheet names)."""

    glossary_dir = os.path.join("data", "glossary")
    result = {}
    if not os.path.exists(glossary_dir):
        raise HTTPException(status_code=404, detail="Glossary directory not found")
    for fname in os.listdir(glossary_dir):
        if fname.startswith("glossary_") and fname.endswith("_clean.xlsx"):
            # Extract language from filename
            parts = fname.split("_")
            if len(parts) < 3:
                continue
            lang = parts[1]
            try:
                file_path = os.path.join(glossary_dir, fname)
                excel_data = pd.read_excel(file_path, sheet_name=None)
                categories = list(excel_data.keys())
                result[lang] = categories
            except Exception as e:
                logger.error(f"Error reading {fname}: {e}")
                continue

    # obtenir ici le nombre pending etc
    return result


@router.get("/glossary/{language}", response_model=Glossary)
async def get_glossary(language: str):
    """Get glossary for a specific language"""
    try:
        glossary_data = load_glossary_from_excel(language)
        return Glossary(language=language, glossary=glossary_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/glossary/{language}/{category}", response_model=list)
async def get_glossary_category(language: str, category: str):
    """Get all entries for a specific language and category in the glossary"""
    try:
        glossary_data = load_glossary_from_excel(language)
        if category not in glossary_data:
            raise HTTPException(status_code=404, detail="Category not found")
        return glossary_data[category]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/glossary/{language}/{category}")
async def add_glossary_entry(
    language: str, category: str, english_version: str, target_version: str
):
    """Add a new entry to the glossary and save to Excel"""
    try:
        # Load current glossary data
        glossary_data = load_glossary_from_excel(language)

        # Check if category exists - only allow adding to existing categories
        if category not in glossary_data:
            raise HTTPException(
                status_code=400,
                detail="Cette catégorie n'existe pas. Vous ne pouvez ajouter des entrées que dans les catégories existantes.",
            )

        # Check if entry already exists
        existing_entry = next(
            (
                e
                for e in glossary_data[category]
                if e.english_version == english_version
            ),
            None,
        )
        if existing_entry:
            raise HTTPException(
                status_code=400, detail="Entry with this English version already exists"
            )

        new_entry = GlossaryEntry(
            language=language,
            category=category,
            english_version=english_version,
            target_version=target_version,
        )

        glossary_data[category].append(new_entry)

        # Save to Excel file
        save_glossary_to_excel(language, glossary_data)

        return {
            "success": True,
            "message": "Entry added successfully and saved to Excel",
            "entry": new_entry,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/glossary/{language}/{category}")
async def update_glossary_entry(
    language: str,
    category: str,
    old_english_version: str,
    new_english_version: str = None,
    new_target_version: str = None,
):
    """Update an existing glossary entry and save to Excel"""
    try:
        glossary_data = load_glossary_from_excel(language)

        if category not in glossary_data:
            raise HTTPException(status_code=404, detail="Category not found")

        entry = next(
            (
                e
                for e in glossary_data[category]
                if e.english_version == old_english_version
            ),
            None,
        )
        if not entry:
            raise HTTPException(status_code=404, detail="Entry not found")

        if new_english_version:
            entry.english_version = new_english_version
        if new_target_version:
            entry.target_version = new_target_version

        # Save to Excel file
        save_glossary_to_excel(language, glossary_data)

        return {
            "success": True,
            "message": "Entry updated successfully and saved to Excel",
            "entry": entry,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/glossary/{language}/{category}/{english_version}/status")
async def patch_glossary_entry_status(
    language: str,
    category: str,
    english_version: str,
    new_status: str = Body(..., embed=True),
):
    """Update only the status of a glossary entry and save to Excel"""
    try:
        glossary_data = load_glossary_from_excel(language)
        if category not in glossary_data:
            raise HTTPException(status_code=404, detail="Category not found")
        entry = next(
            (
                e
                for e in glossary_data[category]
                if e.english_version == english_version
            ),
            None,
        )
        if not entry:
            raise HTTPException(status_code=404, detail="Entry not found")
        entry.status = new_status
        save_glossary_to_excel(language, glossary_data)
        return {
            "success": True,
            "message": "Status updated successfully and saved to Excel",
            "entry": entry,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/glossary/{language}/{category}")
async def delete_glossary_entry(language: str, category: str, english_version: str):
    """Delete a glossary entry and save to Excel"""
    try:
        glossary_data = load_glossary_from_excel(language)

        if category not in glossary_data:
            raise HTTPException(status_code=404, detail="Category not found")

        entry = next(
            (
                e
                for e in glossary_data[category]
                if e.english_version == english_version
            ),
            None,
        )
        if not entry:
            raise HTTPException(status_code=404, detail="Entry not found")

        glossary_data[category].remove(entry)

        # If category is empty, remove it from the dictionary
        if not glossary_data[category]:
            del glossary_data[category]

        # Save to Excel file
        save_glossary_to_excel(language, glossary_data)

        return {
            "success": True,
            "message": "Entry deleted successfully and saved to Excel",
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
