"""Clean and verify glossary Excel files using LLM verification and correction."""

from pathlib import Path
import warnings

from dotenv import load_dotenv
from litellm import completion
from logging_config import get_logger
import pandas as pd
from tqdm import tqdm

from utils.yaml_manager import YamlManager

# Suppress Pydantic warnings
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
warnings.filterwarnings("ignore", message=".Expected.*fields but got.")

# Load environment variables
load_dotenv()

# Initialize configuration
yaml_manager = YamlManager()
yaml_config = yaml_manager.load_yaml_file(Path("config/glossary.yaml"))

MODEL = yaml_config.get("LLM_MODEL", "")
TEMPERATURE = yaml_config.get("LLM_TEMPERATURE")
PROMPT = yaml_config.get("verify_translation_prompt", "")

logger = get_logger()


def verify_translation(
    src: str, tgt: str, target_language: str, model=MODEL, temperature=TEMPERATURE
) -> tuple[bool, str]:
    """Verify translation using LLM.

    Returns a tuple of (is_valid, suggested_correction).
    """
    try:
        response = completion(
            model=model,
            messages=[
                {
                    "content": PROMPT.format(
                        source_text=src,
                        target_text=tgt,
                        target_language=target_language,
                    ),
                    "role": "user",
                }
            ],
            temperature=temperature,
        )
        result = response["choices"][0]["message"]["content"].strip()

        # Assuming the LLM returns "VALID" for correct translations
        # and provides a correction otherwise
        is_valid = result.upper().startswith("VALID")
        suggested_correction = "" if is_valid else result

        return is_valid, suggested_correction
    except Exception as e:
        logger.error(f"Error during LLM verification: {e}")
        return False, str(e)


def clean_glossary(
    glossary_path: str, target_language: str, max_retries: int = 3
) -> dict:
    """Clean and verify translations in a glossary file.

    Returns a dictionary with statistics and corrections.
    """
    try:
        # Read the Excel file with all sheets
        glossary = pd.read_excel(glossary_path, sheet_name=None)

        # Create output path with _clean suffix
        output_path = glossary_path.replace(".xlsx", "_clean.xlsx")

        # Create a copy of the glossary for modifications
        cleaned_glossary = {}

        stats = {
            "total_entries": 0,
            "verified": 0,
            "corrections_needed": 0,
            "errors": 0,
        }
        corrections = {}

        for sheet_name, df in glossary.items():
            logger.info(f"Processing sheet: {sheet_name}")
            corrections[sheet_name] = []
            cleaned_df = df.copy()

            for index, row in tqdm(
                df.iterrows(), total=len(df), desc=f"Verifying {sheet_name}"
            ):
                stats["total_entries"] += 1

                source_text = str(row.iloc[0])
                target_text = str(row.iloc[1])

                for _attempt in range(max_retries):
                    is_valid, suggestion = verify_translation(
                        source_text, target_text, target_language
                    )
                    if is_valid or suggestion:
                        break

                if is_valid:
                    stats["verified"] += 1
                elif suggestion:
                    stats["corrections_needed"] += 1
                    # Apply correction to the cleaned dataframe
                    cleaned_df.iloc[index, 1] = suggestion
                    corrections[sheet_name].append(
                        {
                            "index": index,
                            "source": source_text,
                            "current_translation": target_text,
                            "suggested_correction": suggestion,
                        }
                    )
                else:
                    stats["errors"] += 1
                    logger.error(f"Failed to verify translation at index {index}")

            cleaned_glossary[sheet_name] = cleaned_df

        # Save the cleaned glossary
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            for sheet_name, df in cleaned_glossary.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)

        logger.info(f"Cleaned glossary saved to: {output_path}")

        return {
            "statistics": stats,
            "corrections": corrections,
            "output_path": output_path,
        }

    except Exception as e:
        logger.error(f"Error processing glossary file: {e}")
        return {"statistics": {"error": str(e)}, "corrections": {}, "output_path": None}


if __name__ == "__main__":
    glossary_path = "data/glossary/glossary_korean.xlsx"
    target_language = "KOREAN"

    results = clean_glossary(glossary_path, target_language)

    # Print statistics
    print("\nGlossary Cleaning Statistics:")
    for key, value in results["statistics"].items():
        print(f"{key}: {value}")

    # Print corrections needed
    print("\nCorrections needed:")
    for sheet, corrections in results["corrections"].items():
        if corrections:
            print(f"\nSheet: {sheet}")
            for correction in corrections:
                print(f"\nIndex: {correction['index']}")
                print(f"Source: {correction['source']}")
                print(f"Current: {correction['current_translation']}")
                print(f"Suggested: {correction['suggested_correction']}")

    # Print output path
    if results["output_path"]:
        print(f"\nCleaned glossary saved to: {results['output_path']}")
