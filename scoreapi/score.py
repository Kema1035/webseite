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
  - spacy        : Semantic similarity via spaCy word vectors

Run:
    pip install fastapi uvicorn rapidfuzz textdistance python-Levenshtein SPARQLWrapper spacy
    python -m spacy download de_core_news_md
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
import spacy

# Load spaCy model once at startup
nlp = spacy.load("de_core_news_md")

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
                "description":  row.get("description", "").strip(),
            })
    return entries

ALL_ENTRIES = load_csv()

import numpy as np

# PRE-VEKTORISIERUNG (Performance-Optimierung)
# Um eine Echtzeit-Suche zu garantieren, berechnen wir die Vektoren der CSV-Daten
# einmalig beim Serverstart. Das spart enorme Rechenleistung bei jeder Suchanfrage.
print("Calculating vectors for spaCy...")
ENTRY_VECTORS = []
for entry in ALL_ENTRIES:
    # Wir kombinieren Name, Organisation und Beschreibung für einen ganzheitlichen Kontext
    text = f"{entry['name']} {entry['organization']} {entry['description']}".lower()
    doc = nlp(text)
    # Speicherung des 300-dimensionalen Vektors im RAM
    ENTRY_VECTORS.append(doc.vector if doc.has_vector else np.zeros((nlp.vocab.vectors_length,)))
print("Vectors ready!")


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
    """
    q = query.lower().strip()
    if not q:
        return []

    if q in wikidata_cache:
        return wikidata_cache[q]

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
        sparql.setReturnFormat(JSON)
        results = sparql.query().convert()
        bindings = results["results"]["bindings"]
        related = [b["relatedLabel"]["value"].lower() for b in bindings if "relatedLabel" in b]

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
    Fetches related terms and boosts score if they appear in entry fields.
    """
    base_score = score_fuzzy(query, entry)
    related_terms = get_related_terms(query.lower().strip())

    if related_terms:
        entry_text = " ".join(get_fields(entry)).lower()
        for term in related_terms:
            if term and term in entry_text:
                base_score = max(base_score, 0.3) + 0.3
                break

    return min(round(base_score, 3), 1.0)


# ── Algorithm 6: spaCy Semantic Similarity ───────────
def score_spacy(query: str, entry: dict, idx: int, q_doc=None) -> float:
    # Falls der Vektor der Anfrage noch nicht existiert, wird er hier erstellt
    if q_doc is None:
        q_doc = nlp(query.lower().strip())

    # HYBRID-FALLBACK (Fehlertoleranz)
    # Erkennt spaCy ein Wort nicht (z.B. Tippfehler oder Eigennamen ohne Vektor),
    # schaltet das System automatisch auf Fuzzy-Matching (Zeichenvergleich) um.
    if not q_doc.has_vector:
        return score_fuzzy(query, entry)

    # Abruf der vorberechneten Vektoren
    v1 = q_doc.vector
    v2 = ENTRY_VECTORS[idx] # Берем уже готовый вектор из памяти

    # COSINUS-ÄHNLICHKEIT (Mathematische Berechnung)
    # Wir berechnen den Winkel zwischen den Vektoren im semantischen Raum.
    # Ein Wert nahe 1.0 bedeutet eine sehr hohe inhaltliche Übereinstimmung.
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)

    if norm1 == 0 or norm2 == 0:
        return 0.0
    # Effiziente Matrix-Berechnung mittels NumPy
    score = np.dot(v1, v2) / (norm1 * norm2)
    return round(float(score), 3)


# ── Algorithm registry ────────────────────────────────
# To add a new algorithm: add one entry here. Nothing else needs to change.
ALGORITHMS = {
    "perfect":      score_perfect,
    "levenshtein":  score_levenshtein,
    "textdistance": score_textdistance,
    "fuzzy":        score_fuzzy,
    "wikidata":     score_wikidata,
    "spacy":        score_spacy,
}

DEFAULT_ALGORITHM = "fuzzy"


# ── API endpoints ─────────────────────────────────────
class SearchResult(BaseModel):
    id: str
    type: str
    name: str
    organization: str
    email: str
    description: str
    score: float


@app.get("/search", response_model=list[SearchResult])
def search(
        q: str = "",
        algorithm: str = Query(default=DEFAULT_ALGORITHM, description="Scoring algorithm to use")
):
    scoring_fn = ALGORITHMS.get(algorithm, ALGORITHMS[DEFAULT_ALGORITHM])

    if not q.strip():
        return [{**entry, "score": 1.0} for entry in ALL_ENTRIES]

    # QUERY-OPTIMIERUNG
    # Der nlp-Prozess für die Suchanfrage wird nur EINMAL pro Request ausgeführt,
    # nicht innerhalb der Schleife. Das verhindert CPU-Spitzen.
    q_doc = None
    if algorithm == "spacy":
        q_doc = nlp(q.lower().strip())

    results = []
    # Iteration über alle Einträge mit direktem Index-Zugriff auf die Vektoren
    for idx, entry in enumerate(ALL_ENTRIES):
        if algorithm == "spacy":
            # Передаем индекс и готовый вектор запроса
            score = score_spacy(q, entry, idx, q_doc)
        else:
            score = scoring_fn(q, entry)

        if score > 0:
            results.append({**entry, "score": score})

    # Sortierung nach Relevanz (höchster Score zuerst)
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