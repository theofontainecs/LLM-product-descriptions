"""YAML Manager for handling YAML file operations."""

from pathlib import Path
from typing import Any

import yaml


class YamlManager:
    """Utility class for YAML file operations."""
    @staticmethod
    def load_yaml_file(file_path: Path) -> dict[str, Any]:
        """Load a YAML file and return its contents.

        Args:
            file_path: Path to the YAML file

        Returns:
            Dictionary containing the YAML configuration

        Raises:
            FileNotFoundError: If the YAML file doesn't exist
            yaml.YAMLError: If there's an error parsing the YAML
        """
        if not file_path.exists():
            raise FileNotFoundError(f"YAML file not found: {file_path}")

        try:
            with open(file_path, encoding="utf-8") as f:
                config_data = yaml.safe_load(f)
                return config_data or {}
        except yaml.YAMLError:
            raise
        except Exception:
            raise

    @staticmethod
    def save_yaml_file(file_path: Path, data: dict[str, Any]) -> None:
        """Save data to a YAML file.

        Args:
            file_path: Path where to save the YAML file
            data: Dictionary to save as YAML

        Raises:
            Exception: If there's an error writing the file
        """
        try:
            # Create parent directory if it doesn't exist
            file_path.parent.mkdir(parents=True, exist_ok=True)

            with open(file_path, "w", encoding="utf-8") as f:
                yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
        except Exception:
            raise

    @staticmethod
    def load_yaml_safe(
        file_path: Path, default: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Safely load a YAML file, returning default on error.

        Args:
            file_path: Path to the YAML file
            default: Default value to return on error (defaults to empty dict)

        Returns:
            Dictionary containing the YAML configuration or default
        """
        if default is None:
            default = {}

        try:
            return YamlManager.load_yaml_file(file_path)
        except (yaml.YAMLError, Exception):
            return default
