import Levenshtein
from app.algorithms.base import get_fields


def score_levenshtein(query: str, entry: dict, **kwargs) -> float:
    """
    Normalized edit distance similarity.
    Score = 1 - (distance / max(len(query), len(field)))
    """
    q = query.lower().strip()
    best = 0.0
    for field in get_fields(entry):
        f = field.lower()
        if not f:
            continue
        distance = Levenshtein.distance(q, f)
        max_len = max(len(q), len(f))
        if max_len == 0:
            continue
        similarity = 1.0 - (distance / max_len)
        best = max(best, round(similarity, 3))
    return best