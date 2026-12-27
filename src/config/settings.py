import os
import certifi
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

os.environ.setdefault("SSL_CERT_FILE", certifi.where())

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing")

# Currently, all nodes use the same model.
# Keeping them separate allows us to easily switch to different models per step.
OUTLINE_MODEL = "gemini-3.5-flash-lite"
DRAFT_MODEL = "gemini-3.5-flash-lite"
EDITOR_MODEL = "gemini-3.5-flash-lite"

# Research settings
MAX_SEARCH_RESULTS = 5
MAX_SNIPPET_CHARS = 800

# Target word counts for each blog length option
LENGTH_WORDS = {
    "Short": 600,
    "Medium": 1000,
    "Long": 1500,
}

TONES = ["Professional", "Casual", "Technical", "Beginner-friendly", "Persuasive"]
