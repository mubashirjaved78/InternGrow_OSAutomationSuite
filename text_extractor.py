"""
Cortex - Regex Text Extractor Module
Extracts structured data (emails, phone numbers, URLs, or a custom
pattern) from a block of text using Python's re module.
"""

import re

# Pre-built patterns for common extraction needs
PATTERNS = {
    "Emails": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "Phone Numbers": r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}",
    "URLs": r"https?://[^\s\"'<>]+",
    "Dates (DD/MM/YYYY or DD-MM-YYYY)": r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
    "Hashtags": r"#\w+",
    "IP Addresses": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
}


def extract(text: str, pattern_name: str, custom_pattern: str = None) -> dict:
    """
    Runs the selected regex pattern against the given text.

    If pattern_name == "Custom", custom_pattern is used instead of the
    pre-built patterns dictionary.

    Returns: {"matches": [...], "count": int, "error": str_or_None}
    """
    if pattern_name == "Custom":
        regex = custom_pattern
    else:
        regex = PATTERNS.get(pattern_name)

    if not regex:
        return {"matches": [], "count": 0, "error": "No valid pattern selected."}

    try:
        matches = re.findall(regex, text)
        # findall can return tuples if the pattern has multiple groups —
        # flatten those into plain strings for display
        clean_matches = []
        for m in matches:
            if isinstance(m, tuple):
                clean_matches.append("".join(m))
            else:
                clean_matches.append(m)

        # Remove duplicates while preserving order
        seen = set()
        unique_matches = []
        for m in clean_matches:
            if m not in seen:
                seen.add(m)
                unique_matches.append(m)

        return {"matches": unique_matches, "count": len(unique_matches), "error": None}

    except re.error as e:
        return {"matches": [], "count": 0, "error": f"Invalid regex pattern: {e}"}


def extract_from_file(file_path: str, pattern_name: str, custom_pattern: str = None) -> dict:
    """Reads a text file and runs extract() on its contents."""
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        return extract(text, pattern_name, custom_pattern)
    except Exception as e:
        return {"matches": [], "count": 0, "error": f"Could not read file: {e}"}
