import argparse
import yaml
import pandas as pd
import os
import glob
import asyncio
from pathlib import Path
import re
from .master_description import DescriptionGenerator as MasterDescriptionGenerator
from .multilingual_description import (
    DescriptionGenerator as MultilingualDescriptionGenerator,
)
from api.api_utils import job_status, update_job_status

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MASTER_PROMPT_PATH = os.path.join(BASE_DIR, "../config/prompts/master_description.yaml")
PROMPT_PATH = os.path.join(BASE_DIR, "../config/prompts/description.yaml")


def extract_collection_code(categories: str) -> str:
    """
    Extract the collection code (e.g., fw23, w25, ss25) from the 'categories' column.
    """
    # Looks for a pattern like 'fw23', 'w25', 'ss25', etc.
    # This regex matches a single or double letter followed by two digits.
    match = re.search(
        r"(?:^|[_,])([fsw]{1,2}\d{2})(?=[_,]|$)", categories, re.IGNORECASE
    )
    if match:
        return match.group(1).lower()
    return ""


def get_product_info_by_language(product_row, target_lang):
    """
    Get product information in the specified language from the product row.
    """
    # Language mapping for column suffixes
    lang_mapping = {
        "french": "fr_FR",
        "english": "en_US",
        "spanish": "es_ES",
        "italian": "it_IT",
        "german": "de_DE",
        "korean": "ko_KR",
        "japanese": "ja_JP",
    }

    lang_code = lang_mapping.get(target_lang, "fr_FR")  # Default to French

    try:
        product_subtitle = product_row[f"product_subtitle-{lang_code}"].values[0]
    except KeyError:
        product_subtitle = product_row["product_subtitle-fr_FR"].values[
            0
        ]  # Fallback to French

    try:
        description = product_row[
            f"ecommerce_description-{lang_code}-ecommerce"
        ].values[0]
    except KeyError:
        description = product_row["ecommerce_description-fr_FR-ecommerce"].values[
            0
        ]  # Fallback to French

    try:
        fit_sizing = product_row[f"fit_sizing_ecomm-{lang_code}-ecommerce"].values[0]
    except KeyError:
        fit_sizing = product_row["fit_sizing_ecomm-fr_FR-ecommerce"].values[
            0
        ]  # Fallback to French

    try:
        name = product_row[f"ecommerce_name-{lang_code}-ecommerce"].values[0]
    except KeyError:
        name = product_row["ecommerce_name-fr_FR-ecommerce"].values[
            0
        ]  # Fallback to French

    return product_subtitle, description, fit_sizing, name


async def generate_language_description(
    multilingual_gen, product_row, lang, french_description, image_paths, semaphore
):
    """
    Generate description for a specific language asynchronously with semaphore control.
    """
    async with semaphore:  # Limit concurrent requests
        try:
            # Get product info in the target language
            lang_product_subtitle, lang_description, lang_fit_sizing, lang_name = (
                get_product_info_by_language(product_row, lang)
            )

            # Generate description using async method
            translated_description = (
                await multilingual_gen.generate_product_description_async(
                    product_subtitle=lang_product_subtitle,
                    description=lang_description,
                    fit_sizing=lang_fit_sizing,
                    name=lang_name,
                    master_description=french_description,
                    image_paths=image_paths,
                    target_lang=lang,
                )
            )

            return lang, translated_description
        except Exception as e:
            print(f"❌ Erreur pour la langue {lang}: {e}")
            return lang, f"Erreur: {str(e)}"


async def main_async(
    job_id: str = None, config_path: str = None, output_file_path: str = None
):
    """Version async pour être appelée depuis FastAPI"""
    try:
        await async_main(job_id, config_path)
        return True
    except Exception as e:
        print(f"❌ Erreur dans main_async: {e}")
        return False


