import textdistance
from app.algorithms.base import get_fields


def score_textdistance(query: str, entry: dict, **kwargs) -> float:
    """
    Jaro-Winkler similarity — gives extra weight to matching prefixes.
    Works well for person and organization names.
    """
    q = query.lower().strip()
    best = 0.0
    for field in get_fields(entry):
        f = field.lower()
        if not f:
            continue
        similarity = textdistance.jaro_winkler(q, f)
        best = max(best, round(similarity, 3))
    return best