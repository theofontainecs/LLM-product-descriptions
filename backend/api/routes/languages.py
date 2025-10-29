from fastapi import APIRouter, HTTPException
import os
import yaml
import pandas as pd

router = APIRouter()


@router.get("/languages")
def get_available_languages():
    # 1. Charger les langues et règles du fichier country_criteria.yaml
    criteria_path = os.path.join("config", "prompts", "country_criteria.yaml")
    with open(criteria_path, "r", encoding="utf-8") as f:
        country_criteria = yaml.safe_load(f)
    criteria_languages = set(country_criteria.keys())

    # 2. Chercher les fichiers glossary/glossary_{langue}_clean.xlsx
    glossary_dir = os.path.join("data", "glossary")
    languages_info = []
    if os.path.isdir(glossary_dir):
        for fname in os.listdir(glossary_dir):
            if fname.startswith("glossary_") and fname.endswith("_clean.xlsx"):
                lang = fname[len("glossary_") : -len("_clean.xlsx")]
                if lang in criteria_languages:
                    file_path = os.path.join(glossary_dir, fname)
                    try:
                        excel_data = pd.read_excel(file_path, sheet_name=None)
                        total_terms = 0
                        pending_terms = 0
                        approved_terms = 0
                        rejected_terms = 0
                        for sheet in excel_data.values():
                            total_terms += len(sheet)
                            # Support both 'status' and 'STATUS' columns
                            status_col = None
                            for col in sheet.columns:
                                if col.lower() == "status":
                                    status_col = col
                                    break
                            if status_col:
                                pending_terms += (sheet[status_col] == "pending").sum()
                                approved_terms += (
                                    sheet[status_col] == "approved"
                                ).sum()
                                rejected_terms += (
                                    sheet[status_col] == "rejected"
                                ).sum()
                        rules_list = country_criteria.get(lang, [])
                        if isinstance(rules_list, list):
                            rules = "\n".join(str(r) for r in rules_list)
                        else:
                            rules = str(rules_list)
                        languages_info.append(
                            {
                                "language": lang,
                                "total_terms": int(total_terms),
                                "pending_terms": int(pending_terms),
                                "approved_terms": int(approved_terms),
                                "rejected_terms": int(rejected_terms),
                                "rules": rules,
                            }
                        )
                    except Exception:
                        rules_list = country_criteria.get(lang, [])
                        if isinstance(rules_list, list):
                            rules = "\n".join(str(r) for r in rules_list)
                        else:
                            rules = str(rules_list)
                        languages_info.append(
                            {
                                "language": lang,
                                "total_terms": None,
                                "pending_terms": None,
                                "rules": rules,
                            }
                        )
    else:
        raise HTTPException(
            status_code=404, detail="Le dossier 'data/glossary' n'existe pas."
        )

    return {"languages": languages_info}
