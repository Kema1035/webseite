import os

# Path to data file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "../src/main/resources/data.csv")
CACHE_FILE = os.path.join(BASE_DIR, "wikidata_cache.json")

# spaCy model
SPACY_MODEL = "de_core_news_md"

# Default algorithm
DEFAULT_ALGORITHM = "fuzzy"