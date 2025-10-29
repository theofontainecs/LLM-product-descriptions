"""LiteLLM API Interface.

This module provides the core LiteLLM API functionality for translation operations.
"""

import gc
import logging
import os
from typing import Any
import warnings
import asyncio

import aiohttp
import litellm
from litellm import acompletion
from logging_config import get_logger

from utils import LLMApiConfigManager

# Filter out Pydantic serialization warnings from LiteLLM
warnings.filterwarnings(
    "ignore", message=".*Expected.*fields but got.*", category=UserWarning
)
warnings.filterwarnings(
    "ignore", message=".*PydanticSerializationUnexpectedValue.*", category=UserWarning
)
warnings.filterwarnings(
    "ignore",
    message=".*serialized value may not be as expected.*",
    category=UserWarning,
)

logger = get_logger(__name__)


def handle_session_errors(max_retries=2):
    """Decorator to handle session-related errors with retry logic."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    error_msg = str(e).lower()
                    # Check for various session-related errors
                    session_errors = [
                        'session is closed', 'session closed', 'connector is closed',
                        'openrouterexception', 'connection pool is closed',
                        'cannot call write() after write_eof()', 'connection lost'
                    ]
                    
                    if any(keyword in error_msg for keyword in session_errors):
                        if attempt < max_retries:
                            logger.warning(f"Session error on attempt {attempt + 1}/{max_retries + 1}, retrying: {e}")
                            # More aggressive session cleanup
                            try:
                                # Close and clear all session references
                                session_attrs = ['_client_session', 'aiohttp_session', '_httpx_client']
                                for attr in session_attrs:
                                    if hasattr(litellm, attr):
                                        session = getattr(litellm, attr)
                                        if session and hasattr(session, 'close'):
                                            if not getattr(session, 'closed', True):
                                                await session.close()
                                        setattr(litellm, attr, None)
                                
                                # Force garbage collection to clean up any remaining references
                                gc.collect()
                                
                            except Exception as cleanup_error:
                                logger.debug(f"Error during session cleanup: {cleanup_error}")
                            
                            # Progressive backoff delay
                            delay = min(2 ** attempt, 10)  # Cap at 10 seconds
                            await asyncio.sleep(delay)
                            continue
                        else:
                            logger.error(f"Session error persisted after {max_retries} retries: {e}")
                    raise e
            return None
        return wrapper
    return decorator


class LiteLLMClient:
    """Client for LiteLLM API operations."""

    def __init__(self):
        """Initialize the LiteLLM client."""
        self.llm_api_config_manager = LLMApiConfigManager()
        self.api_settings = self.llm_api_config_manager.get_llm_api_settings()
        self._configure_litellm_logging()

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - cleanup sessions."""
        await self.cleanup()

    async def cleanup(self):
        """Clean up any open aiohttp sessions."""
        try:
            # Comprehensive session cleanup
            session_attrs = ['_client_session', 'aiohttp_session', '_httpx_client', '_session']
            
            for attr in session_attrs:
                if hasattr(litellm, attr):
                    session = getattr(litellm, attr)
                    if session and hasattr(session, 'close'):
                        try:
                            if not getattr(session, 'closed', True):
                                await session.close()
                        except Exception as close_error:
                            logger.debug(f"Error closing {attr}: {close_error}")
                    setattr(litellm, attr, None)
            
            # Force garbage collection
            gc.collect()
            
            logger.debug("LiteLLM client cleanup completed")
        except Exception as e:
            logger.warning(f"Error during LiteLLM cleanup: {e}")

    def _configure_litellm_logging(self):
        """Configure LiteLLM logging based on settings."""
        litellm_config = self.llm_api_config_manager.get_litellm_config()

        # Set default values if config is empty
        litellm.verbose = litellm_config.get("verbose", False)
        litellm.logging_level = litellm_config.get("logging_level", "ERROR")
        
        # Configure session settings for better stability
        litellm.drop_params = litellm_config.get("drop_params", True)
        litellm.max_retries = litellm_config.get("max_retries", 3)
        
        # Configure session timeout and connection pool settings
        session_timeout = litellm_config.get("session_timeout", 300)
        connection_pool_maxsize = litellm_config.get("connection_pool_maxsize", 10)
        
        # Set aiohttp client timeout
        timeout = aiohttp.ClientTimeout(total=session_timeout)
        connector = aiohttp.TCPConnector(limit=connection_pool_maxsize, limit_per_host=5)
        
        # Configure default session settings for LiteLLM
        if hasattr(litellm, 'aiohttp_session') and litellm.aiohttp_session is None:
            litellm.aiohttp_session = aiohttp.ClientSession(
                timeout=timeout,
                connector=connector
            )

        # Get LiteLLM logger and configure it
        litellm_logger = logging.getLogger("litellm")
        litellm_logger.setLevel(
            getattr(logging, litellm_config.get("logging_level", "ERROR").upper())
        )

    def initialize_provider(self, provider: str) -> dict[str, Any]:
        """Initialize provider configuration.

        Args:
            provider: API provider name (e.g., 'openrouter', 'openai', 'mistral')

        Returns:
            Provider configuration dictionary
        """
        config = self.llm_api_config_manager.get_provider_config(provider)
        if not config:
            error_msg = f"Unsupported API provider: {provider}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Get API key from environment variable
        api_key_env_var = config.get("api_key_env_var")
        api_key = os.getenv(api_key_env_var)
        if not api_key:
            error_msg = f"API key not found for provider {provider}. Please set {api_key_env_var}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # Configure LiteLLM with proper session management
        # Get LiteLLM configuration
        litellm_config = self.llm_api_config_manager.get_litellm_config()

        # Set timeout configurations to help with session cleanup
        litellm.request_timeout = litellm_config.get("request_timeout", 60)

        # Configure LiteLLM based on provider
        if provider == "openrouter":
            litellm.api_key = api_key
            litellm.api_base = config.get("base_url")
            # Force session reset for OpenRouter to avoid connection issues
            litellm.aiohttp_session = None
            logger.info(
                f"Initialized LiteLLM with OpenRouter using model {config['model']}"
            )
            logger.info(f"OpenRouter base URL: {config['base_url']}")

        elif provider == "openai":
            litellm.openai_key = api_key
            # Force session reset for OpenAI to avoid connection issues
            litellm.aiohttp_session = None
            logger.info(
                f"Initialized LiteLLM with OpenAI using model {config['model']}"
            )

        elif provider == "mistral":
            litellm.mistral_key = api_key
            # Force session reset for Mistral to avoid connection issues
            litellm.aiohttp_session = None
            logger.info(
                f"Initialized LiteLLM with Mistral using model {config['model']}"
            )

        else:
            error_msg = f"Provider initialization not implemented: {provider}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        return config

    @handle_session_errors(max_retries=3)
    @handle_session_errors(max_retries=2)
    async def make_completion_call(
        self,
        model: str,
        messages: list,
        temperature: float = 0.7,
        max_tokens: int = 1000,
        **kwargs,
    ) -> tuple[str, dict[str, int]]:
        """Make a completion call to the LiteLLM API.

        Args:
            model: Model name to use
            messages: List of messages for the completion
            temperature: Temperature setting
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters

        Returns:
            Tuple of (response_content, token_usage)
        """
        try:
            # Ensure fresh session for each call to avoid session issues
            litellm.aiohttp_session = None
            
            response = await acompletion(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=120,  # Increased timeout for stability
                **kwargs,
            )

            result = response.choices[0].message.content.strip()

            # Extract token usage information
            token_usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }

            return result, token_usage

        except Exception as e:
            error_msg = str(e)
            logger.error(f"LiteLLM completion call failed: {error_msg}")
            
            # Log additional details for session-related errors
            if any(keyword in error_msg.lower() for keyword in ['session', 'connection', 'openrouter']):
                logger.error(f"Session-related error details: Model={model}, Temperature={temperature}, MaxTokens={max_tokens}")
                
            raise Exception(f"API call failed: {error_msg}")


