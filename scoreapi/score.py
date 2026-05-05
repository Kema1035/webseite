"""
Python Scoring API
------------------
Reads data.csv, scores entries against a search query,
returns results sorted by score descending.

Supported algorithms:
  - perfect      : exact match only (1.0 or 0.0)
  - levenshtein  : edit distance based scoring
  - textdistance : Jaro-Winkler similarity
  - fuzzy        : RapidFuzz partial ratio
  - wikidata     : Fuzzy + semantic expansion via Wikidata

Run:
    pip install fastapi uvicorn rapidfuzz textdistance python-Levenshtein SPARQLWrapper
    python score.py
"""

from fastapi import FastAPI, Query
from pydantic import BaseModel
import csv, os, json
from functools import lru_cache

import Levenshtein
import textdistance
from rapidfuzz import fuzz
from SPARQLWrapper import SPARQLWrapper, JSON

app = FastAPI()

# ── Load CSV once at startup ──────────────────────────
DATA_FILE = os.path.join(os.path.dirname(__file__), "../src/main/resources/data.csv")

def load_csv():
    entries = []
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            entries.append({
                "id":           row.get("id", "").strip(),
                "type":         row.get("type", "").strip(),
                "name":         row.get("name", "").strip(),
                "organization": row.get("organization", "").strip(),
                "email":        row.get("email", "").strip(),
                "city":         row.get("city", "").strip(),
                "description":  row.get("description", "").strip(),
            })
    return entries

ALL_ENTRIES = load_csv()


# ── Wikidata cache ────────────────────────────────────
CACHE_FILE = os.path.join(os.path.dirname(__file__), "wikidata_cache.json")

if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        wikidata_cache = json.load(f)
else:
    wikidata_cache = {}


@lru_cache(maxsize=500)
def get_related_terms(query: str) -> list:
    """
    Queries Wikidata for terms semantically related to the query.
    Returns a list of related labels (e.g. for 'Mittweida' -> ['Sachsen', 'Germany', ...])
    These are used to expand the search beyond literal text matching.
    """
    q = query.lower().strip()
    if not q:
        return []

    # Check file cache first
    if q in wikidata_cache:
        return wikidata_cache[q]

    try:
        sparql = SPARQLWrapper("https://query.wikidata.org/sparql")
        sparql.addCustomHttpHeader("User-Agent", "SearchPortal/1.0 (university project)")

        # Fetch the item and its related labels:
        # - instance of (P31)
        # - located in (P131)
        # - part of (P361)
        # - has part (P527)
        # - field of work (P101)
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
        sparql.setReturnFormat(JSON)
        results = sparql.query().convert()
        bindings = results["results"]["bindings"]

        related = [b["relatedLabel"]["value"].lower() for b in bindings if "relatedLabel" in b]

        # Save to cache
        wikidata_cache[q] = related
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(wikidata_cache, f, ensure_ascii=False, indent=4)

        return related

    except Exception:
        return []


# ── Helper: get all searchable fields of an entry ────
def get_fields(entry: dict) -> list[str]:
    return [
        entry.get("name", ""),
        entry.get("organization", ""),
        entry.get("city", ""),
        entry.get("description", ""),
        entry.get("type", ""),
    ]


# ── Algorithm 1: Perfect Match ────────────────────────
def score_perfect(query: str, entry: dict) -> float:
    """
    Returns 1.0 if any field exactly matches the query, otherwise 0.0.
    Case-insensitive.
    """
    q = query.lower().strip()
    for field in get_fields(entry):
        if field.lower() == q:
            return 1.0
    return 0.0


# ── Algorithm 2: Levenshtein Distance ────────────────
def score_levenshtein(query: str, entry: dict) -> float:
    """
    Normalized edit distance similarity.
    Score = 1 - (distance / max(len(query), len(field)))
    """
    q = query.lower().strip()
    best = 0.0
    for field in get_fields(entry):
        f = field.lower()
        if not f:
            continue
        distance = Levenshtein.distance(q, f)
        max_len = max(len(q), len(f))
        if max_len == 0:
            continue
        similarity = 1.0 - (distance / max_len)
        best = max(best, round(similarity, 3))
    return best


# ── Algorithm 3: Text Similarity (Jaro-Winkler) ──────
def score_textdistance(query: str, entry: dict) -> float:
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


# ── Algorithm 4: Fuzzy Matching (RapidFuzz) ──────────
def score_fuzzy(query: str, entry: dict) -> float:
    """
    RapidFuzz partial_ratio — best for partial/substring searches.
    "Max" matches "Max Mustermann" with score 1.0.
    """
    q = query.lower().strip()
    best = 0.0
    for field in get_fields(entry):
        f = field.lower()
        if not f:
            continue
        ratio = fuzz.partial_ratio(q, f) / 100.0
        best = max(best, round(ratio, 3))
    return best


# ── Algorithm 5: Wikidata semantic expansion ─────────
def score_wikidata(query: str, entry: dict) -> float:
    """
    Extends fuzzy matching with semantic knowledge from Wikidata.

    Step 1: Run normal fuzzy matching as base score.
    Step 2: Fetch related terms for the query from Wikidata.
            E.g. query "Mittweida" -> related: ["Sachsen", "Germany", "city"]
    Step 3: Check if any related term appears in the entry's fields.
            If yes, add a semantic bonus (0.3) to the base score.

    This way searching "Mittweida" can also find entries tagged with "Sachsen",
    and searching "Informatik" can find entries mentioning "Computer Science".
    """
    # Step 1: base score via fuzzy
    base_score = score_fuzzy(query, entry)

    # Step 2: get related terms from Wikidata
    related_terms = get_related_terms(query.lower().strip())

    if related_terms:
        # Combine all entry fields into one searchable text
        entry_text = " ".join(get_fields(entry)).lower()

        # Step 3: check if any related term appears in entry fields
        for term in related_terms:
            if term and term in entry_text:
                # Semantic match found — boost the score
                base_score = max(base_score, 0.3) + 0.3
                break  # one match is enough for the bonus

    return min(round(base_score, 3), 1.0)


# ── Algorithm registry ────────────────────────────────

ALGORITHMS = {
    "perfect":      score_perfect,
    "levenshtein":  score_levenshtein,
    "textdistance": score_textdistance,
    "fuzzy":        score_fuzzy,
    "wikidata":     score_wikidata,
}

DEFAULT_ALGORITHM = "fuzzy"


# ── API endpoints ─────────────────────────────────────
class SearchResult(BaseModel):
    id: str
    type: str
    name: str
    organization: str
    email: str
    city: str
    description: str
    score: float


@app.get("/search", response_model=list[SearchResult])
def search(
        q: str = "",
        algorithm: str = Query(default=DEFAULT_ALGORITHM, description="Scoring algorithm to use")
):
    scoring_fn = ALGORITHMS.get(algorithm, ALGORITHMS[DEFAULT_ALGORITHM])

    # Empty query — return all entries
    if not q.strip():
        return [{**entry, "score": 1.0} for entry in ALL_ENTRIES]

    results = []
    for entry in ALL_ENTRIES:
        score = scoring_fn(q, entry)
        if score > 0:
            results.append({**entry, "score": score})

    results.sort(key=lambda x: x["score"], reverse=True)
    return results


@app.get("/algorithms")
def get_algorithms():
    return {
        "algorithms": list(ALGORITHMS.keys()),
        "default": DEFAULT_ALGORITHM
    }


@app.get("/health")
def health():
    return {"status": "ok", "entries_loaded": len(ALL_ENTRIES)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)