"""Utility for extracting column names from data sources."""


def extract_column_name(target_column: str) -> str:
    """Extract the base column name from a target column string.

    Examples:
        'composition-ja_JP' -> 'composition'
        'models_wears-ko_KR' -> 'model_wears'
        'ecommerce_description-fr_FR-ecommerce' -> 'description'
        'care_label_ecomm-es_ES-ecommerce' -> 'care_label'
        'product_subtitle-ja_JP' -> 'product_subtitle'
        'fit_sizing_ecomm-de_DE-ecommerce' -> 'fit_sizing'

    Args:
        target_column: Full target column name

    Returns:
        Base column name that matches YAML sections
    """
    # Remove language codes and ecommerce suffixes
    base_name = target_column.split("-")[0]

    # Handle special cases for ecommerce columns
    if base_name.startswith("ecommerce_"):
        base_name = base_name.replace("ecommerce_", "")
    elif base_name.endswith("_ecomm"):
        base_name = base_name.replace("_ecomm", "")

    # Handle special case: models_wears -> model_wears (plural to singular)
    if base_name == "models_wears":
        base_name = "model_wears"

    return base_name
