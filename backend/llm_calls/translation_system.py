"""Translation System.

This module provides the high-level translation functionality,
orchestrating the config loading, prompt building, and API calls.
"""

from logging_config import get_logger
import pandas as pd

from glossary.in_prompt_glossary import (
    format_glossary_terms,
    get_relevant_glossary_words,
)
from utils import PromptConfigManager
from .litellm_client import TranslationLiteLLMClient
from .retry_logic import TranslationRetryHandler
from finetuning.inference import FTBloomInference

logger = get_logger(__name__)


class TranslationSystem:
    """High-level translation system that orchestrates all components."""

    def __init__(self):
        """Initialize the translation system."""
        self.config_loader = PromptConfigManager()
        self.api_client = TranslationLiteLLMClient()

        # Initialize retry handler with configuration - use API config manager for this
        from utils import LLMApiConfigManager

        llm_api_config = LLMApiConfigManager()
        retry_config = llm_api_config.get_retry_config()
        self.retry_handler = TranslationRetryHandler(retry_config)
        
        # Initialize finetuned model for specific languages
        self.finetuned_model = None
        self.finetuned_languages = {}#{'korean', 'japanese', 'german'}

    def _should_use_finetuned_model(self, target_lang: str) -> bool:
        """Check if the target language should use the finetuned model.
        
        Args:
            target_lang: Target language
            
        Returns:
            True if should use finetuned model, False otherwise
        """
        return target_lang.lower() in self.finetuned_languages

    def _get_finetuned_model(self):
        """Get or initialize the finetuned model."""
        if self.finetuned_model is None:
            try:
                self.finetuned_model = FTBloomInference()
                logger.info("Finetuned model initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize finetuned model: {e}")
                raise
        return self.finetuned_model

    async def _translate_with_finetuned_model(
        self,
        system_content: str,
        user_content: str,
        target_lang: str,
        **kwargs
    ) -> tuple[str, str, dict[str, int]]:
        """Translate using the finetuned model.
        
        Args:
            system_content: System prompt content
            user_content: User prompt content
            target_lang: Target language
            **kwargs: Additional parameters
            
        Returns:
            Tuple of (translation, config_info, token_usage)
        """
        try:
            model = self._get_finetuned_model()
            
            # Combine system and user prompts for the finetuned model
            full_prompt = f"{system_content}\n\n{user_content}"
            
            # Generate translation
            translation = model.generate(full_prompt)
            
            # Create config info
            config_info = f"finetuned_bloomz_{target_lang}"
            
            # Token usage is not available for local models, return empty dict
            token_usage = {}
            
            logger.info(f"Finetuned model translation completed for {target_lang}")
            return translation, config_info, token_usage
            
        except Exception as e:
            logger.error(f"Finetuned model translation failed: {e}")
            raise

    async def __aenter__(self):
        """Async context manager entry."""
        await self.api_client.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.api_client.__aexit__(exc_type, exc_val, exc_tb)

    def build_translation_prompt(
        self,
        french_text: str,
        english_text: str,
        target_lang: str,
        column_name: str = "description",
    ) -> tuple[str, str]:
        """Build the complete translation prompt.

        Args:
            french_text: French source text
            english_text: English source text
            target_lang: Target language

        Returns:
            Tuple of (system_content, user_content)
        """
        # Get language-specific prompt components
        country_rules = self.config_loader.get_country_criteria_for_language(
            target_lang
        )
        country_rules_str = "\n".join(country_rules) if country_rules else ""

        french_example, english_example, expected_translation = (
            self.config_loader.get_example_for_language(target_lang, column_name)
        )
        # Get base template
        base_template = self.config_loader.get_base_prompt_template()

        # Get relevant glossary terms
        relevant_terms = get_relevant_glossary_words(english_text, target_lang)
        if relevant_terms:
            formated_terms = format_glossary_terms(relevant_terms)

        # Build system content
        system_content = base_template.format(
            target_language=target_lang.title(),
            country_rules=country_rules_str,
            english_example=english_example,
            french_example=french_example,
            expected_translation=expected_translation,
            glossary_terms=formated_terms if relevant_terms else "",
        )

        # Build user content
        if french_text and english_text:
            user_content = self.config_loader.get_user_prompt_template().format(
                french_text=french_text,
                english_text=english_text,
                target_language=target_lang.title(),
            )
        else:
            raise ValueError(
                "At least one source text (French or English) must be provided"
            )

        return system_content, user_content

    async def translate_text(
        self,
        french_text: str,
        english_text: str,
        target_lang: str,
        column_name: str = "description",
        row_idx: int = -1,
        existing_translation: str = "",
        retranslate_existing: bool = True,
        **kwargs,
    ) -> tuple[str, str, dict[str, int], list[tuple[str, str]]]:
        """Translate text with retry logic.

        Args:
            french_text: French source text
            english_text: English source text
            target_lang: Target language
            column_name: Column name for few-shot example selection
            row_idx: Row index for logging
            existing_translation: Existing translation if any
            retranslate_existing: Whether to retranslate if existing translation exists
            **kwargs: Additional parameters for cost tracking

        Returns:
            Tuple of (translation, config_info, token_usage, used_glossary_terms)
        """
        try:
            # Get relevant glossary terms for tracking
            source_text = english_text or french_text
            used_glossary_terms = []
            if source_text:
                used_glossary_terms = get_relevant_glossary_words(
                    source_text, target_lang
                )

            # Check if we should skip retranslation
            if (
                not retranslate_existing
                and existing_translation
                and existing_translation.strip()
            ):
                # Log skipped translation
                self.retry_handler.log_translation_attempt(
                    row_idx,
                    french_text or english_text,
                    target_lang,
                    existing_translation,
                    "skipped_existing",
                )
                # Return existing translation without making API call
                return existing_translation, "skipped_existing", {}, used_glossary_terms

            # Build prompts
            system_content, user_content = self.build_translation_prompt(
                french_text, english_text, target_lang, column_name
            )
            # Add source language info for cost tracking
            source_language = "french" if french_text else "english"
            kwargs.update({"source_language": source_language})

            # Check if we should use the finetuned model
            if self._should_use_finetuned_model(target_lang):
                # Translate using the finetuned model
                result = await self._translate_with_finetuned_model(
                    system_content, user_content, target_lang, **kwargs
                )
            else:
                # Perform translation with retry
                result = await self.retry_handler.retry_translation(
                    self.api_client.translate,
                    system_content,
                    user_content,
                    target_language=target_lang,  # Pass target language for model selection
                    row_idx=row_idx,
                    target_lang=target_lang,
                    **kwargs,
                )

            # Log successful translation
            if result:
                translation, config_info, token_usage = result
                self.retry_handler.log_translation_attempt(
                    row_idx,
                    french_text or english_text,
                    target_lang,
                    translation,
                    "success",
                )
                return translation, config_info, token_usage, used_glossary_terms
            else:
                raise Exception("Translation returned None")

        except Exception as e:
            # Log failed translation
            self.retry_handler.log_translation_attempt(
                row_idx, french_text or english_text, target_lang, "", "error", str(e)
            )
            raise Exception(f"Translation failed after retries: {str(e)}")

    def get_translation_logs(self) -> list:
        """Get all translation logs."""
        return self.retry_handler.get_translation_logs()

    def save_translation_log(self, output_file: str) -> str | None:
        """Save translation logs to Excel file."""
        logs = self.get_translation_logs()
        if logs:
            log_df = pd.DataFrame(logs)
            log_filename = output_file.replace(
                ".xlsx", "_translation_log.xlsx"
            ).replace(".csv", "_translation_log.xlsx")
            log_df.to_excel(log_filename, index=False)
            logger.info(f"Translation log saved to: {log_filename}")
            return log_filename
        return None

    def clear_logs(self) -> None:
        """Clear all translation logs."""
        self.retry_handler.clear_logs()
