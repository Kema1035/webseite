from pydantic import BaseModel


class SearchResult(BaseModel):
    id: str
    type: str
    name: str
    organization: str
    email: str
    description: str
    score: float


class AlgorithmsResponse(BaseModel):
    algorithms: list[str]
    default: str


class HealthResponse(BaseModel):
    status: str
    entries_loaded: int