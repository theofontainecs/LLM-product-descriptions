"""Module for generating product descriptions using AI models."""

import base64
from io import BytesIO
import os
from dotenv import load_dotenv
from description.training_book.context_manager import ContextManager
from PIL import Image
from llm_calls.litellm_client import LiteLLMClient

class DescriptionGenerator:
    """Generator for creating product descriptions using AI models.

    Methods:
        __init__: Initialize the DescriptionGenerator.
        _make_thumbnail_data_uri: Create a base64-encoded thumbnail data URI from an image file.
        generate_product_description: Generate a product description using OpenAI's GPT model.
    """

    def __init__(self, model="gpt-4.1", backend="openai",prompt_template=None):
        """Initialize the DescriptionGenerator with the specified model and backend.

        Args:
            model (str): The LLM model to use.
            backend (str): The backend service (e.g., 'openai', 'openrouter').
        """
        load_dotenv()
        self.model = model
        self.backend = backend
        self.context_manager = ContextManager()
        self.prompt_template = prompt_template

        if backend == "openai":
            self.api_key = os.getenv("OPENAI_API_KEY")
            self.api_base = None
        elif backend == "openrouter":
            self.api_key = os.getenv("OPENROUTER_API_KEY")
            self.api_base = "https://api.openrouter.ai/v1"
        else:
            raise ValueError(f"Unsupported backend: {backend}")

    def _make_thumbnail_data_uri(self, image_path: str, size=(64, 64)) -> str:
        """Create a base64-encoded thumbnail data URI from an image file to reduce size.

        Args:
            image_path (str): Path to the image file.
            size (tuple): Desired size for the thumbnail (width, height).

        Returns:
            str: Base64-encoded data URI of the thumbnail.
        """
        img = Image.open(image_path).convert("RGB")
        img.thumbnail(size)
        buf = BytesIO()
        # Save the thumbnail as JPEG with reduced quality
        img.save(buf, format="JPEG", quality=30)
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        return f"data:image/jpeg;base64,{b64}"

    async def generate_product_description(
        self,
        product_subtitle: str,
        description: str,
        fit_sizing: str,
        name: str,
        image_paths: list[str] = None,
        target_lang: str = "french",
        collection_name: str = None,
    ) -> str:
        """Generate a product description using OpenAI's GPT model."""

        collection_context = ""
        if collection_name:
            # Extraire des mots-clés du nom du produit pour la recherche
            keywords = name.lower().split()
            collection_context = self.context_manager.build_full_context(
                collection_name, name, keywords
            )
            print(
                f"FLAG - Collection context for {collection_name}: {collection_context[:100]}..."
            )  # Print first 100 characters for brevity

        # Use the prompt template to format the prompt
        prompt = self.prompt_template.format(
            product_subtitle=product_subtitle,
            description=description,
            fit_sizing=fit_sizing,
            name=name,
            collection_context=collection_context,
            target_lang=target_lang,
        )

        system_prompt = (
            "You are a fashion copywriter for AMI Paris. "
            f"Write original, varied, natural, and understated product descriptions in {target_lang}, highlighting the silhouette and Parisian spirit without exaggeration or abstract poetry. "
            "The tone should be confident but humble. Do not capitalize the product name (e.g., polo, t-shirt, pants, etc.). "
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ]

        if image_paths:
            imgs = []
            for path in image_paths:
                thumb_uri = self._make_thumbnail_data_uri(path, size=(64, 64))
                imgs.append({"type": "image_url", "image_url": {"url": thumb_uri}})
            messages.append({"role": "user", "content": imgs})

        async with LiteLLMClient() as client:
            result, _ = await client.make_completion_call(
                model=self.model,
                messages=messages,
                max_tokens=300,
                temperature=0.5,
            )
    
        return result
