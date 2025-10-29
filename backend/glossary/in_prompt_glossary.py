"""Glossary utilities for in-prompt translation term matching and formatting."""

import os

import nltk
from nltk.stem import SnowballStemmer
import pandas as pd

# Download required NLTK data
try:
    nltk.download("punkt_tab", quiet=True)  # New tokenizer for newer NLTK versions
except Exception:
    nltk.download("punkt", quiet=True)  # Fallback to older tokenizer


def is_glossary_term_present(english_text: str, glossary_term: str) -> bool:
    """Check if a glossary term is present in the English text using stemming and tokenization."""
    stemmer = SnowballStemmer("english")

    def normalize(text):
        return " ".join(
            stemmer.stem(word.lower())
            for word in nltk.word_tokenize(text, language="english")
        )

    normalized_text = normalize(english_text)
    normalized_term = normalize(glossary_term)

    return normalized_term in normalized_text


def get_relevant_glossary_words(
    english_text: str, target_lang: str
) -> list[tuple[str, str]]:
    """Return relevant glossary word pairs for the given English text and target language."""
    glossary_path = os.path.join(
        "data", "glossary", f"glossary_{target_lang.lower()}_clean.xlsx"
    )
    glossary = pd.read_excel(glossary_path, sheet_name=None)

    relevant_words = []

    for _sheet, df in glossary.items():
        # First column is English and the second is the target language
        english_terms = df.iloc[:, 0]
        target_terms = df.iloc[:, 1]
        statuses = df.iloc[:, 2] if df.shape[1] > 2 else None
        
        for en_terms, target_term, status in zip(english_terms, target_terms, statuses):
            for en_term in str(en_terms).split("|"):
                if pd.notna(en_term) and pd.notna(target_term) and status=="approved":  # Check for NaN values
                    if is_glossary_term_present(english_text, str(en_term)):
                        relevant_words.append((str(en_term), str(target_term)))

    return relevant_words


def format_glossary_terms(relevant_words: list[tuple[str, str]]) -> str:
    """Format relevant glossary word pairs for prompt inclusion."""
    formatted_terms = []
    for en_term, target_term in relevant_words:
        formatted_terms.append(f"{en_term} -> {target_term}")
    return "\n".join(formatted_terms)


if __name__ == "__main__":
    # Example usage
    english_text = """Cardigan in classic merino wool.

    Jersey stitch
    Red Ami de Coeur chest embroidery
    57 cm center back length (size S)
    Made in Portugal (with love)

    REF: BFFKC111.KN0025.001"""

    target_lang = "french"

    relevant_terms = get_relevant_glossary_words(english_text, target_lang)
    print("Relevant glossary terms found:")
    for en_term, target_term in relevant_terms:
        print(f"{en_term} -> {target_term}")
