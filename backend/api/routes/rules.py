from fastapi import APIRouter, HTTPException, Body
import os
import yaml

router = APIRouter()


@router.put("/rules/{language}")
def update_language_rules(language: str, rules: str = Body(..., embed=True)):
    """Update the translation rules for a given language in country_criteria.yaml"""
    criteria_path = os.path.join("config", "prompts", "country_criteria.yaml")
    if not os.path.exists(criteria_path):
        raise HTTPException(status_code=404, detail="country_criteria.yaml not found")
    with open(criteria_path, "r", encoding="utf-8") as f:
        country_criteria = yaml.safe_load(f)
    # Save as list if multi-line, else as string
    rules_list = [r.strip() for r in rules.split("\n") if r.strip()]
    country_criteria[language] = rules_list
    with open(criteria_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(country_criteria, f, allow_unicode=True, sort_keys=False)
    return {"success": True, "message": f"Rules updated for {language}"}
