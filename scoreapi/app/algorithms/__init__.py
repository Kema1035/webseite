from app.algorithms.perfect import score_perfect
from app.algorithms.levenshtein_algo import score_levenshtein
from app.algorithms.textdistance_algo import score_textdistance
from app.algorithms.fuzzy import score_fuzzy
from app.algorithms.wikidata_algo import score_wikidata
from app.algorithms.spacy_algo import score_spacy

ALGORITHMS = {
    "perfect":      score_perfect,
    "levenshtein":  score_levenshtein,
    "textdistance": score_textdistance,
    "fuzzy":        score_fuzzy,
    "wikidata":     score_wikidata,
    "spacy":        score_spacy,
}