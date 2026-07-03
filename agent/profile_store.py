import json
import os

PROFILES_FILE = "accessibility_profiles.json"

# In-memory fallback
_profiles = {}

def load_profiles():
    global _profiles
    if os.path.exists(PROFILES_FILE):
        try:
            with open(PROFILES_FILE, "r") as f:
                _profiles = json.load(f)
        except Exception:
            _profiles = {}
    else:
        _profiles = {}

def save_profiles():
    try:
        with open(PROFILES_FILE, "w") as f:
            json.dump(_profiles, f, indent=2)
    except Exception:
        pass

def get_profile(user_id: str) -> dict:
    load_profiles()
    return _profiles.get(user_id, {
        "language": "Spanish",  # default Spanish
        "simplification": "Medium",  # default medium
        "output_format": "Text + Audio"  # default text + audio
    })

def set_profile(user_id: str, language: str, simplification: str, output_format: str):
    load_profiles()
    _profiles[user_id] = {
        "language": language,
        "simplification": simplification,
        "output_format": output_format
    }
    save_profiles()
