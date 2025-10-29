"""LLM Judge API Module.

This module handles the LLM API calls for translation judgment.
Separates API concerns from metrics processing logic.
"""

import asyncio
import json
from typing import Any

from logging_config import get_logger
from tqdm.asyncio import tqdm

from llm_calls.retry_logic import TranslationRetryHandler
from llm_calls.translation_system import TranslationLiteLLMClient
from utils import LLMApiConfigManager, PromptConfigManager
from utils.extract_column_name import extract_column_name

logger = get_logger(__name__)


class LLMJudgeAPI:
    """LLM Judge API handler - focuses only on API calls and prompt building.

    Does not handle DataFrame processing or metrics aggregation.
    """
    def __init__(self):
        """Initialize the LLM judge API system."""
        self.config_loader = PromptConfigManager()
        self.api_client = TranslationLiteLLMClient()

        # Initialize retry handler and config
        self.llm_api_config = LLMApiConfigManager()
        retry_config = self.llm_api_config.get_retry_config()
        self.retry_handler = TranslationRetryHandler(retry_config)

    async def __aenter__(self):
        """Async context manager entry."""
        await self.api_client.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.api_client.__aexit__(exc_type, exc_val, exc_tb)

    def build_judge_prompt(
        self,
        french_source: str,
        english_source: str,
        hypothesis: str,
        target_lang: str,
        column_name: str,
    ) -> tuple[str, str]:
        """Build the complete judge prompt.

        Returns:
            Tuple of (system_content, user_content)
        """
        general_column_name = extract_column_name(column_name)
        # Get examples for the specific language and column
        french_example, english_example, expected_translation = (
            self.config_loader.get_example_for_language(
                target_lang, general_column_name
            )
        )  # TODO sanitize this input with the parsed column_name

        # Get country-specific rules
        country_rules = self.config_loader.get_country_criteria_for_language(
            target_lang
        )

        # Load the judge prompt template
        judge_config = self.config_loader.get_llm_judge()
        system_template = judge_config.get("translation_review_prompt", {}).get(
            "system", ""
        )
        user_template = judge_config.get("translation_review_prompt", {}).get(
            "user", ""
        )

        # Build system content
        system_content = system_template.format(
            country_rules=country_rules,
            french_example=french_example,
            english_example=english_example,
            expected_translation=expected_translation,
            target_language=target_lang,
        )

        # Build user content with the actual translation to judge
        user_content = user_template.format(
            french_source=french_source,
            english_source=english_source,
            candidate_translation=hypothesis,
            target_language=target_lang,
        )
        return system_content, user_content

    async def call_llm_judge_batch(
        self, translation_requests: list[dict[str, Any]], batch_size: int = None
    ) -> list[dict[str, Any]]:
        """Make multiple LLM judge API calls using concurrent processing.

        Args:
            translation_requests: List of request dictionaries
            batch_size: Optional batch size override

        Returns:
            List of judgment results
        """
        if not translation_requests:
            return []

        # Get batch size from config if not provided
        if batch_size is None:
            batch_size = self.llm_api_config.get_llm_judge_config().get("batch_size", 1)

        # If batch_size is 1, use sequential processing with progress bar
        if batch_size <= 1:
            logger.info(
                f"Processing {len(translation_requests)} API calls sequentially"
            )
            results = []

            # Use tqdm for progress tracking
            for req in tqdm(
                translation_requests, desc="LLM Judge API calls", unit="requests"
            ):
                result = await self._call_single_translation(req)
                results.append(result)
            return results

        results = []

        # Calculate total batches for progress tracking
        total_batches = (len(translation_requests) + batch_size - 1) // batch_size

        # Use tqdm to track batch progress
        batch_progress = tqdm(
            range(0, len(translation_requests), batch_size),
            desc="LLM Judge API batches",
            unit="batches",
            total=total_batches,
        )

        for i in batch_progress:
            batch = translation_requests[i: i + batch_size]
            batch_num = i // batch_size + 1

            # Update progress description with current batch info
            batch_progress.set_description(
                f"LLM Judge batch {batch_num}/{total_batches} ({len(batch)} requests)"
            )

            # Create tasks for concurrent processing
            tasks = [self._call_single_translation(req) for req in batch]

            # Execute batch concurrently
            try:
                batch_results = await asyncio.gather(*tasks, return_exceptions=True)

                # Process results and handle exceptions
                for req, result in zip(batch, batch_results, strict=False):
                    if isinstance(result, Exception):
                        logger.error(
                            f"Error in batch API call for row {req.get('row_idx', 'unknown')}: {result}"
                        )
                        results.append(
                            {
                                "judge_overall_quality": "",
                                "judge_feedback": "",
                                "judge_error": f"Batch API error: {str(result)}",
                                "config_info": "batch_processed",
                                "row_idx": req.get("row_idx"),
                            }
                        )
                    else:
                        # Append structured result with row_idx
                        response = json.loads(result.get("raw_response", ""))
                        results.append(
                            {
                                "judge_overall_quality": response.get(
                                    "Overall Quality", "failed"
                                ),
                                "judge_feedback": response.get("Feedback", ""),
                                "judge_error": "",
                                "config_info": result.get(
                                    "config_info", "batch_processed"
                                ),
                                "row_idx": req.get("row_idx"),
                            }
                        )

            except Exception as e:
                logger.error(f"Batch API processing failed: {e}")
                # Set error for all requests in batch
                for req in batch:
                    results.append(
                        {
                            "judge_overall_quality": "",
                            "judge_feedback": "",
                            "judge_error": f"Batch API failed: {str(e)}",
                            "row_idx": req.get("row_idx"),
                        }
                    )

        batch_progress.close()
        logger.info(f"Batch API calls completed: {len(results)} results")
        return results

    async def _call_single_translation(self, req: dict[str, Any]) -> dict[str, Any]:
        """Make a single translation API call from a request dictionary.

        Args:
            req: Dictionary with translation request data

        Returns:
            API result dictionary
        """
        row_idx = req.get("row_idx")

        try:
            system_content, user_content = self.build_judge_prompt(
                req["french_source"],
                req["english_source"],
                req["hypothesis"],
                req["target_lang"],
                req["column_name"],
            )

            # Call the LLM with retry handler
            (
                translation,
                config_info,
                token_usage,
            ) = await self.retry_handler.retry_translation(
                self.api_client.translate,
                system_content,
                user_content,
                target_language=req["target_lang"],
                row_idx=row_idx if row_idx is not None else -1,
                target_lang=req["target_lang"],
            )

            # Return structured result with row_idx
            return {
                "raw_response": translation,
                "error": None,
                "config_info": config_info,
                "token_usage": token_usage,
                "row_idx": row_idx,
            }

        except Exception as e:
            logger.error(f"Error in single translation call for row {row_idx}: {e}")
            return {
                "raw_response": "",
                "error": str(e),
                "config_info": None,
                "token_usage": None,
                "row_idx": row_idx,
            }
