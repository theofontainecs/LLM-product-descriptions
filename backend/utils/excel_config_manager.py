"""Excel configuration manager for handling Excel-related YAML files."""

from pathlib import Path
from typing import Any

from .yaml_manager import YamlManager


class ExcelConfigManager:
    """Manager for Excel columns configuration."""

    def __init__(self, config_dir: Path | None = None):
        """Initialize the Excel config manager.

        Args:
            config_dir: Optional path to the config directory. If None, uses default location.
        """
        if config_dir is None:
            # Default to config directory relative to backend root
            self.config_dir = Path(__file__).parent.parent / "config"
        else:
            self.config_dir = Path(config_dir)

        # Cache for loaded configurations
        self._cache = {}

    def _get_config_path(self, filename: str) -> Path:
        """Get full path to a config file."""
        return self.config_dir / filename

    def _load_config_file(
        self, filename: str, force_reload: bool = False
    ) -> dict[str, Any]:
        """Load a configuration file with caching."""
        if filename not in self._cache or force_reload:
            try:
                file_path = self._get_config_path(filename)
                self._cache[filename] = YamlManager.load_yaml_file(file_path)
            except Exception:
                # Return empty dict on error
                self._cache[filename] = {}
        return self._cache[filename]

    def get_excel_columns_config(self, force_reload: bool = False) -> dict[str, Any]:
        """Get Excel columns configuration from excel_columns_config.yaml."""
        return self._load_config_file("excel_columns_config.yaml", force_reload)

    def get_source_columns(self) -> list:
        """Get list of source columns."""
        config = self.get_excel_columns_config()
        return config.get("columns", {}).get("source_columns", [])

    def get_target_columns(self) -> dict[str, str]:
        """Get target columns and their language codes."""
        config = self.get_excel_columns_config()
        return config.get("columns", {}).get("target_columns", {})

    def get_column_mappings(self) -> dict[str, Any]:
        """Get column mappings configuration."""
        config = self.get_excel_columns_config()
        return config.get("columns", {})
