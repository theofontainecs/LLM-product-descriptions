"""File used to run the translation process locally without a backend server.

User must specify the path to the configuration file with the `--config` argument.
"""

import argparse
import asyncio
import os
from pathlib import Path
import sys

from logging_config import (
    log_translation_end,
    log_translation_start,
    setup_logging,
    suppress_ml_warnings,  # Import the centralized warning suppression
)

from excel_handler import ExcelProcessor
from utils import ExcelConfigManager, YamlManager

# Apply centralized warning suppression early
suppress_ml_warnings()

# Add the parent directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load configurations
excel_config_manager = ExcelConfigManager()
run_config = {}  # Will be loaded from command line argument
column_config = excel_config_manager.get_excel_columns_config()

logger = setup_logging() 

async def main(job_id: str, config_path: str = None):
    """Main function to run the translation process with AMI Paris configuration."""
    global logger
    
    if config_path is None:
        parser = argparse.ArgumentParser(description="Process translations")
        parser.add_argument("--config", required=True, help="Path to config file")
        args = parser.parse_args()
        config_path = args.config

    logger.info(f"Using config file: {config_path}")

    # Charger la configuration
    config = YamlManager.load_yaml_file(Path(config_path))

    # Initialize logging with the correct log level from config
    debug_config = config.get("debug", {})
    log_level = debug_config.get("log_level", "INFO")
    # Update the global logger if needed
    if log_level != "INFO":
        logger = setup_logging(log_level)

    logger.info(f"Using config file: {config_path}")

    # Extraire les paramètres nécessaires
    files_config = config.get("files", {})
    input_file = files_config.get("input_file")
    output_main = files_config.get("output_main")
    output_detailed = files_config.get("output_detailed")

    logger.info(f"Input file: {input_file}")
    logger.info(f"Output main file: {output_main}")
    logger.info(f"Output detailed file: {output_detailed}")

    if not input_file or not output_main or not output_detailed:
        logger.error("input_file or output_file missing in config")
        return

    # Vérifier que le fichier d'entrée existe
    if not Path(input_file).exists():
        logger.error(f"Input file not found: {input_file}")
        return

    # Get source columns from translation configuration
    source_columns = column_config["columns"]["source_columns"]

    # Get target languages from translation configuration
    target_languages = column_config["columns"]["target_languages"]

    log_translation_start(
        logger,
        input_file,
        output_main,
        len(set([col.split("-")[0] for col in source_columns])),
        len(set(target_languages.values())),
    )
    logger.info(f"Total translation columns: {len(target_languages)}")
    logger.info("Features:")
    logger.info("- Refactored backend with consolidated modules")
    logger.info("- LiteLLM API integration for multiple AI providers")
    logger.info("- Comprehensive Excel processing")
    logger.info("- Translation quality metrics")
    logger.info("- Intelligent retry logic and logging")
    logger.info("- Excel comparison: Side-by-side reference vs model translations")
    logger.info("- Detailed output: All translation data in Excel format")
    logger.info("=" * 50)

    # Run the translation process using the modular system
    async with ExcelProcessor() as processor:
        results = await processor.process_excel(
            input_file, output_main, source_columns, target_languages, job_id
        )

    if results["success"]:
        log_translation_end(logger, True, results["summary"])
        logger.info("Translation process completed successfully!")
        logger.info("Files generated:")
        for key, path in results["file_paths"].items():
            logger.info(f"   - {key}: {path}")

        # Print summary
        summary = results["summary"]
        logger.info("Summary:")
        logger.info(f"   - Total translations: {summary['total']}")
        logger.info(f"   - New translations: {summary['success']}")
        logger.info(f"   - Compared with reference: {summary.get('compared', 0)}")
        logger.info(f"   - Skipped existing: {summary.get('skipped_existing', 0)}")
        logger.info(f"   - Errors: {summary['errors']}")
        logger.info(f"   - No source: {summary['no_source']}")
    else:
        log_translation_end(logger, False)
        logger.error(f"Translation process failed: {results.get('error')}")
        return 1

    return 0


async def main_async(job_id: str, config_path: str):
    """Version async pour être appelée depuis FastAPI"""
    exit_code = await main(job_id, config_path)
    if exit_code != 0:
        logger.error("Translation process failed with exit code: {}".format(exit_code))
        return False
    else:
        logger.info("Translation process completed successfully.")
        return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run translation process")
    parser.add_argument("--config", required=True, help="Path to the configuration file")
    parser.add_argument("--job-id", default="{job_id}", help="Job ID for the translation process")
    
    args = parser.parse_args()
    
    try:
        exit_code = asyncio.run(main(args.job_id, args.config))
        sys.exit(exit_code)
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        sys.exit(1)