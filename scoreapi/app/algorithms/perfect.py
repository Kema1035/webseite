from app.algorithms.base import get_fields, preprocess


def score_perfect(query: str, entry: dict, **kwargs) -> float:
    fields = kwargs.get("fields")
    q = preprocess(query)
    for field in get_fields(entry, fields):
        if field == q:
            return 1.0
    return 0.0