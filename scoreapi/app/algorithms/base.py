from typing import Protocol


class ScoringAlgorithm(Protocol):
    """
    Protocol (interface) for all scoring algorithms.
    Every algorithm must implement __call__ with this signature.
    """
    def __call__(self, query: str, entry: dict, **kwargs) -> float:
        ...


def get_fields(entry: dict) -> list[str]:
    """Returns all searchable text fields of an entry."""
    return [
        entry.get("name", ""),
        entry.get("organization", ""),
        entry.get("description", ""),
        entry.get("type", ""),
    ]