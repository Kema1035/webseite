import Levenshtein
from app.algorithms.base import get_fields, preprocess


def score_levenshtein(query: str, entry: dict, **kwargs) -> float:
    fields = kwargs.get("fields")
    q = preprocess(query)
    best = 0.0
    for field in get_fields(entry, fields):
        if not field:
            continue
        distance = Levenshtein.distance(q, field)
        max_len = max(len(q), len(field))
        if max_len == 0:
            continue
        similarity = 1.0 - (distance / max_len)
        best = max(best, round(similarity, 3))
    return best