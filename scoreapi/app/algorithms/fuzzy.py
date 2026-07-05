from rapidfuzz import fuzz
from app.algorithms.base import get_fields, preprocess


def score_fuzzy(query: str, entry: dict, **kwargs) -> float:
    fields = kwargs.get("fields")
    q = preprocess(query)
    best = 0.0
    for field in get_fields(entry, fields):
        if not field:
            continue
        ratio = fuzz.partial_ratio(q, field) / 100.0
        best = max(best, round(ratio, 3))
    return best