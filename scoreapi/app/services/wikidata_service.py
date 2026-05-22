import json
import os
from functools import lru_cache
from SPARQLWrapper import SPARQLWrapper, JSON as SPARQL_JSON
from app.core.config import CACHE_FILE


class WikidataService:
    """
    Handles SPARQL queries to Wikidata and manages a persistent JSON cache.
    Cache is loaded from disk at startup and written back after each new query.
    """

    def __init__(self):
        self.cache: dict = {}
        self._load_cache()

    def _load_cache(self) -> None:
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                self.cache = json.load(f)

    def _save_cache(self) -> None:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=4)

    def get_related_terms(self, query: str) -> list[str]:
        """
        Returns a list of semantically related terms for the given query.
        Uses cache first, falls back to live Wikidata SPARQL query.
        """
        q = query.lower().strip()
        if not q:
            return []

        if q in self.cache:
            return self.cache[q]

        try:
            sparql = SPARQLWrapper("https://query.wikidata.org/sparql")
            sparql.addCustomHttpHeader("User-Agent", "SearchPortal/1.0 (university project)")

            sparql_query = f"""
            SELECT DISTINCT ?relatedLabel WHERE {{
              ?item rdfs:label "{q.capitalize()}"@en.
              {{
                ?item wdt:P31 ?related.
              }} UNION {{
                ?item wdt:P131 ?related.
              }} UNION {{
                ?item wdt:P361 ?related.
              }} UNION {{
                ?item wdt:P101 ?related.
              }}
              SERVICE wikibase:label {{
                bd:serviceParam wikibase:language "en,de".
                ?related rdfs:label ?relatedLabel.
              }}
            }} LIMIT 20
            """

            sparql.setQuery(sparql_query)
            sparql.setReturnFormat(SPARQL_JSON)
            results = sparql.query().convert()
            bindings = results["results"]["bindings"]
            related = [b["relatedLabel"]["value"].lower() for b in bindings if "relatedLabel" in b]

            self.cache[q] = related
            self._save_cache()
            return related

        except Exception:
            return []