"""LLM API configuration manager for handling LLM API YAML files."""

from pathlib import Path
from typing import Any

from logging_config import get_logger

from .yaml_manager import YamlManager

# Initialize logging
logger = get_logger("ami_translation.utils.llm_api_config_manager")


class LLMApiConfigManager:
    """Manager for LLM API settings configuration."""

    def __init__(self, config_dir: Path | None = None):
        """Initialize the LLM API config manager.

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

    def get_llm_api_settings(self, force_reload: bool = False) -> dict[str, Any]:
        """Get LLM API settings from llm_api_settings.yaml."""
        return self._load_config_file("llm_api_settings.yaml", force_reload)

    def get_litellm_config(self) -> dict[str, Any]:
        """Get LiteLLM specific configuration."""
        api_settings = self.get_llm_api_settings()
        return api_settings.get("litellm", {})

    def get_provider_config(self, provider: str) -> dict[str, Any]:
        """Get configuration for a specific provider."""
        api_settings = self.get_llm_api_settings()
        api_section = api_settings.get("api", {})
        return api_section.get(provider, {})

    def get_default_provider(self) -> str:
        """Get the default provider from configuration."""
        api_settings = self.get_llm_api_settings()
        return api_settings.get("api", {}).get("provider", "openrouter")

    def get_language_specific_config(self, language: str) -> dict[str, Any]:
        """Get language-specific configuration."""
        language_models = self.get_language_models_config()
        return language_models.get(language, {})

    def get_language_models_config(self) -> dict[str, Any]:
        """Get language-specific model configurations."""
        api_settings = self.get_llm_api_settings()
        return api_settings.get("api", {}).get("language_models", {})

    def get_metrics_config(self) -> dict[str, Any]:
        """Get metrics configuration from LLM API settings."""
        api_settings = self.get_llm_api_settings()
        return api_settings.get("metrics", {})

    def get_llm_judge_config(self) -> dict[str, Any]:
        """Get LLM judge configuration from LLM API settings."""
        api_settings = self.get_llm_api_settings()
        return api_settings.get("llm_judge", {})

    def get_retry_config(self) -> dict[str, Any]:
        """Get retry configuration from LLM API settings."""
        api_settings = self.get_llm_api_settings()
        return api_settings.get("retry", {})

    def get_finetuned_model_config(self) -> dict[str, Any]:
        """Get finetuned model configuration from LLM API settings."""
        api_settings = self.get_llm_api_settings()
        return api_settings.get("finetuned_model", {})
