"""Run configuration manager for handling run.yaml configuration."""

from typing import Dict, Any, Optional, Tuple
from .yaml_manager import YamlManager
from utils.run_path import RunPath
from logging_config import get_logger

# Initialize logging
logger = get_logger("ami_translation.utils.run_config_manager")


class RunConfigManager:
    """Manager for run.yaml configuration."""

    def __init__(self):
        """Initialize the RunConfigManager."""
        pass

    def load_run_config(self) -> dict[str, Any]:
        """Load configuration from run.yaml file."""
        try:
            config_path = RunPath.get_path()
            logger.info(f"Loading run config from: {config_path}")
            config = YamlManager.load_yaml_file(config_path)
            logger.debug(f"Successfully loaded run config: {config}")
            return config
        except Exception as e:
            # Config loading should not depend on logging to avoid circular imports
            logger.error(f"Error loading run config from {RunPath.get_path()}: {e}")
            return {}

    def get_processing_limits(
        self, config: dict[str, Any] | None = None
    ) -> tuple[int | None, bool]:
        """Extract processing limits from configuration."""
        if config is None:
            config = self.load_run_config()

        processing_config = config.get("processing", {})

        # Determine how many products to process
        limit_products = processing_config.get("limit_products")
        retranslate_existing = processing_config.get("retranslate_existing", False)

        return limit_products, retranslate_existing

    def apply_row_limiting(self, df, limit_products: int | None = None) -> tuple:
        """Apply row limiting if configured."""
        if limit_products is None:
            config = self.load_run_config()
            limit_products, _ = self.get_processing_limits(config)

        if limit_products is not None and limit_products > 0:
            original_length = len(df)
            df_limited = df.head(limit_products)
            return df_limited, original_length
        return df, len(df)
