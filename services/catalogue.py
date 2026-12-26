"""Load editable CSV data bundled with the app."""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"

def load_csv(name):
    path = DATA / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path).fillna("")

def load_all():
    return {
        "courses": load_csv("courses.csv"),
        "subjects": load_csv("subjects.csv"),
        "topics": load_csv("topics.csv"),
        "articles": load_csv("articles_search.csv"),
        "roles": load_csv("roles.csv"),
        "features": load_csv("feature_audit.csv"),
        "dictionary": load_csv("data_dictionary.csv"),
    }
