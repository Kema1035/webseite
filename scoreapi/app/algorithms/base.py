import re
from typing import Protocol

# All available fields that can be searched
ALL_FIELDS = ["name", "organization", "email", "description"]

# Umlaut normalization map
_UMLAUTS = str.maketrans({
    "ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss",
    "Ä": "ae", "Ö": "oe", "Ü": "ue",
})


class ScoringAlgorithm(Protocol):
    """
    Protocol (interface) for all scoring algorithms.
    Every algorithm must implement __call__ with this signature.
    """
    def __call__(self, query: str, entry: dict, **kwargs) -> float:
        ...


def preprocess(text: str) -> str:
    """
    Normalizes a string before matching.

    Steps:
    1. Lowercase
    2. Normalize umlauts (ä→ae, ö→oe, ü→ue, ß→ss)
    3. Remove special characters (keep letters, digits, spaces)
    4. Collapse multiple spaces
    """
    text = text.lower().strip()
    text = text.translate(_UMLAUTS)
    text = re.sub(r"[^a-z0-9\s@._-]", " ", text)  # keep @ . _ - for emails
    text = re.sub(r"\s+", " ", text).strip()
    return text


def get_fields(entry: dict, fields: list[str] | None = None) -> list[str]:
    """
    Returns searchable text fields of an entry.
    If fields is None or empty, returns all fields.
    Values are preprocessed before returning.
    """
    selected = fields if fields else ALL_FIELDS
    return [preprocess(entry.get(f, "")) for f in selected if entry.get(f, "")]