import json
import re


def extract_french_english_from_source(source_text):
    """
    Extract French and English text from the complex source prompt.
    Returns tuple of (french_text, english_text, target_language)
    """
    # Extract target language from the source
    target_lang_match = re.search(r"Provide the translation in (\w+)", source_text)
    target_language = target_lang_match.group(1) if target_lang_match else "unknown"

    # Extract French version
    french_match = re.search(
        r"French version: (.*?)(?:\n\nEnglish version:|$)", source_text, re.DOTALL
    )
    french_text = french_match.group(1).strip() if french_match else ""

    # Extract English version
    english_match = re.search(
        r"English version: (.*?)(?:\n\nProvide the translation|$)",
        source_text,
        re.DOTALL,
    )
    english_text = english_match.group(1).strip() if english_match else ""

    return french_text, english_text, target_language


def reformat_dataset(input_path, output_path):
    """
    Reads a JSON list with entries {"source": "...", "target": "..."}.
    The 'source' contains complex prompts with French and English text.
    Outputs a JSON list of {"prompt": ..., "response": ...}.
    """
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    formatted = []
    for entry in data:
        src = entry["source"].strip()
        tgt = entry["target"].strip()

        # Extract French, English, and target language from the source
        french_text, english_text, target_language = extract_french_english_from_source(
            src
        )

        # Skip if we couldn't extract the texts
        if not french_text and not english_text:
            continue

        # Construct the simplified prompt
        prompt = (
            f"You are native in {target_language}. Translate the following French and English text to {target_language}:\n"
        )
        if french_text:
            prompt += f"French: {french_text}\n"
        if english_text:
            prompt += f"English: {english_text}\n"
        prompt += f"{target_language.title()}:"

        formatted.append({"prompt": prompt, "response": tgt})

    with open(output_path, "w", encoding="utf-8") as out:
        json.dump(formatted, out, ensure_ascii=False, indent=2)

    print(f"Reformatted {len(formatted)} entries from {input_path} to {output_path}")


reformat_dataset("all_lg.json", "train_all_lg.json")
