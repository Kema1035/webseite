import csv
from app.core.config import DATA_FILE


def load_entries() -> list[dict]:
    """Load all entries from CSV file."""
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