import textdistance
from app.algorithms.base import get_fields, preprocess


def score_textdistance(query: str, entry: dict, **kwargs) -> float:
    fields = kwargs.get("fields")
    q = preprocess(query)
    best = 0.0
    for field in get_fields(entry, fields):
        if not field:
            continue
        similarity = textdistance.jaro_winkler(q, field)
        best = max(best, round(similarity, 3))
    return best