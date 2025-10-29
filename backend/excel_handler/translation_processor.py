"""Translation processing module.

Handles the core translation logic and orchestration.
"""

import asyncio
import time
from typing import Any, Dict, List, Optional

from logging_config import get_logger
import pandas as pd

from llm_calls import TranslationSystem
from utils.extract_column_name import extract_column_name
from logging_config import get_logger

from utils.status_utils import update_status

logger = get_logger(__name__)


class TranslationProcessor:
    """Handles translation processing operations."""

    def __init__(self, periodic_save_interval: int = 10):
        """Initialize the TranslationProcessor with a periodic save interval."""
        self.translation_system = TranslationSystem()
        self.periodic_save_interval = (
            periodic_save_interval  # Save every N completed translations
        )
        self.completed_results = []
        self.output_file_path = None
        self.current_progress = 0
        self.total_translations = 0

    def set_output_file_path(self, output_file: str):
        """Set the output file path for periodic saving."""
        self.output_file_path = output_file

    def reset_results_tracking(self):
        """Reset the results tracking for a new translation job."""
        self.completed_results = []
        self.current_progress = 0
        self.total_translations = 0

    async def save_results_periodically(self, force_save: bool = False):
        """Save results periodically if threshold is reached or force_save is True."""
        if not self.output_file_path:
            logger.warning("No output file path set for periodic saving")
            return

        if not self.completed_results:
            return

        should_save = (
            force_save or len(self.completed_results) >= self.periodic_save_interval
        )

        if should_save:
            from excel_handler.output_handling import save_periodic_results

            # Calculate iteration number based on completed results
            iteration = len(self.completed_results) // self.periodic_save_interval + 1

            saved_path = save_periodic_results(
                self.completed_results, self.output_file_path, iteration
            )

            if saved_path:
                logger.info(
                    f"Periodic save completed: {len(self.completed_results)} results saved"
                )

    async def __aenter__(self):
        """Async context manager entry."""
        await self.translation_system.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.translation_system.__aexit__(exc_type, exc_val, exc_tb)

    def get_source_text(
        self, row: pd.Series, source_columns: list[str], target_column: str = None
    ) -> tuple[str | None, str | None]:
        """Extract French and English source text from a row for a specific target column."""
        french_text = None
        english_text = None

        if target_column:
            # Extract base name from target column (e.g., "composition" from "composition-ja_JP")
            base_name = target_column.split("-")[0]

            # Look for matching source columns for this specific base name
            relevant_source_columns = [
                col for col in source_columns if col.startswith(base_name + "-")
            ]

            for col in relevant_source_columns:
                if pd.notna(row.get(col)):
                    text = str(row[col]).strip()
                    if text:
                        if "fr_FR" in col or "french" in col.lower():
                            french_text = text
                        elif "en_US" in col or "english" in col.lower():
                            english_text = text

        return french_text, english_text

    async def process_single_translation_async(
        self,
        semaphore,
        row,
        idx,
        source_columns,
        target_column,
        target_language,
        retranslate_existing=False,
        job_id: Optional[str] = None,
    ):
        """Processes a single translation asynchronously, controlled by a semaphore."""
        async with semaphore:
            result = {
                "article_code": row.get("code", ""),
                "row_index": idx,
                "target_column": target_column,
                "target_language": target_language,
                "source_french": "",
                "source_english": "",
                "existing_translation": "",
                "new_translation": "",
                "status": "",
                "error_message": "",
                "translation_time": 0,
                "token_usage": {},
                "used_glossary_terms": [],
            }

            try:
                french_text, english_text = self.get_source_text(
                    row, source_columns, target_column
                )
                result.update(
                    {
                        "source_french": french_text or "",
                        "source_english": english_text or "",
                        "existing_translation": (
                            str(row.get(target_column, ""))
                            if pd.notna(row.get(target_column))
                            else ""
                        ),
                    }
                )
                status = "processing"

                # Update progress based on current position
                progress = (
                    int((self.current_progress / self.total_translations) * 100)
                    if self.total_translations > 0
                    else 0
                )
                message = f"Processing row {idx + 1} for {target_column} ({target_language}) - {self.current_progress}/{self.total_translations}"

                if job_id:
                    update_status(job_id, status, progress, message)

                if not french_text and not english_text:
                    result["status"] = "no_source"
                    return result

                # Check if we should skip existing translations
                existing_translation = result["existing_translation"]
                if (
                    not retranslate_existing
                    and existing_translation
                    and existing_translation.strip()
                ):
                    # Even for skipped translations, track glossary terms that would have been used
                    from glossary.in_prompt_glossary import (
                        get_relevant_glossary_words,
                    )

                    source_text = english_text or french_text
                    if source_text:
                        result["used_glossary_terms"] = get_relevant_glossary_words(
                            source_text, target_language
                        )

                    result["status"] = "skipped_existing"
                    result["new_translation"] = (
                        existing_translation  # Keep the existing translation
                    )
                    result[
                        "token_usage"
                    ] = {}  # No tokens used for skipped translations
                    return result

                start_time = time.time()
                # Extract the base column name for few-shot example selection
                base_column_name = extract_column_name(target_column)
                (
                    translation,
                    _,
                    token_usage,
                    used_glossary_terms,
                ) = await self.translation_system.translate_text(
                    french_text or "",
                    english_text or "",
                    target_language,
                    base_column_name,
                    idx,
                    existing_translation=existing_translation,
                    retranslate_existing=retranslate_existing,
                )
                end_time = time.time()

                result.update(
                    {
                        "new_translation": translation,
                        "status": "success",
                        "translation_time": end_time - start_time,
                        "token_usage": token_usage,
                        "used_glossary_terms": used_glossary_terms,
                    }
                )
                return result

            except Exception as e:
                result["status"] = "error"
                result["error_message"] = str(e)
                logger.error(
                    f"Error translating row {idx} for {target_column}: {str(e)}"
                )
                return result
            finally:
                # Update progress counter
                self.current_progress += 1
                # Track completed result for periodic saving
                self.completed_results.append(result)

                # Update API progress using current position
                progress = (
                    int((self.current_progress / self.total_translations) * 100)
                    if self.total_translations > 0
                    else 0
                )
                status = "processing"
                message = f"Completed {self.current_progress}/{self.total_translations} translations ({progress}%)"

                # Update status for API
                if job_id:
                    update_status(job_id, status, progress, message)

                logger.info(f"Progress: {self.current_progress}/{self.total_translations} ({progress}%)")

                # Save results periodically
                await self.save_results_periodically()

    async def process_excel_translations(
        self,
        df: pd.DataFrame,
        source_columns: list[str],
        target_languages: dict[str, str],
        batch_size: int = 10,  # Concurrency limit
        retranslate_existing: bool = False,  # Whether to retranslate existing translations
        job_id: Optional[str] = None,  # Optional job ID for tracking
    ) -> List[Dict[str, Any]]:
        """Process all translations concurrently with a semaphore."""
        # Reset results tracking for this job
        self.reset_results_tracking()

        all_requests = []
        for idx, row in df.iterrows():
            for target_column, target_language in target_languages.items():
                all_requests.append((row, idx, target_column, target_language))

        total_translations = len(all_requests)
        self.total_translations = total_translations
        logger.info(
            f"Processing {total_translations} translations for {len(df)} products with "
            f"concurrency limit {batch_size}..."
        )

        semaphore = asyncio.Semaphore(batch_size)

        tasks = [
            self.process_single_translation_async(
                semaphore,
                row,
                idx,
                source_columns,
                t_col,
                t_lang,
                retranslate_existing,
                job_id=job_id,
            )
            for row, idx, t_col, t_lang in all_requests
        ]

        results = await asyncio.gather(*tasks)

        # Final status update for completed translation job
        if job_id:
            update_status(
                job_id,
                "completed",
                100,
                f"Translation completed: {total_translations} translations processed",
            )

        # Final save of any remaining results
        await self.save_results_periodically(force_save=True)

        return results

    def save_translation_log(self, output_file: str) -> str | None:
        """Save translation log and return file path."""
        return self.translation_system.save_translation_log(output_file)

    def get_token_usage_summary(self) -> dict[str, int]:
        """Get a summary of token usage from completed results."""
        total_prompt_tokens = 0
        total_completion_tokens = 0
        total_tokens = 0
        api_calls_made = 0

        for result in self.completed_results:
            token_usage = result.get("token_usage", {})
            # Only count results that actually used tokens (made API calls)
            if token_usage and any(token_usage.values()):
                total_prompt_tokens += token_usage.get("prompt_tokens", 0)
                total_completion_tokens += token_usage.get("completion_tokens", 0)
                total_tokens += token_usage.get("total_tokens", 0)
                api_calls_made += 1

        return {
            "total_prompt_tokens": total_prompt_tokens,
            "total_completion_tokens": total_completion_tokens,
            "total_tokens": total_tokens,
            "api_calls_made": api_calls_made,
            "total_translations": len(self.completed_results),
            "skipped_translations": len(self.completed_results) - api_calls_made,
        }
