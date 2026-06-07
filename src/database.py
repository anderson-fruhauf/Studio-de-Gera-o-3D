import os
import json
from src.config import METADATA_PATH

def read_metadata():
    """Reads models metadata from the local database."""
    if not os.path.exists(METADATA_PATH):
        try:
            with open(METADATA_PATH, 'w', encoding='utf-8') as f:
                json.dump([], f)
            return []
        except Exception as e:
            print(f"Error initializing metadata file: {e}")
            return []
    try:
        with open(METADATA_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading metadata: {e}")
        return []

def write_metadata(data):
    """Writes models metadata to the local database."""
    try:
        with open(METADATA_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error writing metadata: {e}")
