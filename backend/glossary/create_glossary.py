"""Create glossary Excel files using LLM extraction and parallel processing."""

import multiprocessing
import os
from pathlib import Path
import time
import warnings

from dotenv import load_dotenv
from litellm import completion
from logging_config import get_logger
import pandas as pd
from tqdm import tqdm

from utils.create_timestamped_directory import create_timestamped_directory
from utils.yaml_manager import YamlManager

# Suppress specific Pydantic warnings for LiteLLM
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
warnings.filterwarnings("ignore", message=".Expected.*fields but got.")

# Load environment variables
load_dotenv()

yaml_manager = YamlManager()
yaml_config = yaml_manager.load_yaml_file(Path("config/glossary.yaml"))

MODEL = yaml_config.get("LLM_MODEL", "")
TEMPERATURE = yaml_config.get("LLM_TEMPERATURE")
PROMPT = yaml_config.get("extract_translation_prompt", "") if yaml_config else ""
columns_mapping = yaml_config.get("columns_mapping", {})

# Initialize logger
logger = get_logger()


def get_initial_glossary_words(initial_glossary_words_path: str) -> dict:
    """Create initial glossary words from an Excel file."""
    try:
        initial_glossary_words_df = pd.read_excel(
            initial_glossary_words_path, engine="openpyxl", sheet_name=None
        )
    except Exception as e:
        logger.error(f"Error reading Excel file: {e}")
        return {}

    categories = ["product_names", "category_names", "color_names_textures"]
    return {
        category: list(initial_glossary_words_df[category]["ENGLISH"])
        for category in categories
    }


def llm_extract_translation(
    src, tgt, target_language, version, prompt, model=MODEL, temperature=TEMPERATURE
):
    """Extract translation using LLM."""
    try:
        response = completion(
            model=model,
            messages=[
                {
                    "content": prompt.format(
                        src=src,
                        tgt=tgt,
                        version=version,
                        target_language=target_language,
                    ),
                    "role": "user",
                }
            ],
            temperature=temperature,
        )
        return response["choices"][0]["message"]["content"].strip()
    except Exception as e:
        logger.error(f"Error during LLM call: {e}")
        return None


def process_item(args):
    """Helper function to process individual items in parallel."""
    (
        src,
        tgt,
        target_language,
        version,
        term,
        glossary_category,
        prompt,
        max_retries,
        src_col,
        tgt_col,
    ) = args
    translation = None

    for _ in range(max_retries):
        translation = llm_extract_translation(
            src, tgt, target_language, version, prompt
        )
        if translation:
            break
        time.sleep(10)

    log_message = f"Processed glossary category: {glossary_category}\n"
    log_message += f"Source column: {src_col}\n"
    log_message += f"Target column: {tgt_col}\n"
    log_message += f"Source text: {src}\n"
    log_message += f"Target text: {tgt}\n"
    log_message += f"Version: {version}\n"
    if not translation or translation.lower() == "not found":
        return None
    else:
        log_message += f"Translation found: {translation}"
    log_message += "\n" + "=" * 40 + "\n" + "=" * 40
    logger.info(log_message)

    return {"category": glossary_category, "english": term, "translation": translation}


def create_glossary_from_initial_words(
    initial_words, product_df, target_language, columns_mapping, prompt, max_retries=10
):
    """Create glossary from initial words using parallel processing."""
    new_glossary = {
        glossary_category: pd.DataFrame(columns=["ENGLISH", target_language])
        for glossary_category in initial_words.keys()
    }

    # Prepare tasks for parallel processing
    tasks = []
    processed_terms = set()

    for src_col, tgt_col in columns_mapping.get(target_language, {}).items():
        for _, row in product_df.iterrows():
            src = str(row[src_col]).strip()
            tgt = str(row[tgt_col]).strip()

            for glossary_category, terms in initial_words.items():
                for term in terms:
                    if term in processed_terms:
                        continue

                    versions = term.split("|")
                    for version in versions:
                        if version.lower() in src.lower():
                            tasks.append(
                                (
                                    src,
                                    tgt,
                                    target_language,
                                    version,
                                    term,
                                    glossary_category,
                                    prompt,
                                    max_retries,
                                    src_col,
                                    tgt_col,
                                )
                            )
                            processed_terms.add(term)
                            break

    # Process items in parallel
    nb_error = 0
    with multiprocessing.Pool(processes=3) as pool:  # multiprocessing.cpu_count()
        results = list(
            tqdm(
                pool.imap(process_item, tasks),
                total=len(tasks),
                desc="Processing items in parallel",
            )
        )

    # Process results
    for result in results:
        if result is None:
            nb_error += 1
            continue

        category = result["category"]
        new_glossary[category] = pd.concat(
            [
                new_glossary[category],
                pd.DataFrame(
                    {
                        "ENGLISH": [result["english"]],
                        target_language: [result["translation"]],
                    }
                ),
            ],
            ignore_index=True,
        )

    logger.info(f"Number of errors encountered: {nb_error}")
    return new_glossary


if __name__ == "__main__":
    # Load data
    try:
        product_df = pd.read_excel("data/raw/all_products.xlsx", engine="openpyxl")
    except Exception as e:
        logger.error(f"Error reading Excel file: {e}")
        product_df = pd.DataFrame()

    initial_words = get_initial_glossary_words(
        "data/glossary/processed_glossary_words.xlsx"
    )

    # Create timestamped directory
    output_directory = create_timestamped_directory(
        directory="data/glossary", filename_prefix="glossary"
    )

    for target_language in ["JAPANESE", "KOREAN", "SPANISH", "ITALIAN"]:
        # Generate glossary
        new_glossary = create_glossary_from_initial_words(
            initial_words, product_df, target_language, columns_mapping, prompt=PROMPT
        )
        output_path = os.path.join(
            output_directory, f"glossary_{target_language.lower()}.xlsx"
        )

        # Save glossary to Excel file
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            for category, df in new_glossary.items():
                df.to_excel(writer, sheet_name=category, index=False)
        logger.info(f"Saved glossary to {output_path}")
