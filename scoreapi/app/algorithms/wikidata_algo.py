from app.algorithms.base import get_fields, preprocess
from app.algorithms.fuzzy import score_fuzzy


def score_wikidata(query: str, entry: dict, **kwargs) -> float:
    """
    Extends fuzzy matching with semantic knowledge from Wikidata.
    related_terms are pre-fetched once in SearchService (not per entry).
    """
    fields        = kwargs.get("fields")
    related_terms = kwargs.get("related_terms")  # pre-fetched before loop

    base_score = score_fuzzy(query, entry, fields=fields)

    if not related_terms:
        return base_score

    entry_text = " ".join(get_fields(entry, fields))
    for term in related_terms:
        if term and preprocess(term) in entry_text:
            base_score = min(base_score + 0.3, 1.0)
            break

    return round(base_score, 3)