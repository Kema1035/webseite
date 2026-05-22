from app.algorithms import ALGORITHMS
from app.core.config import DEFAULT_ALGORITHM
from app.services.vector_service import VectorService
from app.services.wikidata_service import WikidataService


class SearchService:
    """
    Orchestrates the search process.
    Knows WHAT to do — delegates HOW to scoring algorithms.
    """

    def __init__(self, entries: list[dict], vector_service: VectorService, wikidata_service: WikidataService):
        self.entries = entries
        self.vector_service = vector_service
        self.wikidata_service = wikidata_service

    def search(self, query: str, algorithm: str = DEFAULT_ALGORITHM) -> list[dict]:
        # Empty query — return all entries
        if not query.strip():
            return [{**entry, "score": 1.0} for entry in self.entries]

        scoring_fn = ALGORITHMS.get(algorithm, ALGORITHMS[DEFAULT_ALGORITHM])

        # Pre-compute query doc once for spaCy (not inside the loop)
        q_doc = None
        if algorithm == "spacy":
            q_doc = self.vector_service.get_query_doc(query)

        results = []
        for idx, entry in enumerate(self.entries):
            score = scoring_fn(
                query,
                entry,
                idx=idx,
                q_doc=q_doc,
                entry_vectors=self.vector_service.entry_vectors,
                wikidata_service=self.wikidata_service,
            )
            if score > 0:
                results.append({**entry, "score": score})

        results.sort(key=lambda x: x["score"], reverse=True)
        return results

    def get_algorithm_names(self) -> list[str]:
        return list(ALGORITHMS.keys())