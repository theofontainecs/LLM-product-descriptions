"""Logging configuration for the AMI Paris Translation System.

This module sets up centralized logging with different levels and handlers.
"""
from datetime import datetime
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import warnings

# Global flag to track if logging has been initialized
_logging_initialized = False


def suppress_ml_warnings():
    """Suppress common warnings from ML libraries to keep console output clean.

    This function should be called early in the application startup.
    """
    # PyTorch deprecation warnings
    warnings.filterwarnings("ignore", category=FutureWarning, module="torch")
    warnings.filterwarnings("ignore", message=".*torch.distributed.reduce_op.*")
    warnings.filterwarnings(
        "ignore", category=FutureWarning, message=".*torch.distributed.ReduceOp.*"
    )

    # Transformers library warnings
    warnings.filterwarnings("ignore", category=UserWarning, module="transformers")
    warnings.filterwarnings("ignore", message=".*Some weights.*were not initialized.*")
    warnings.filterwarnings(
        "ignore", message=".*The following part.*will never be executed.*"
    )

    # BERT Score warnings
    warnings.filterwarnings("ignore", category=UserWarning, module="bert_score")
    warnings.filterwarnings("ignore", message=".*BERT model.*")

    # Pydantic warnings from LiteLLM
    warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
    warnings.filterwarnings("ignore", message=".*Expected.*fields but got.*")
    warnings.filterwarnings(
        "ignore", message=".*PydanticSerializationUnexpectedValue.*"
    )


# Suppress warnings at module import time
suppress_ml_warnings()


def setup_logging(log_level: str | None = None) -> logging.Logger:
    """Set up logging configuration for the translation system.

    Configuration:
    - ERROR messages appear in console
    - All messages (based on log_level) are written to file
    - Third-party library logs are silenced from console

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
                   If None, loads from configuration.

    Returns:
        Logger instance
    """
    global _logging_initialized

    # Return existing logger if already initialized
    if _logging_initialized:
        return logging.getLogger("ami_translation")

    # Use provided log level or default
    if log_level is None:
        log_level = "INFO"  # Default fallback

    # Convert string to logging level
    log_level_value = getattr(logging, log_level.upper(), logging.INFO)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level_value)  # Set to same level as application
    root_logger.handlers.clear()  # Clear existing handlers

    # Create formatter
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    # Set up file logging
    _setup_file_handler(root_logger, formatter, log_level_value)

    # Set up console logging (ERROR only)
    _setup_console_handler(root_logger, formatter)

    # Configure third-party loggers
    _configure_third_party_loggers()

    # Create main application logger
    logger = logging.getLogger("ami_translation")
    logger.setLevel(logging.DEBUG)

    # Mark as initialized
    _logging_initialized = True

    logger.info("Logging system initialized successfully")
    return logger


def _setup_file_handler(
    root_logger: logging.Logger, formatter: logging.Formatter, log_level: int
):
    """Set up file logging handler."""
    # Use absolute path to ensure logs are always written to the same location
    # regardless of the working directory when the script is run
    project_root = Path(__file__).parent.parent  # Go up from backend/ to project root
    log_dir = project_root / "logs"
    log_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"translation_{timestamp}.log"

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(log_level)
    root_logger.addHandler(file_handler)


def _setup_console_handler(root_logger: logging.Logger, formatter: logging.Formatter):
    """Set up console logging handler (ERROR only)."""
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.ERROR)
    root_logger.addHandler(console_handler)


def _configure_third_party_loggers():
    """Configure all third-party loggers to prevent console spam."""
    loggers_to_silence = [
        "litellm",
        "LiteLLM",
        "pydantic",
        "aiohttp",
        "urllib3",
        "requests",
        "transformers",
        "torch",
        "datasets",
        "evaluate",
        "sacrebleu",
        "bert_score",
    ]

    for logger_name in loggers_to_silence:
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.ERROR)  # Only show errors from third-party libs
        logger.propagate = False

    # Also silence the root urllib3 logger specifically for HTTP requests
    urllib3_logger = logging.getLogger("urllib3.connectionpool")
    urllib3_logger.setLevel(logging.ERROR)
    urllib3_logger.propagate = False


def get_logger(name: str = "ami_translation") -> logging.Logger:
    """Get a logger instance. If logging hasn't been set up yet, initializes it with default settings.

    Args:
        name: Logger name

    Returns:
        Logger instance
    """
    if not _logging_initialized:
        setup_logging()  # Let setup_logging fetch from config
    return logging.getLogger(name)


# Translation-specific logging functions
def log_translation_start(
    logger: logging.Logger,
    input_file: str,
    output_file: str,
    source_count: int,
    target_count: int,
):
    """Log the start of a translation process."""
    logger.info("=" * 60)
    logger.info("TRANSLATION PROCESS STARTED")
    logger.info(f"Input file: {input_file}")
    logger.info(f"Output file: {output_file}")
    logger.info(f"Source columns: {source_count}")
    logger.info(f"Target languages: {target_count}")
    logger.info("=" * 60)


def log_translation_end(logger: logging.Logger, success: bool, summary: dict = None):
    """Log the end of a translation process."""
    logger.info("=" * 60)
    if success:
        logger.info("TRANSLATION PROCESS COMPLETED SUCCESSFULLY")
        if summary:
            logger.info(f"Summary: {summary}")
    else:
        logger.error("TRANSLATION PROCESS FAILED")
    logger.info("=" * 60)


def log_api_call(
    logger: logging.Logger,
    provider: str,
    model: str,
    source_text: str,
    target_lang: str,
    success: bool,
    error_msg: str = None,
    response_time: float = None,
):
    """Log API call details."""
    if success:
        logger.info(
            f"API call successful - Provider: {provider}, Model: {model}, "
            f"Target: {target_lang}, Response time: {response_time:.2f}s"
        )
    else:
        logger.error(
            f"API call failed - Provider: {provider}, Model: {model}, "
            f"Target: {target_lang}, Error: {error_msg}"
        )


def log_file_operation(
    logger: logging.Logger,
    operation: str,
    file_path: str,
    success: bool,
    error_msg: str = None,
):
    """Log file operation details."""
    if success:
        logger.info(f"File operation successful - {operation}: {file_path}")
    else:
        logger.error(
            f"File operation failed - {operation}: {file_path}, Error: {error_msg}"
        )


def log_metrics_calculation(
    logger: logging.Logger,
    metric_name: str,
    value: float,
    success: bool,
    error_msg: str = None,
):
    """Log translation metrics calculation."""
    if success:
        logger.info(f"Metric calculated - {metric_name}: {value}")
    else:
        logger.error(f"Metric calculation failed - {metric_name}: {error_msg}")
