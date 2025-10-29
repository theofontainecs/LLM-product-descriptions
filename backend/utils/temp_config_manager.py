"""Temporary configuration manager for handling temporary configuration files."""

from pathlib import Path
from typing import Any, Dict, Optional

from .yaml_manager import YamlManager
from utils.run_path import RunPath


class TempConfigManager:
    """Manager for temporary configuration files."""

    def __init__(self, config_dir: Optional[Path] = None):
        """Initialize the temp config manager.

        Args:
            config_dir: Optional path to the config directory. If None, uses default location.
        """
        if config_dir is None:
            # Default to config directory relative to backend root
            self.config_dir = Path(__file__).parent.parent / "config"
        else:
            self.config_dir = Path(config_dir)

    def _get_config_path(self, filename: str) -> Path:
        """Get full path to a config file."""
        return self.config_dir / filename

    def _save_temp_config(self, config: Dict[str, Any], temp_filename: str) -> Path:
        """Save a temporary configuration file.

        Args:
            config: Configuration data to save
            temp_filename: Name of the temporary file (should include .yaml extension)

        Returns:
            Path to the saved temporary config file
        """
        temp_path = self._get_config_path(temp_filename)
        YamlManager.save_yaml_file(temp_path, config)
        return temp_path

    def create_temp_translation_config(
        self,
        job_id: str,
        base_config: Dict[str, Any],
        input_file: str,
        output_file: str,
        detailed_file: Optional[str] = None,
    ) -> Path:
        """Create temporary configuration for translation job."""
        config = base_config.copy()

        # Update file paths
        config["files"]["input_file"] = str(input_file)
        config["files"]["output_file"] = str(output_file)
        if detailed_file:
            config["files"]["detailed_results"] = str(detailed_file)

        temp_filename = f"temp_run_{job_id}.yaml"
        temp_path = self._save_temp_config(config, temp_filename)

        # Update RunPath to point to the temp config
        RunPath.set_path(temp_path)

        return temp_path

    def create_temp_description_config(
        self,
        job_id: str,
        base_config: Dict[str, Any],
        input_file: str,
        output_file: str,
    ) -> Path:
        """Create temporary configuration for description generation job."""
        config = base_config.copy()

        # Update file paths and mode
        config["files"]["input_file"] = str(input_file)
        config["files"]["output_file"] = str(output_file)
        config["processing"]["mode"] = "description"  # For differentiating in main.py

        temp_filename = f"temp_desc_{job_id}.yaml"
        return self._save_temp_config(config, temp_filename)
