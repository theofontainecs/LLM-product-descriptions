"""Output handling utilities for saving and updating translation results and Excel files."""

from pathlib import Path
from typing import Any

from logging_config import get_logger
import pandas as pd

from excel_handler.input_validation import validate_translation_result

logger = get_logger(__name__)


def save_periodic_results(
    results: list[dict[str, Any]], output_file: str, iteration: int = None
) -> str:
    """Save results periodically to the same directory as the main output file.

    Args:
        results: List of translation results to save
        output_file: Path to the main output file
        iteration: Optional iteration number for unique naming

    Returns:
        Path to the saved periodic file
    """
    if not results:
        logger.warning("No results to save for periodic checkpoint")
        return None

    try:
        # Save directly to the output file path
        periodic_file_path = Path(output_file)

        # Create output DataFrame from current results
        output_df = create_output_dataframe(results)

        # Save to Excel
        output_df.to_excel(periodic_file_path, index=False)

        logger.info(
            f"Periodic results saved to: {periodic_file_path} ({len(results)} results)"
        )
        return str(periodic_file_path)

    except Exception as e:
        logger.error(f"Error saving periodic results: {str(e)}")
        return None


def create_output_dataframe(results: list[dict[str, Any]]) -> pd.DataFrame:
    """Create output DataFrame from translation results."""
    output_data = []
    invalid_results = 0

    for result in results:
        # Validate the result before adding to output
        if not validate_translation_result(result):
            invalid_results += 1
            continue

        # Create a clean, sanitized output structure
        token_usage = result.get("token_usage", {})

        # Format glossary terms for display
        used_glossary_terms = result.get("used_glossary_terms", [])
        glossary_terms_str = ""
        if used_glossary_terms:
            # Format as "english_term -> target_term; english_term2 -> target_term2"
            formatted_terms = [
                f"{en_term} -> {target_term}"
                for en_term, target_term in used_glossary_terms
            ]
            glossary_terms_str = "; ".join(formatted_terms)

        output_data.append(
            {
                "article_code": result["article_code"],
                "row_index": result["row_index"],
                "target_column": result["target_column"],
                "target_language": result["target_language"],
                "source_french": result["source_french"],
                "source_english": result["source_english"],
                "reference_translation": result["existing_translation"],
                "model_translation": result["new_translation"],
                "used_glossary_terms": glossary_terms_str,
                "status": result["status"],
                "error_message": result["error_message"],
                "translation_time": result["translation_time"],
                "prompt_tokens": token_usage.get("prompt_tokens", 0),
                "completion_tokens": token_usage.get("completion_tokens", 0),
                "total_tokens": token_usage.get("total_tokens", 0),
            }
        )

    if invalid_results > 0:
        logger.warning(f"Excluded {invalid_results} invalid results from output")

    return pd.DataFrame(output_data)


def update_original_dataframe(
    original_df: pd.DataFrame, results: list[dict[str, Any]]
) -> pd.DataFrame:
    """Update the original DataFrame with new translations."""
    updated_df = original_df.copy()

    for result in results:
        if result["status"] in ["success", "compared"] and result["new_translation"]:
            row_idx = result["row_index"]
            target_column = result["target_column"]

            if target_column in updated_df.columns:
                updated_df.at[row_idx, target_column] = result["new_translation"]

    return updated_df


def save_excel_outputs(
    updated_df: pd.DataFrame,
    output_df: pd.DataFrame,
    output_file: str,
    translation_log_path: str = None,
) -> dict[str, str]:
    """Save all Excel outputs and return file paths."""
    file_paths = {}

    try:
        # Save updated original file
        updated_df.to_excel(output_file, index=False)
        file_paths["main_output"] = output_file
        logger.info(f"Updated translations saved to: {output_file}")

        # Save detailed results
        detailed_file = output_file.replace(".xlsx", "_detailed_results.xlsx")
        output_df.to_excel(detailed_file, index=False)
        file_paths["detailed_results"] = detailed_file
        logger.info(f"Detailed results saved to: {detailed_file}")

        # Add translation log if provided
        if translation_log_path:
            file_paths["translation_log"] = translation_log_path

        return file_paths

    except Exception as e:
        logger.error(f"Error saving Excel files: {str(e)}")
        return file_paths


def generate_output_paths(output_file: str) -> dict[str, str]:
    """Generate all output file paths based on the main output file."""
    base_name = output_file.replace(".xlsx", "")

    return {
        "main_output": output_file,
        "detailed_results": f"{base_name}_detailed_results.xlsx",
        "metrics_file": f"{base_name}_mean_metrics.yaml",
    }
