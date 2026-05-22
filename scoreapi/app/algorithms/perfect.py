from app.algorithms.base import get_fields


def score_perfect(query: str, entry: dict, **kwargs) -> float:
    """
    Returns 1.0 if any field exactly matches the query, otherwise 0.0.
    Case-insensitive.
    """
    q = query.lower().strip()
    for field in get_fields(entry):
        if field.lower() == q:
            return 1.0
    return 0.0