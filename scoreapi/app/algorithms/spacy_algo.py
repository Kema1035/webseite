import numpy as np
from app.algorithms.base import preprocess
from app.algorithms.fuzzy import score_fuzzy


def score_spacy(query: str, entry: dict, **kwargs) -> float:
    idx           = kwargs.get("idx")
    q_doc         = kwargs.get("q_doc")
    entry_vectors = kwargs.get("entry_vectors")
    fields        = kwargs.get("fields")

    if q_doc is None or entry_vectors is None or idx is None:
        return score_fuzzy(query, entry, fields=fields)

    if not q_doc.has_vector:
        return score_fuzzy(query, entry, fields=fields)

    v1 = q_doc.vector
    v2 = entry_vectors[idx]

    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)

    if norm1 == 0 or norm2 == 0:
        return 0.0

    score = np.dot(v1, v2) / (norm1 * norm2)
    return round(float(score), 3)