async def async_main(job_id: str = None, config_path: str = None):
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
    with open(MASTER_PROMPT_PATH, "r") as f:
        master_prompt_template = yaml.safe_load(f)["prompt"]
    with open(PROMPT_PATH, "r") as f:
        multilingual_prompt_template = yaml.safe_load(f)["prompt"]

    # Configuration
    input_excel = config["input_excel"]
    images_dir = config["images_dir"]
    output_excel = config["output_excel"]
    max_products = config.get("max_products", None)  # Limite optionnelle
    max_concurrent_requests = config.get(
        "max_concurrent_requests", 3
    )  # Limite des requêtes simultanées
    model = config.get("model", "gpt-4.1")
    backend = config.get("backend", "openai")

    target_languages = ["english", "spanish", "italian", "german", "korean", "japanese"]

    all_products = pd.read_excel(input_excel)

    skus = all_products["code"].tolist()
    if max_products:
        skus = skus[:max_products]
        print(
            f"🔢 Limitation activée: traitement de {max_products} produits sur {len(all_products)}"
        )

    master_gen = MasterDescriptionGenerator(
        model=model, backend=backend, prompt_template=master_prompt_template
    )
    multilingual_gen = MultilingualDescriptionGenerator(
        model=model, backend=backend, prompt_template=multilingual_prompt_template
    )

    # Create semaphore to limit concurrent API calls
    semaphore = asyncio.Semaphore(max_concurrent_requests)

    output_data = []

    for i, sku in enumerate(skus):
        print(f"\n📦 Traitement du SKU: {sku} ({i + 1}/{len(skus)})")

        # Find all images for the SKU
        pattern = os.path.join(images_dir, f"{sku}*.jpg")
        image_paths = glob.glob(pattern)
        print(f"📸 Trouvé {len(image_paths)} image(s)")

        # Information of the product
        product_row = all_products.loc[all_products["code"] == sku]
        if product_row.empty:
            print(f"⚠️ SKU {sku} non trouvé dans l'Excel")
            continue

        product_subtitle, description, fit_sizing, name = get_product_info_by_language(
            product_row, "french"
        )
        collection = product_row[
            "categories"
        ].values[
            0
        ]  # category sometimes contains the collection name, ex : ecommerce,fw23_ecommerce_allocation -> fw23 is the collection name
        collection_name = extract_collection_code(collection)

        # 1. Generate master description in french
        french_description = await master_gen.generate_product_description(
            product_subtitle=product_subtitle,
            description=description,
            fit_sizing=fit_sizing,
            name=name,
            image_paths=image_paths,
            target_lang="french",
            collection_name=collection_name,
        )

        sku_data = {"sku": sku, "description-fr_FR": french_description}

        # 2. Generate multilingual descriptions in parallel
        tasks = []
        for lang in target_languages:
            task = generate_language_description(
                multilingual_gen,
                product_row,
                lang,
                french_description,
                image_paths,
                semaphore,
            )
            tasks.append(task)

        # Execute all language generations in parallel
        results = await asyncio.gather(*tasks)

        lang_mapping = {
            "french": "fr_FR",
            "english": "en_US",
            "spanish": "es_ES",
            "italian": "it_IT",
            "german": "de_DE",
            "korean": "ko_KR",
            "japanese": "ja_JP",
        }
        
        # Process results
        for lang, translated_description in results:
            sku_data[f"description_{lang_mapping[lang]}"] = translated_description

        output_data.append(sku_data)

        # Progress avec format compatible avec le parser
        current = i + 1
        total = len(skus)
        progress = int((current / total) * 100)
        print(f"Progress: {current}/{total} ({progress}%)")
        print(f"📊 Progression globale: {progress}%")

        # Update job status
        update_job_status(
            job_id=job_id,
            status="in_progress",
            progress=progress,
            message=f"Traitement du SKU {sku} ({current}/{total})",
        )

    # Save output to Excel
    df_output = pd.DataFrame(output_data)
    df_output.to_excel(output_excel, index=False)
    print(f"\n Descriptions sauvegardées dans {output_excel}")
    print(f"📝 {len(df_output)} produits traités au total")
