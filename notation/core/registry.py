"""Style profile registry."""
import json
from pathlib import Path
from .schema import normalize_style

PROFILE_FILE = Path(__file__).resolve().parents[1] / "styles" / "profiles.json"

def load_profiles(path=PROFILE_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def get_profile(style, path=PROFILE_FILE):
    key = normalize_style(style)
    return load_profiles(path)["styles"][key]
