"""Backend preprocessing module.

Provides modular Excel processing functionality for translations.
"""

from .excel_orchestrator import ExcelProcessor
from .input_validation import (
    load_excel_file,
    validate_input_file,
    validate_required_columns,
    validate_translation_result,
)
from .log_summary_reporter import (
    compute_token_usage_summary,
    create_summary_dict,
    print_translation_summary,
)
from .output_handling import (
    create_output_dataframe,
    generate_output_paths,
    save_excel_outputs,
    update_original_dataframe,
)
from .translation_processor import TranslationProcessor

# Main class exports
__all__ = [
    "ExcelProcessor",
    "TranslationProcessor",
    "main",
    # Input validation
    "validate_input_file",
    "validate_required_columns",
    "load_excel_file",
    "validate_translation_result",
    # Configuration
    "load_run_config",
    "get_processing_limits",
    "apply_row_limiting",
    # Output generation
    "create_output_dataframe",
    "update_original_dataframe",
    # File operations
    "save_excel_outputs",
    "generate_output_paths",
    # Summary and reporting
    "print_translation_summary",
    "compute_token_usage_summary",
    "create_summary_dict",
]
