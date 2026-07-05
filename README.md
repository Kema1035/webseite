# Personen- und Organisationsverzeichnis

A full-stack search portal built with **Spring Boot** (Java) and **Python FastAPI**, featuring six different scoring algorithms including semantic search via spaCy and Wikidata.

---

## Architecture

```
Browser (Frontend)
       │
       │ HTTP (Port 8081)
       ▼
Spring Boot Server  ──────────────────────────────────
│  Controller / Service / Repository                  │
│  CSV Repository (fallback without Python)           │
──────────────────────────────────────────────────────
       │
       │ HTTP (Port 8000)
       ▼
Python FastAPI Scoring Server
│  Search Service
│  6 Scoring Algorithms
│  spaCy Vector Service (de_core_news_md)
│  Wikidata Service + persistent cache
       │
       │ SPARQL
       ▼
  Wikidata (query.wikidata.org)
```

**No database required** — all 2100 entries are stored in a single CSV file and loaded into memory at startup.

---

## Features

- **6 search algorithms** selectable via dropdown:
  | Algorithm | Method | Best for |
  |---|---|---|
  | `perfect` | Exact string match | Precise lookups |
  | `levenshtein` | Normalized edit distance | Typos and spelling variations |
  | `textdistance` | Jaro-Winkler similarity | Person and organization names |
  | `fuzzy` *(default)* | RapidFuzz partial ratio | Partial/substring searches |
  | `wikidata` | Fuzzy + SPARQL semantic expansion | Geographic/conceptual queries |
  | `spacy` | Cosine similarity of word vectors | Semantic similarity |

- **Field filter** — multiselect dropdown to search in: Name, Organisation, E-Mail, Beschreibung (individually or combined)
- **Preprocessing** — before any comparison, both the query and data fields are normalized: lowercase, umlaut normalization (ä→ae, ö→oe, ü→ue, ß→ss), removal of special characters
- **Pagination** — 10 / 25 / 50 / 100 entries per page
- **Type filter** — Alle / Personen / Unternehmen
- **Debounce** — search fires 1 second after the last keystroke; inputs under 3 characters are ignored (important for Wikidata rate limiting)

---

## Tech Stack

Developed on **macOS (MacBook Air, Apple Silicon)**. Also tested on Linux Mint.

### Backend — Spring Boot
- Java 17
- Spring Boot (Spring Web, Spring WebFlux / WebClient)
- Maven

### Scoring Server — Python FastAPI
- Python 3.14
- FastAPI, Uvicorn
- `rapidfuzz` — fuzzy string matching
- `python-Levenshtein` — edit distance
- `textdistance` — Jaro-Winkler
- `spacy` (model `de_core_news_md`) — 300-dimensional word vectors
- `requests` — Wikidata SPARQL queries (replaces SPARQLWrapper due to rate limiting)
- `numpy` — cosine similarity calculations

### Frontend
- Vanilla HTML, CSS, JavaScript (no framework)
- Served as static files by Spring Boot

---

## Project Structure

```
webseite/
├── scoreapi/                    Python scoring server
│   ├── app/
│   │   ├── main.py              FastAPI routes, startup
│   │   ├── core/config.py       Paths, constants
│   │   ├── models/schemas.py    Pydantic models
│   │   ├── repositories/        CSV access
│   │   ├── services/
│   │   │   ├── search_service.py    Search orchestration
│   │   │   ├── vector_service.py    spaCy pre-computed vectors
│   │   │   └── wikidata_service.py  SPARQL + persistent cache
│   │   └── algorithms/          One file per algorithm
│   ├── venv/
│   └── wikidata_cache.json      Persistent Wikidata cache
│
└── src/                         Spring Boot project
    └── main/
        ├── java/                Controller, Service, Repository, Model
        └── resources/
            └── static/          Frontend files
                ├── js/
                │   ├── app.js
                │   └── details.js
                ├── index.html
                └── details.html
```

---

## Setup & Installation

### Prerequisites
- Java JDK 17+
- Apache Maven
- Python 3.10+, pip, venv
- Internet access on first run (spaCy model download, Wikidata queries)

### 1. Python Server

```bash
cd scoreapi
python3 -m venv venv
source venv/bin/activate       # macOS / Linux
# venv\Scripts\activate        # Windows

pip install fastapi uvicorn rapidfuzz textdistance python-Levenshtein requests numpy spacy
python -m spacy download de_core_news_md

uvicorn app.main:app --host 0.0.0.0 --port 8000
```

On first start, spaCy loads the model and pre-computes vectors for all 2100 entries. Wait for `Vectors ready!` before using the search.

### 2. Spring Boot Server

```bash
cd ..
mvn spring-boot:run
```

Maven automatically downloads all Java dependencies from `pom.xml`.

Open **http://localhost:8081** in your browser.

> **Order matters:** Start the Python server before Spring Boot. If Python is unavailable, Spring Boot falls back to the local CSV repository automatically.

---

## Known Limitations

- **Wikidata rate limiting** — Wikidata aggressively rate-limits automated requests. The implementation calls `get_related_terms()` once per search (not once per entry), uses a persistent JSON cache, enforces a minimum delay between requests, and uses `requests` instead of `SPARQLWrapper` (which was blocked by Wikidata).
- **spaCy and geographic knowledge** — spaCy vectors are built from text fields only (name, organization, description). There is no city field in the dataset. A search for *"Sachsen"* may return semantically unexpected results because spaCy recognizes linguistic proximity, not real-world geographic facts. The Wikidata algorithm partially compensates for this.
- **All current entries are persons** — the type field (person / company) exists in the CSV but the current dataset contains only persons, so the Personen/Unternehmen filter has no visible effect.
