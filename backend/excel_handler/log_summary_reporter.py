"""Summary and reporting module for Excel processing.

Handles translation summaries, metrics, and token usage reporting.
"""

from typing import Any

from logging_config import get_logger
import pandas as pd

logger = get_logger(__name__)


def print_translation_summary(results: list[dict[str, Any]]) -> None:
    """Print a summary of translation results."""
    total = len(results)
    success = len([r for r in results if r["status"] == "success"])
    compared = len([r for r in results if r["status"] == "compared"])
    errors = len([r for r in results if r["status"] == "error"])
    no_source = len([r for r in results if r["status"] == "no_source"])
    skipped_existing = len([r for r in results if r["status"] == "skipped_existing"])

    logger.info("=" * 50)
    logger.info("TRANSLATION SUMMARY")
    logger.info("=" * 50)
    logger.info(f"Total requests: {total}")
    logger.info(f"New translations: {success} ({success / total * 100:.1f}%)")
    logger.info(f"Compared with reference: {compared} ({compared / total * 100:.1f}%)")
    logger.info(
        f"Skipped existing: {skipped_existing} ({skipped_existing / total * 100:.1f}%)"
    )
    logger.info(f"Errors: {errors} ({errors / total * 100:.1f}%)")
    logger.info(f"No source: {no_source} ({no_source / total * 100:.1f}%)")

    # Calculate total translation time
    total_translated = success + compared
    total_time = sum(
        r["translation_time"] for r in results if r["translation_time"] > 0
    )
    if total_time > 0:
        logger.info(f"Total translation time: {total_time:.2f} seconds")
        if total_translated > 0:
            logger.info(
                f"Average time per translation: {total_time / total_translated:.2f} seconds"
            )

    logger.info("=" * 50)


def compute_token_usage_summary(df: pd.DataFrame) -> dict[str, int | float]:
    """Compute summary statistics for token usage across all translations.

    Args:
        df: DataFrame with token usage columns

    Returns:
        Dictionary with token usage totals and statistics
    """
    token_columns = ["prompt_tokens", "completion_tokens", "total_tokens"]
    summary = {}

    for col in token_columns:
        if col in df.columns:
            # Convert to numeric, replacing any NaN with 0
            tokens = pd.to_numeric(df[col], errors="coerce").fillna(0)
            summary[f"total_{col}"] = int(tokens.sum())
            summary[f"mean_{col}"] = round(tokens.mean(), 2)
            summary[f"max_{col}"] = int(tokens.max())
            summary[f"min_{col}"] = int(tokens.min())

    # Add metadata
    summary["total_translations"] = len(df)
    summary["successful_translations"] = len(
        df[df["status"].isin(["success", "compared", "skipped_existing"])]
    )

    return summary


def create_summary_dict(results: list[dict[str, Any]]) -> dict[str, int]:
    """Create a summary dictionary from translation results."""
    return {
        "total": len(results),
        "success": len([r for r in results if r["status"] == "success"]),
        "compared": len([r for r in results if r["status"] == "compared"]),
        "errors": len([r for r in results if r["status"] == "error"]),
        "no_source": len([r for r in results if r["status"] == "no_source"]),
        "skipped_existing": len(
            [r for r in results if r["status"] == "skipped_existing"]
        ),
    }


def print_token_usage_summary(token_usage_summary: dict[str, int]) -> None:
    """Print a summary of token usage statistics."""
    logger.info("=" * 50)
    logger.info("TOKEN USAGE SUMMARY")
    logger.info("=" * 50)
    logger.info(f"Total API calls made: {token_usage_summary.get('api_calls_made', 0)}")
    logger.info(
        f"Total translations: {token_usage_summary.get('total_translations', 0)}"
    )
    logger.info(
        f"Skipped translations: {token_usage_summary.get('skipped_translations', 0)}"
    )
    logger.info(f"Total tokens used: {token_usage_summary.get('total_tokens', 0):,}")
    logger.info(f"Prompt tokens: {token_usage_summary.get('total_prompt_tokens', 0):,}")
    logger.info(
        f"Completion tokens: {token_usage_summary.get('total_completion_tokens', 0):,}"
    )

    # Calculate averages if API calls were made
    api_calls = token_usage_summary.get("api_calls_made", 0)
    if api_calls > 0:
        avg_total = token_usage_summary.get("total_tokens", 0) / api_calls
        avg_prompt = token_usage_summary.get("total_prompt_tokens", 0) / api_calls
        avg_completion = (
            token_usage_summary.get("total_completion_tokens", 0) / api_calls
        )
        logger.info(f"Average tokens per API call: {avg_total:.1f}")
        logger.info(f"Average prompt tokens per API call: {avg_prompt:.1f}")
        logger.info(f"Average completion tokens per API call: {avg_completion:.1f}")

    logger.info("=" * 50)
