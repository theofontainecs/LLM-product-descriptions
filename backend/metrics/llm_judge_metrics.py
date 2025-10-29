"""LLM judge metrics for evaluating translation quality."""

from logging_config import get_logger
import pandas as pd
from tqdm.asyncio import tqdm

from utils import LLMApiConfigManager
from .llm_judge_api import LLMJudgeAPI

logger = get_logger(__name__)

# UI configuration for progress bars
SHOW_PROGRESS = True
PROGRESS_UPDATE_INTERVAL = 10


class LLMJudgeMetricsProcessor:
    """LLM Judge metrics processor - handles DataFrame processing and metric addition."""
    def __init__(self):
        """Initialize the metrics processor."""
        self.config_manager = LLMApiConfigManager()

    async def process_dataframe(
        self, df: pd.DataFrame, batch_size: int = None
    ) -> pd.DataFrame:
        """Process DataFrame rows for LLM judge metrics.

        Args:
            df: DataFrame with translation data
            batch_size: Optional batch size override

        Returns:
            DataFrame with LLM judge columns added
        """
        # Get batch size from config if not provided
        if batch_size is None:
            batch_size = self.config_manager.get_llm_judge_config().get("batch_size", 1)

        logger.info(f"Processing {len(df)} rows with batch_size: {batch_size}")

        # Prepare all requests with progress tracking
        translation_requests = []
        valid_indices = []

        with tqdm(
            df.iterrows(),
            desc="Preparing LLM judge requests",
            total=len(df),
            unit="rows",
        ) as pbar:
            for idx, row in pbar:
                # Extract row data
                new_translation = str(row.get("model_translation", "")).strip()
                source_french = str(row.get("source_french", "")).strip()
                source_english = str(row.get("source_english", "")).strip()
                target_lang = str(row.get("target_language", "")).strip()
                column_name = str(row.get("target_column", "")).strip()

                # Skip if we don't have the required data
                if not new_translation or not target_lang:
                    df.loc[idx, "llm_raw_response"] = (
                        "No translation or target language"
                    )
                    df.loc[idx, "llm_error"] = "Missing required data"
                    continue

                # Add to batch requests
                translation_requests.append(
                    {
                        "idx": idx,
                        "row_idx": idx,
                        "french_source": source_french,
                        "english_source": source_english,
                        "hypothesis": new_translation,
                        "target_lang": target_lang,
                        "column_name": column_name,
                    }
                )
                valid_indices.append(idx)

                # Update progress bar postfix
                pbar.set_postfix({"valid_requests": len(translation_requests)})

        if not translation_requests:
            logger.info("No valid translation requests found")
            return df

        # Process using LLM Judge API
        try:
            async with LLMJudgeAPI() as judge_api:
                logger.info(
                    f"Starting LLM judge API processing for {len(translation_requests)} requests"
                )
                results = await judge_api.call_llm_judge_batch(
                    translation_requests, batch_size
                )

            # Update DataFrame with results using tqdm
            computed_count = 0
            error_count = 0

            with tqdm(
                results, desc="Processing LLM judge results", unit="results"
            ) as pbar:
                for result in pbar:
                    idx = result.get("row_idx")
                    if idx is not None:
                        df.loc[idx, "judge_overall_quality"] = result.get(
                            "judge_overall_quality", ""
                        )
                        df.loc[idx, "judge_feedback"] = result.get("judge_feedback", "")
                        df.loc[idx, "judge_error"] = result.get("judge_error", "")

                        error = result.get("error")
                        if error:
                            df.loc[idx, "judge_error"] = error
                            error_count += 1
                            pbar.set_postfix(
                                {"errors": error_count, "success": computed_count}
                            )
                        else:
                            df.loc[idx, "judge_error"] = ""
                            computed_count += 1
                            pbar.set_postfix(
                                {"errors": error_count, "success": computed_count}
                            )

                        # Store additional metadata if needed
                        if "config_info" in result:
                            df.loc[idx, "judge_config_info"] = result["config_info"]
                        if "token_usage" in result:
                            df.loc[idx, "judge_token_usage"] = str(
                                result["token_usage"]
                            )

        except Exception as e:
            logger.error(f"Error in LLM judge API processing: {e}")
            # Set error for all valid indices
            for idx in valid_indices:
                df.loc[idx, "judge_overall_quality"] = ""
                df.loc[idx, "judge_error"] = f"API processing error: {str(e)}"
            computed_count = 0
            error_count = len(valid_indices)

        # Log summary
        logger.info("LLM judge processing completed:")
        logger.info(f"  Successfully computed: {computed_count} rows")
        logger.info(f"  Errors: {error_count} rows")
        logger.info(f"  Total processed: {len(df)} rows")

        return df


async def add_llm_judge_metrics_to_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Add LLM judge metrics to DataFrame using async API calls.

    This is the main function that external code should call.
    """
    llm_api_config_manager = LLMApiConfigManager()
    enable_judge = llm_api_config_manager.get_llm_judge_config().get(
        "enable_judge", False
    )

    if not enable_judge:
        logger.info("LLM judge metrics are disabled in configuration")
        return df

    # Initialize LLM judge columns
    df["judge_overall_quality"] = ""
    df["judge_feedback"] = ""
    df["judge_error"] = ""

    if len(df) == 0:
        logger.info("Empty DataFrame, skipping LLM judge metrics")
        return df

    # Initialize metrics processor
    processor = LLMJudgeMetricsProcessor()

    try:
        result_df = await processor.process_dataframe(df)

    except Exception as e:
        logger.error(f"LLM judge processing error: {e}")
        # Set error for all rows
        df["judge_overall_quality"] = ""
        df["judge_feedback"] = ""
        df["judge_error"] = f"Processing error: {str(e)}"
        result_df = df

    return result_df
