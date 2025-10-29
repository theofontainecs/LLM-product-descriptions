"""Main orchestration module for Excel processing.

Coordinates all the modular components to process Excel translations.
"""

import os
import sys
from typing import Any, Dict, List
import warnings

from logging_config import get_logger

from excel_handler.input_validation import (
    load_excel_file,
    validate_input_file,
    validate_required_columns,
)
from excel_handler.log_summary_reporter import (
    create_summary_dict,
    print_token_usage_summary,
    print_translation_summary,
)
from excel_handler.output_handling import (
    create_output_dataframe,
    save_excel_outputs,
    update_original_dataframe,
)
from excel_handler.translation_processor import TranslationProcessor
from metrics import (
    add_llm_judge_metrics_to_dataframe,
    add_parallel_metrics_to_dataframe,
)
from utils import RunConfigManager

# Suppress ML library warnings early
warnings.filterwarnings("ignore", category=FutureWarning, module="torch")
warnings.filterwarnings("ignore", message=".*torch.distributed.reduce_op.*")

# Add the parent directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Initialize logging
logger = get_logger("excel_orchestrator")


class ExcelProcessor:
    """Main orchestrator for Excel translation processing."""

    def __init__(self):
        """Initialize the ExcelProcessor."""
        self.translation_processor = None

    async def __aenter__(self):
        """Async context manager entry."""
        self.translation_processor = TranslationProcessor()
        await self.translation_processor.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.translation_processor:
            await self.translation_processor.__aexit__(exc_type, exc_val, exc_tb)

    async def process_excel(
        self,
        input_file: str,
        output_file: str,
        source_columns: List[str],
        target_languages: Dict[str, str],
        job_id: str = None,
    ) -> Dict[str, Any]:
        """
        Args:
            input_file: Path to input Excel file
            output_file: Path to output Excel file
            source_columns: List of source column names (French/English)
            target_languages: Dict mapping target column names to language names

        Returns:
            Dictionary with processing results and file paths.
        """
        logger.info("Starting Excel translation process...")

        # Ensure translation processor is initialized
        if not self.translation_processor:
            return {
                "success": False,
                "error": "Translation processor not initialized. Use 'async with ExcelProcessor()' pattern.",
            }

        # Validate inputs
        if not validate_input_file(input_file):
            return {"success": False, "error": "Invalid input file"}

        # Load Excel file
        df = load_excel_file(input_file)
        if df is None:
            return {"success": False, "error": "Failed to load Excel file"}

        # Validate required columns
        if not validate_required_columns(df):
            return {"success": False, "error": "Missing required columns"}

        # Use target languages directly for processing
        logger.info(f"Processing target languages: {list(target_languages.keys())}")

        if not target_languages:
            return {
                "success": False,
                "error": "No target languages found for processing.",
            }

        # Load configuration and apply limits
        config_manager = RunConfigManager()
        config = config_manager.load_run_config()
        limit_products, retranslate_existing = config_manager.get_processing_limits(
            config
        )
        df, original_length = config_manager.apply_row_limiting(df, limit_products)

        # Get batching configuration for concurrency limit
        batching_config = config.get("batching", {})
        batch_size = batching_config.get("batch_size", 10)

        # Set output file path for periodic saving
        self.translation_processor.set_output_file_path(output_file)

        # Process translations
        results = await self.translation_processor.process_excel_translations(
            df,
            source_columns,
            target_languages,
            batch_size=batch_size,
            retranslate_existing=retranslate_existing,
            job_id=job_id,
        )

        # Create output DataFrame
        output_df = create_output_dataframe(results)

        # Add metrics if available
        try:
            output_df = add_parallel_metrics_to_dataframe(output_df)
        except Exception as e:
            logger.error(f"Error adding multiprocessed metrics to output: {e}")
        try:
            output_df = await add_llm_judge_metrics_to_dataframe(output_df)
        except Exception as e:
            logger.error(f"Error adding LLM judge metrics to output: {e}")

        # Update original DataFrame
        updated_df = update_original_dataframe(df, results)

        # Save translation log
        translation_log_path = self.translation_processor.save_translation_log(
            output_file
        )

        # Save outputs
        file_paths = save_excel_outputs(
            updated_df, output_df, output_file, translation_log_path
        )

        # Get and save token usage summary
        token_usage_summary = self.translation_processor.get_token_usage_summary()
        logger.info(f"Token usage summary: {token_usage_summary}")

        # Print summary
        print_translation_summary(results)

        # Print token usage summary
        print_token_usage_summary(token_usage_summary)

        # Print token usage summary
        print_token_usage_summary(token_usage_summary)

        return {
            "success": True,
            "results": results,
            "output_dataframe": output_df,
            "updated_dataframe": updated_df,
            "file_paths": file_paths,
            "log_file": file_paths.get("translation_log"),
            "summary": create_summary_dict(results),
            "token_usage_summary": token_usage_summary,
        }
