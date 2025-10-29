import pandas as pd
from pathlib import Path
import logging
from fastapi import HTTPException
from typing import Dict, List
import os
import sys

# Add the backend directory to the Python path when running directly
if __name__ == "__main__":
    backend_dir = Path(__file__).parent.parent
    sys.path.insert(0, str(backend_dir))

from api.schemas.glossary import GlossaryEntry

logger = logging.getLogger(__name__)


def get_glossary_file_path(language: str) -> Path:
    """Get the path to the glossary Excel file for a given language."""
    glossary_dir = os.path.join("data", "glossary")

    possible_name = f"glossary_{language.lower()}_clean.xlsx"
    file_path = os.path.join(glossary_dir, possible_name)
    if Path(file_path).exists():
        return Path(file_path)

    raise FileNotFoundError(
        f"No glossary file found for language '{language}' in {glossary_dir}"
    )


def load_glossary_from_excel(language: str) -> Dict[str, List[GlossaryEntry]]:
    """Load glossary entries from Excel file."""
    try:
        file_path = get_glossary_file_path(language)
        logger.info(f"Loading glossary from: {file_path}")

        # Read all sheets from the Excel file
        excel_data = pd.read_excel(file_path, sheet_name=None)

        glossary_data = {}

        for sheet_name, df in excel_data.items():
            entries = []

            english_col = "ENGLISH"
            target_col = language.upper()
            status_col = "STATUS"

            for _, row in df.iterrows():
                english_term = str(row[english_col]).strip()
                target_term = str(row[target_col]).strip()
                status = str(row[status_col]).strip()

                # Skip empty or NaN values
                if (
                    pd.isna(row[english_col])
                    or pd.isna(row[target_col])
                    or not english_term
                    or not target_term
                ):
                    continue

                entry = GlossaryEntry(
                    language=language,
                    category=sheet_name,
                    english_version=english_term,
                    target_version=target_term,
                    status=status,
                )
                entries.append(entry)

            glossary_data[sheet_name] = entries

        return glossary_data

    except FileNotFoundError as e:
        logger.error(f"Glossary file not found: {e}")
        raise HTTPException(
            status_code=404, detail=f"Glossary file not found for language '{language}'"
        )
    except Exception as e:
        logger.error(f"Error loading glossary: {e}")
        raise HTTPException(status_code=500, detail=f"Error loading glossary: {str(e)}")


def save_glossary_to_excel(
    language: str, glossary_data: Dict[str, List[GlossaryEntry]]
):
    """Save glossary data back to Excel file."""
    try:
        file_path = get_glossary_file_path(language)

        with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
            for category, entries in glossary_data.items():
                if not entries:
                    continue

                # Create DataFrame for this category
                data = []
                for entry in entries:
                    data.append(
                        {
                            "ENGLISH": entry.english_version,
                            language.upper(): entry.target_version,
                            "STATUS": entry.status,
                        }
                    )

                df = pd.DataFrame(data)
                df.to_excel(writer, sheet_name=category, index=False)

        logger.info(f"Successfully saved glossary to {file_path}")

    except Exception as e:
        logger.error(f"Error saving glossary to Excel: {e}")
        raise HTTPException(status_code=500, detail=f"Error saving to Excel: {str(e)}")


if __name__ == "__main__":
    # Test the glossary functions
    test_language = "french"

    print(f"Testing glossary functions for language: {test_language}")

    try:
        # Test 1: Get glossary file path
        print("\n1. Testing get_glossary_file_path...")
        file_path = get_glossary_file_path(test_language)
        print(f"   Found file: {file_path}")

        # Test 2: Load glossary from Excel
        print("\n2. Testing load_glossary_from_excel...")
        glossary_data = load_glossary_from_excel(test_language)
        print(f"   Loaded {len(glossary_data)} categories")

        for category, entries in glossary_data.items():
            print(f"   - {category}: {len(entries)} entries")
            if entries:
                # Show first entry as example
                first_entry = entries[0]
                print(
                    f"     Example: '{first_entry.english_version}' -> '{first_entry.target_version}'"
                )

        # Test 3: Save glossary back to Excel (create a backup first)
        print("\n3. Testing save_glossary_to_excel...")
        # Create a test copy with modified data
        test_glossary = glossary_data.copy()

        # Add a test entry to first category
        if test_glossary:
            first_category = list(test_glossary.keys())[0]
            test_entry = GlossaryEntry(
                language=test_language,
                category=first_category,
                english_version="test_term",
                target_version="terme_test",
            )
            test_glossary[first_category].append(test_entry)
            print(f"   Added test entry to category '{first_category}'")

        # Note: Uncomment the line below to actually save (be careful with original data)
        # save_glossary_to_excel(test_language, test_glossary)
        print("   Save function test skipped (uncomment to actually save)")

        print("\n✅ All tests completed successfully!")

    except FileNotFoundError as e:
        print(f"\n❌ File not found error: {e}")
        print("Make sure the glossary file exists in the correct location")

    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback

        traceback.print_exc()
