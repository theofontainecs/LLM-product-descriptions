"""Process initial glossary words by removing duplicates, normalizing names, and cleaning up entries."""

import re

import pandas as pd

# List of color names
colors_textures = [
    "Black",
    "White",
    "Red",
    "Green",
    "Blue",
    "Navy",
    "Beige",
    "Grey",
    "Gray",
    "Mustard",
    "Taupe",
    "Purple",
    "Khaki",
    "Yellow",
    "Off-White",
    "Burgundy",
    "Orange",
    "Leather",
    "Gold",
    "Silver",
]

# Build regex pattern to match color followed by a space (whole word only)
color_pattern = re.compile(
    r"\b(?:" + "|".join(colors_textures) + r")\b\s*", re.IGNORECASE
)


def normalize_product_name(name):
    """Normalize product names by removing color keywords, ligatures, numbers, and trailing dots.

    - Removes color keywords with trailing space
    - Replaces ligatures
    - Removes numeric references
    - Removes trailing dots
    """
    if not isinstance(name, str):
        return name

    # Replace ligatures
    name = name.replace("œ", "oe").replace("Œ", "Oe")

    # Remove color names (case-insensitive)
    name = color_pattern.sub("", name)

    # Remove numeric references
    name = re.sub(r"\b\d+\b", "", name)

    # Remove trailing dots
    name = re.sub(r"\.$", "", name)

    return name.strip()


def clean_product_line(line):
    """Remove duplicate product entries from a '|' separated product line.

    Preserves order and trims whitespace.
    """
    # Split by '|' separator
    entries = re.split(r"\|", line)

    # Deduplicate while preserving order
    seen = set()
    deduplicated = []
    for item in entries:
        item = item.strip()
        if item not in seen:
            seen.add(item)
            deduplicated.append(item)

    # Rejoin into a clean single line
    return "|".join(deduplicated)


def process_sheet(df):
    """Process a single sheet of the Excel file.

    Deduplicates and normalizes product names in the 'ENGLISH' column.
    """
    normalized_names = set()

    # Process each English entry
    for entry in df["ENGLISH"]:
        if pd.isna(entry):
            continue

        entry = entry.strip()
        norm = normalize_product_name(entry)
        norm = clean_product_line(norm)

        # Split entries containing '|' and add each part separately
        parts = norm.split("|")
        for part in parts:
            part = part.strip()
            if part and part not in normalized_names:
                normalized_names.add(part)

    # Create new dataframe with deduplicated entries
    return pd.DataFrame({"ENGLISH": sorted(list(normalized_names))})


def main():
    """Main function to process the initial glossary Excel file and save the cleaned output."""
    # Read the Excel file with all sheets
    input_file = "data/glossary/initial_glossary_words.xlsx"
    output_file = "data/glossary/processed_glossary_words.xlsx"

    try:
        # Read all sheets
        excel_file = pd.read_excel(input_file, sheet_name=None)

        # Process each sheet and store results
        with pd.ExcelWriter(output_file) as writer:
            for sheet_name, df in excel_file.items():
                processed_df = process_sheet(df)
                processed_df.to_excel(writer, sheet_name=sheet_name, index=False)
                print(f"Processed {len(processed_df)} entries in sheet: {sheet_name}")

        print(f"\nProcessed file saved to: {output_file}")

    except Exception as e:
        print(f"Error processing file: {e}")


if __name__ == "__main__":
    main()
