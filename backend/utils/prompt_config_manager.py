"""Prompt configuration manager for handling prompt-related YAML files in the prompts/ folder."""

from pathlib import Path
from typing import Any

from .yaml_manager import YamlManager


class PromptConfigManager:
    """Manager for prompt-related configurations."""

    def __init__(self, config_dir: Path | None = None):
        """Initialize the Prompt config manager.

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

    def get_few_shot_examples(self, force_reload: bool = False) -> dict[str, Any]:
        """Get few-shot examples configuration from prompts/few_shot_examples.yaml."""
        return self._load_config_file("prompts/few_shot_examples.yaml", force_reload)

    def get_country_criteria(self, force_reload: bool = False) -> dict[str, Any]:
        """Get country criteria configuration from prompts/country_criteria.yaml."""
        return self._load_config_file("prompts/country_criteria.yaml", force_reload)

    def get_prompt_templates(self, force_reload: bool = False) -> dict[str, Any]:
        """Get prompt templates configuration from prompts/prompt_templates.yaml."""
        return self._load_config_file("prompts/prompt_templates.yaml", force_reload)

    def get_user_content_template(self, force_reload: bool = False) -> dict[str, Any]:
        """Get user content templates configuration from prompts/user_content_template.yaml."""
        return self._load_config_file(
            "prompts/user_content_template.yaml", force_reload
        )

    def get_llm_judge(self, force_reload: bool = False) -> dict[str, Any]:
        """Get LLM judge configuration from prompts/llm_judge.yaml."""
        return self._load_config_file("prompts/llm_judge.yaml", force_reload)

    def get_country_criteria_for_language(self, target_lang: str) -> list[str]:
        """Get country criteria for a specific language."""
        countries_config = self.get_country_criteria()
        return countries_config.get(target_lang, [])

    def get_example_for_language(
        self, target_lang: str, column_name: str
    ) -> tuple[str, str, str]:
        """Get examples for a specific language and column."""
        examples_config = self.get_few_shot_examples()

        column_examples = examples_config.get(column_name, {})
        french_example = column_examples.get("french_source", "")
        english_example = column_examples.get("english_source", "")
        translations = column_examples.get("translations", {})

        expected_translation = translations.get(target_lang, "")

        return french_example, english_example, expected_translation

    def get_base_prompt_template(self) -> str:
        """Get the base prompt template."""
        prompts_config = self.get_prompt_templates()
        return prompts_config.get("base_translation_prompt", "")

    def get_user_prompt_template(self) -> str:
        """Get the user prompt template."""
        user_prompts_config = self.get_user_content_template()
        return user_prompts_config.get("user_content_template", "")
