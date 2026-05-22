from app.algorithms.base import get_fields
from app.algorithms.fuzzy import score_fuzzy


def score_wikidata(query: str, entry: dict, **kwargs) -> float:
    """
    Extends fuzzy matching with semantic knowledge from Wikidata.
    Fetches related terms and boosts score if they appear in entry fields.
    wikidata_service must be passed via kwargs.
    """
    wikidata_service = kwargs.get("wikidata_service")

    base_score = score_fuzzy(query, entry)

    if wikidata_service is None:
        return base_score

    related_terms = wikidata_service.get_related_terms(query.lower().strip())

    if related_terms:
        entry_text = " ".join(get_fields(entry)).lower()
        for term in related_terms:
            if term and term in entry_text:
                base_score = max(base_score, 0.3) + 0.3
                break

    return min(round(base_score, 3), 1.0)