#!/usr/bin/env python3
"""Generate user_data.json file containing user prompts from other_products.xlsx.

This script reads the other_products.xlsx file and generates user prompts
using the same system as the backend translation system. The output format
matches the existing dataset.json structure.
"""

import json
import os
import sys
from pathlib import Path
from typing import Any

import pandas as pd

# Add backend to path to import modules
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from utils import PromptConfigManager


class UserPromptGenerator:
    """Generate user prompts from Excel data using the translation system."""

    def __init__(self):
        """Initialize the prompt generator."""
        self.config_loader = PromptConfigManager()
        self.output_data = []

    def build_translation_prompt(
        self,
        french_text: str,
        english_text: str,
        target_lang: str,
    ) -> tuple[str, str]:
        """Build the complete translation prompt.

        Args:
            french_text: French source text
            english_text: English source text
            target_lang: Target language

        Returns:
            Tuple of (system_content, user_content)
        """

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

        return user_content

    def process_excel_file(self, excel_path: str) -> None:
        """Process the Excel file and generate prompts.

        Args:
            excel_path: Path to the Excel file
        """
        print(f"Loading Excel file: {excel_path}")
        df = pd.read_excel(excel_path)
        print(f"Loaded {len(df)} rows")

        # Define target languages to generate prompts for
        target_languages = ["german", "japanese", "korean", "spanish", "italian"]

        # Language code mapping for Excel columns
        lang_codes = {"german": "de_DE", "japanese": "ja_JP", "korean": "ko_KR", "spanish": "es_ES", "italian": "it_IT"}

        # Define column pairs to process (French, English, column_type)
        column_pairs = [
            (
                "ecommerce_name-fr_FR-ecommerce",
                "ecommerce_name-en_US-ecommerce",
                "name",
            ),
            (
                "ecommerce_description-fr_FR-ecommerce",
                "ecommerce_description-en_US-ecommerce",
                "description",
            ),
            ("product_subtitle-fr_FR", "product_subtitle-en_US", "subtitle"),
            (
                "fit_sizing_ecomm-fr_FR-ecommerce",
                "fit_sizing_ecomm-en_US-ecommerce",
                "fit_sizing",
            ),
            (
                "care_label_ecomm-fr_FR-ecommerce",
                "care_label_ecomm-en_US-ecommerce",
                "care_label",
            ),
            ("models_wears-fr_FR", "models_wears-en_US", "models_wears"),
            ("composition-fr_FR", "composition-en_US", "composition"),
        ]

        processed_count = 0
        for idx, row in df.iterrows():
            if processed_count % 100 == 0:
                print(f"Processing row {processed_count + 1}/{len(df)}")

            for french_col, english_col, column_type in column_pairs:
                # Get French and English text
                french_text = row.get(french_col)
                english_text = row.get(english_col)

                # Skip if both texts are missing or empty
                if pd.isna(french_text) and pd.isna(english_text):
                    continue
                if not french_text and not english_text:
                    continue

                # Convert NaN to empty string
                french_text = str(french_text) if pd.notna(french_text) else ""
                english_text = str(english_text) if pd.notna(english_text) else ""

                # Skip if both are just "nan" strings
                if french_text.lower() == "nan" and english_text.lower() == "nan":
                    continue

                # Generate prompts for each target language
                for target_lang in target_languages:
                    try:
                        # Get the target translation column name
                        lang_code = lang_codes[target_lang]

                        # Build target column name based on column type
                        if column_type == "name":
                            target_col = f"ecommerce_name-{lang_code}-ecommerce"
                        elif column_type == "description":
                            target_col = f"ecommerce_description-{lang_code}-ecommerce"
                        elif column_type == "subtitle":
                            target_col = f"product_subtitle-{lang_code}"
                        elif column_type == "fit_sizing":
                            target_col = f"fit_sizing_ecomm-{lang_code}-ecommerce"
                        elif column_type == "care_label":
                            target_col = f"care_label_ecomm-{lang_code}-ecommerce"
                        elif column_type == "models_wears":
                            target_col = f"models_wears-{lang_code}"
                        elif column_type == "composition":
                            target_col = f"composition-{lang_code}"
                        else:
                            continue

                        # Get the reference translation
                        target_translation = row.get(target_col)

                        # Skip if no reference translation exists
                        if (
                            pd.isna(target_translation)
                            or not target_translation
                            or str(target_translation).lower() == "nan"
                        ):
                            continue

                        target_translation = str(target_translation)

                        user_content = self.build_translation_prompt(
                            french_text, english_text, target_lang
                        )

                        # Combine system and user content like in the dataset
                        source_prompt = (
                            f"User: {user_content}"
                        )

                        # Create entry matching dataset.json format with reference translation
                        entry = {"source": source_prompt, "target": target_translation}

                        self.output_data.append(entry)

                    except Exception as e:
                        print(
                            f"Error processing row {idx}, column {column_type}, language {target_lang}: {e}"
                        )
                        continue

            processed_count += 1

        print(f"Generated {len(self.output_data)} prompt entries")

    def save_output(self, output_path: str) -> None:
        """Save the generated prompts to JSON file.

        Args:
            output_path: Path to save the output file
        """
        print(f"Saving {len(self.output_data)} entries to {output_path}")

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(self.output_data, f, ensure_ascii=False, indent=2)

        print(f"Successfully saved user_data.json with {len(self.output_data)} entries")


def main():
    """Main function to generate evaluation.json."""
    # Set up paths
    excel_path = "backend/data/evaluation.xlsx"
    output_path = "evaluation.json"

    # Check if Excel file exists
    if not os.path.exists(excel_path):
        print(f"Error: Excel file not found at {excel_path}")
        sys.exit(1)

    try:
        # Initialize generator
        generator = UserPromptGenerator()

        # Process Excel file
        generator.process_excel_file(excel_path)

        # Save output
        generator.save_output(output_path)

        print("User data generation completed successfully!")

    except Exception as e:
        print(f"Error during generation: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
