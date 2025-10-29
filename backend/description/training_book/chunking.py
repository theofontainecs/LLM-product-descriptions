import re

def split_into_main_sections(text):
    # Pattern: recongnizes the structure of the document like "1. TITLE", "2. TITLE", etc.
    pattern = r"(?=\n\d\.\n[A-Z\s&]+)"
    parts = re.split(pattern, text)

    sections = {}

    sections["Intro"] = parts[0].strip()

    for part in parts[1:]:
        lines = part.strip().splitlines()
        header = lines[1].strip()  # ligne juste après le "1." / "2." etc.
        body = "\n".join(lines[2:]).strip()
        sections[header] = body

    return sections
