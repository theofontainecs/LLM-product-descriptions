"""Logging configuration manager for handling logging YAML files."""

from pathlib import Path
from typing import Any


class LoggingConfigManager:
    """Manager for logging configurations."""

    def __init__(self, config_dir: Path | None = None):
        """Initialize the logging config manager.

        Args:
            config_dir: Optional path to the config directory. If None, uses default location.
        """
        if config_dir is None:
            # Default to config directory relative to backend root
            self.config_dir = Path(__file__).parent.parent / "config"
        else:
            self.config_dir = Path(config_dir)

    def get_logging_config(self) -> dict[str, Any]:
        """Get logging configuration from run.yaml debug section."""
        try:
            from .run_config_manager import RunConfigManager

            run_config_manager = RunConfigManager()
            config = run_config_manager.load_run_config()
            return config.get("debug", {})
        except Exception:
            # Return default logging configuration
            return self._get_default_logging_config()

    def _get_default_logging_config(self) -> dict[str, Any]:
        """Get default logging configuration."""
        return {
            "log_level": "ERROR",
        }

    def get_log_level(self) -> str:
        """Get the configured log level."""
        config = self.get_logging_config()
        return config.get("log_level", "INFO")
