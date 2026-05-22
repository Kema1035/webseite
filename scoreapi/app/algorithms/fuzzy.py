from rapidfuzz import fuzz
from app.algorithms.base import get_fields


def score_fuzzy(query: str, entry: dict, **kwargs) -> float:
    """
    RapidFuzz partial_ratio — best for partial/substring searches.
    'Max' matches 'Max Mustermann' with score 1.0.
    """
    q = query.lower().strip()
    best = 0.0
    for field in get_fields(entry):
        f = field.lower()
        if not f:
            continue
        ratio = fuzz.partial_ratio(q, f) / 100.0
        best = max(best, round(ratio, 3))
    return best