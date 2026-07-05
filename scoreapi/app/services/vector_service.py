import numpy as np
import spacy
from app.core.config import SPACY_MODEL
from app.algorithms.base import preprocess


class VectorService:
    """
    Loads spaCy model and pre-computes entry vectors once at startup.
    Vectors are stored in RAM for fast lookup during search.
    """

    def __init__(self):
        print(f"Loading spaCy model '{SPACY_MODEL}'...")
        self.nlp = spacy.load(SPACY_MODEL)
        self.entry_vectors: list[np.ndarray] = []
        print("spaCy model loaded.")

    def precompute(self, entries: list[dict]) -> None:
        """
        Pre-computes 300-dimensional vectors for all entries.
        Text is preprocessed before vectorization.
        Called once at server startup.
        """
        print(f"Pre-computing vectors for {len(entries)} entries...")
        self.entry_vectors = []
        for entry in entries:
            # Preprocessing applied before vectorization
            text = preprocess(
                f"{entry['name']} {entry['organization']} {entry['description']}"
            )
            doc = self.nlp(text)
            vector = doc.vector if doc.has_vector else np.zeros(self.nlp.vocab.vectors_length)
            self.entry_vectors.append(vector)
        print("Vectors ready!")

    def get_query_doc(self, query: str):
        """Returns spaCy doc for a preprocessed query string."""
        return self.nlp(preprocess(query))