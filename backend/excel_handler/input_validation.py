"""Input validation module for Excel processing.

Handles file validation, Excel loading, and column validation.
"""

import os

from logging_config import get_logger
import pandas as pd

logger = get_logger(__name__)


def validate_input_file(input_file: str) -> bool:
    """Validate the input file exists and is an Excel file."""
    if not os.path.exists(input_file):
        logger.error(f"Input file '{input_file}' does not exist")
        return False

    if not input_file.endswith((".xlsx", ".xls")):
        logger.error("Input file must be an Excel file (.xlsx or .xls)")
        return False

    return True


def validate_required_columns(df: pd.DataFrame) -> bool:
    """Validate that the required columns exist in the DataFrame."""
    required_columns = ["code"]
    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        logger.error(f"Missing required columns: {missing_columns}")
        return False

    return True


def load_excel_file(input_file: str) -> pd.DataFrame | None:
    """Load Excel file and return DataFrame."""
    try:
        logger.info(f"Loading Excel file: {input_file}")
        df = pd.read_excel(input_file)
        logger.info(f"Loaded {len(df)} rows from Excel file")
        return df
    except Exception as e:
        logger.error(f"Error loading Excel file: {str(e)}")
        return None


def validate_translation_result(result: dict) -> bool:
    """Validate that translation result has proper data alignment."""
    # Check basic required fields
    required_fields = ["article_code", "row_index", "target_column", "target_language"]
    for field in required_fields:
        if field not in result or result[field] is None:
            logger.warning(
                f"Missing required field: {field} in result for row {result.get('row_index', 'unknown')}"
            )
            return False

    # Check that we have either source text
    if not result.get("source_french") and not result.get("source_english"):
        logger.warning(
            f"No source text found for row {result.get('row_index', 'unknown')}"
        )
        return False

    # Check that target language and target column are aligned
    target_lang = result.get("target_language", "").lower()
    target_col = result.get("target_column", "").lower()

    # Basic alignment check - target column should contain target language
    if target_lang not in target_col:
        logger.warning(
            f"Potential mismatch: target_language '{target_lang}' not in target_column '{target_col}' for row {result.get('row_index', 'unknown')}"
        )

    return True
