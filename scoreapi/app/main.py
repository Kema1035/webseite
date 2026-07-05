import logging
logging.basicConfig(level=logging.INFO)
from fastapi import FastAPI, Query
from app.models.schemas import SearchResult, AlgorithmsResponse, HealthResponse
from app.repositories.csv_repository import load_entries
from app.services.vector_service import VectorService
from app.services.wikidata_service import WikidataService
from app.services.search_service import SearchService
from app.core.config import DEFAULT_ALGORITHM

app = FastAPI()

# ── Startup: load data and initialize services ────────
entries = load_entries()

vector_service = VectorService()
vector_service.precompute(entries)

wikidata_service = WikidataService()

search_service = SearchService(
    entries=entries,
    vector_service=vector_service,
    wikidata_service=wikidata_service,
)


# ── Routes ────────────────────────────────────────────
@app.get("/search", response_model=list[SearchResult])
def search(
        q: str = "",
        algorithm: str = Query(default=DEFAULT_ALGORITHM, description="Scoring algorithm to use"),
):
    return search_service.search(q, algorithm)


@app.get("/algorithms", response_model=AlgorithmsResponse)
def get_algorithms():
    return {
        "algorithms": search_service.get_algorithm_names(),
        "default": DEFAULT_ALGORITHM,
    }


@app.get("/health", response_model=HealthResponse)
def health():
    return {
        "status": "ok",
        "entries_loaded": len(entries),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)