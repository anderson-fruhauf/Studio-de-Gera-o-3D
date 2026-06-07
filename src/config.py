import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# config.py is inside the src/ folder, so its parent is the workspace root
WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(WORKSPACE_DIR, "models")
METADATA_PATH = os.path.join(MODELS_DIR, "metadata.json")
API_KEY = os.getenv("API_KEY")

# Ensure models directory exists
os.makedirs(MODELS_DIR, exist_ok=True)

if not API_KEY:
    print("WARNING: API_KEY is not defined in the environment or .env file.")
