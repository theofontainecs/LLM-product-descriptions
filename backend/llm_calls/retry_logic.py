"""Retry Logic for API Calls.

This module provides retry functionality with exponential backoff
for both translation and judge API calls.
"""

import asyncio
from collections.abc import Callable
from datetime import datetime
import random
import time
from typing import Any

from logging_config import get_logger
from tqdm import tqdm

logger = get_logger(__name__)


class RetryHandler:
    """Handles retry logic with exponential backoff."""

    def __init__(
        self, max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 60.0
    ):
        """Initialize retry handler.

        Args:
            max_retries: Maximum number of retry attempts
            base_delay: Base delay in seconds for exponential backoff
            max_delay: Maximum delay in seconds
        """
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay

    def retry_with_backoff(
        self, func: Callable, *args, log_context: dict[str, Any] = None, **kwargs
    ) -> Any:
        """Retry function with exponential backoff.

        Args:
            func: Function to retry
            *args: Arguments for the function
            log_context: Context information for logging
            **kwargs: Keyword arguments for the function

        Returns:
            Result of the function call
        """
        log_context = log_context or {}

        for attempt in range(self.max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == self.max_retries - 1:  # Last attempt
                    logger.error(
                        f"Function {func.__name__} failed after {self.max_retries} attempts: {str(e)}"
                    )
                    raise e

                delay = min(
                    self.base_delay * (2**attempt) + random.uniform(0, 1),
                    self.max_delay,
                )

                context_str = ", ".join([f"{k}: {v}" for k, v in log_context.items()])
                logger.warning(
                    f"Attempt {attempt + 1}/{self.max_retries} failed for {func.__name__}"
                    f"{(' (' + context_str + ')') if context_str else ''}: {str(e)}. "
                    f"Retrying in {delay:.1f}s..."
                )

                # Show progress bar for delay
                retry_desc = (
                    f"🔄 Retry {attempt + 1}/{self.max_retries} in {delay:.1f}s"
                )
                for _ in tqdm(
                    range(int(delay * 10)), desc=retry_desc, leave=False, unit="0.1s"
                ):
                    time.sleep(0.1)

        return None


class TranslationRetryHandler(RetryHandler):
    """Specialized retry handler for translation operations."""

    def __init__(self, config: dict[str, Any]):
        """Initialize with configuration from API settings.

        Args:
            config: Retry configuration dictionary
        """
        super().__init__(
            max_retries=config.get("max_retries", 3),
            base_delay=config.get("retry_delay_base", 1.0),
            max_delay=config.get("retry_delay_max", 60.0),
        )
        self.translation_logs = []

    def log_translation_attempt(
        self,
        row_idx: int,
        source_text: str,
        target_lang: str,
        translation: str,
        status: str,
        error_msg: str = None,
    ) -> None:
        """Log translation attempt details."""
        log_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "row_index": row_idx,
            "source_text": (
                source_text[:100] + "..."
                if len(str(source_text)) > 100
                else str(source_text)
            ),
            "target_language": target_lang,
            "translation": (
                translation[:100] + "..."
                if len(str(translation)) > 100
                else str(translation)
            ),
            "status": status,  # 'success', 'error', 'skipped', 'retry'
            "error_message": error_msg,
            "source_length": len(str(source_text)) if source_text else 0,
            "translation_length": len(str(translation)) if translation else 0,
        }
        self.translation_logs.append(log_entry)

    async def retry_translation(
        self,
        func: Callable,
        *args,
        row_idx: int = -1,
        target_lang: str = "unknown",
        **kwargs,
    ) -> Any:
        """Retry translation function with logging.

        Args:
            func: Translation function to retry
            *args: Arguments for the function
            row_idx: Row index for logging
            target_lang: Target language for logging
            **kwargs: Keyword arguments for the function

        Returns:
            Result of the translation function
        """
        for attempt in range(self.max_retries):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                if attempt == self.max_retries - 1:  # Last attempt
                    raise e

                delay = min(
                    self.base_delay * (2**attempt) + random.uniform(0, 1),
                    self.max_delay,
                )

                source_for_log = (
                    str(args[0])
                    if args and args[0]
                    else (str(args[1]) if len(args) > 1 and args[1] else "Unknown")
                )

                self.log_translation_attempt(
                    row_idx,
                    source_for_log,
                    target_lang,
                    "",
                    "retry",
                    f"Attempt {attempt + 1}/{self.max_retries} failed: {str(e)}. "
                    f"Retrying in {delay:.1f}s...",
                )

                await asyncio.sleep(delay)

        return None

    def get_translation_logs(self) -> list:
        """Get all translation logs."""
        return self.translation_logs

    def clear_logs(self) -> None:
        """Clear all translation logs."""
        self.translation_logs = []