class TranslationLiteLLMClient(LiteLLMClient):
    """Specialized LiteLLM client for translation operations."""

    def __init__(self):
        """Initialize the translation client."""
        super().__init__()
        self.provider = self.api_settings.get("api", {}).get("provider")
        self.config = self.initialize_provider(self.provider)

    async def translate(
        self,
        system_content: str,
        user_content: str,
        target_language: str = None,
        **kwargs,
    ) -> tuple[str, str, dict[str, int]]:
        """Translate text using LiteLLM API.

        Args:
            system_content: System prompt content
            user_content: User prompt content
            target_language: Target language for language-specific model selection
            **kwargs: Additional parameters for cost tracking

        Returns:
            Tuple of (translation, config_info, token_usage)
        """
        try:
            # Check for language-specific configuration
            config_to_use = self.config  # Default configuration

            if target_language:
                lang_config = self.llm_api_config_manager.get_language_specific_config(
                    target_language
                )
                if lang_config:
                    # Initialize provider for this specific language
                    lang_provider = lang_config.get("provider", self.provider)
                    config_to_use = self.initialize_provider(lang_provider)

                    # Override with language-specific settings
                    config_to_use.update(
                        {
                            "model": lang_config.get("model", config_to_use["model"]),
                            "temperature": lang_config.get(
                                "temperature", config_to_use["temperature"]
                            ),
                            "max_tokens": lang_config.get(
                                "max_tokens", config_to_use["max_tokens"]
                            ),
                        }
                    )

                    logger.info(
                        f"Using language-specific model for {target_language}: {config_to_use['model']}"
                    )
            # Make the API call
            result, token_usage = await self.make_completion_call(
                model=config_to_use["model"],
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": user_content},
                ],
                temperature=config_to_use["temperature"],
                max_tokens=config_to_use["max_tokens"],
            )

            # Return translation, config info, and token usage
            config_info = (
                f"{config_to_use['model']}_{config_to_use['temperature']}"
                f"_{config_to_use['max_tokens']}"
            )

            return result, config_info, token_usage

        except Exception as e:
            raise Exception(f"Translation failed: {str(e)}")
