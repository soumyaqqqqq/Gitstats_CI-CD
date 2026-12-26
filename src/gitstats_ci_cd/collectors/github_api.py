import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[3]

ENV_PATH = PROJECT_ROOT / ".env"
load_dotenv(ENV_PATH)

TOKEN = os.getenv("GITHUB_TOKEN") or os.getenv("GH_STATS_TOKEN")

if not TOKEN:
    raise RuntimeError("GitHub token not found. Configure GITHUB_TOKEN or GH_STATS_TOKEN.")

USERNAME = os.getenv("GITHUB_USERNAME", "soumyaqqqqq")
BASE_URL = os.getenv("GITHUB_API_URL", "https://api.github.com")
GRAPHQL_URL = os.getenv(
    "GITHUB_GRAPHQL_URL",
    "https://api.github.com/graphql"
)

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
}