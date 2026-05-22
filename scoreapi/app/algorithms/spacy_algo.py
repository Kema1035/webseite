import numpy as np
from app.algorithms.fuzzy import score_fuzzy


def score_spacy(query: str, entry: dict, **kwargs) -> float:
    """
    Semantic similarity using pre-computed spaCy word vectors.
    Falls back to fuzzy matching if query has no vector.

    Required kwargs:
        idx           (int)        : index of entry in ALL_ENTRIES
        q_doc         (spacy.Doc)  : pre-computed query document
        entry_vectors (list)       : pre-computed entry vectors
    """
    idx           = kwargs.get("idx")
    q_doc         = kwargs.get("q_doc")
    entry_vectors = kwargs.get("entry_vectors")

    if q_doc is None or entry_vectors is None or idx is None:
        return score_fuzzy(query, entry)

    # Hybrid-Fallback: unknown word → use fuzzy
    if not q_doc.has_vector:
        return score_fuzzy(query, entry)

    v1 = q_doc.vector
    v2 = entry_vectors[idx]

    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)

    if norm1 == 0 or norm2 == 0:
        return 0.0

    score = np.dot(v1, v2) / (norm1 * norm2)
    return round(float(score), 3)