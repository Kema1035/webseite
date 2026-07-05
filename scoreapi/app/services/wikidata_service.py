import json
import os
import time
import logging
import requests
from app.core.config import CACHE_FILE

logger = logging.getLogger(__name__)

_RATE_LIMIT_SECONDS = 2.0
_last_request_time: float = 0.0

SPARQL_HEADERS = {
    "User-Agent": "Mozilla/5.0 SearchPortal/1.0 (university project; mailto:student@hs-mittweida.de)",
    "Accept": "application/sparql-results+json",
}


class WikidataService:
    """
    Handles SPARQL queries to Wikidata using requests instead of SPARQLWrapper.
    SPARQLWrapper gets rate-limited (429); requests with browser-like headers works fine.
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
        Returns semantically related terms for the given query via Wikidata SPARQL.
        Uses cache first. Falls back to empty list on error.
        """
        global _last_request_time

        q = query.lower().strip()
        if not q or len(q) < 3:
            return []

        if q in self.cache:
            logger.info(f"Wikidata cache hit for '{q}'")
            return self.cache[q]

        # Rate limiting
        elapsed = time.time() - _last_request_time
        if elapsed < _RATE_LIMIT_SECONDS:
            time.sleep(_RATE_LIMIT_SECONDS - elapsed)

        sparql_query = f"""
        SELECT DISTINCT ?relatedLabel WHERE {{
          {{
            ?item rdfs:label "{q.capitalize()}"@en.
          }} UNION {{
            ?item rdfs:label "{q.capitalize()}"@de.
          }}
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
            bd:serviceParam wikibase:language "de,en".
            ?related rdfs:label ?relatedLabel.
          }}
        }} LIMIT 30
        """

        try:
            _last_request_time = time.time()
            response = requests.get(
                "https://query.wikidata.org/sparql",
                params={"query": sparql_query, "format": "json"},
                headers=SPARQL_HEADERS,
                timeout=10,
            )
            response.raise_for_status()
            bindings = response.json()["results"]["bindings"]
            related = [b["relatedLabel"]["value"].lower() for b in bindings if "relatedLabel" in b]

            logger.info(f"Wikidata '{q}' → {related}")
            self.cache[q] = related
            self._save_cache()
            return related

        except Exception as e:
            logger.warning(f"Wikidata query failed for '{q}': {e}")
            self.cache[q] = []
            self._save_cache()
            return []