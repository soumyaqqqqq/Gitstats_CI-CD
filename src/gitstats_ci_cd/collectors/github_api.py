
import os
from pathlib import Path
import requests
from dotenv import load_dotenv

# Resolve project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables
ENV_PATH = PROJECT_ROOT / ".env"
load_dotenv(ENV_PATH, override=True)

USERNAME = os.getenv("GITHUB_USERNAME", "soumyaqqqqq")
TOKEN = os.getenv("GITHUB_TOKEN")

BASE_URL = os.getenv(
    "GITHUB_API_URL",
    "https://api.github.com"
)

GRAPHQL_URL = os.getenv(
    "GITHUB_GRAPHQL_URL",
    "https://api.github.com/graphql"
)

if not TOKEN:
    raise RuntimeError(
        f"GITHUB_TOKEN not found. Check your .env at {ENV_PATH}"
    )

HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {TOKEN}",
    "X-GitHub-Api-Version": "2022-11-28",
}


def get_profile():
    response = requests.get(
        f"{BASE_URL}/users/{USERNAME}",
        headers=HEADERS,
        timeout=20
    )
    response.raise_for_status()
    return response.json()


def get_repositories():
    repositories = []
    page = 1

    while True:
        response = requests.get(
            f"{BASE_URL}/users/{USERNAME}/repos",
            headers=HEADERS,
            params={
                "per_page": 100,
                "page": page,
                "type": "owner",
                "sort": "updated"
            },
            timeout=20
        )

        response.raise_for_status()
        batch = response.json()

        if not batch:
            break

        repositories.extend(batch)
        page += 1

    return repositories


def get_contributions():
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          totalIssueContributions
          totalPullRequestContributions
          totalRepositoryContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """

    response = requests.post(
        GRAPHQL_URL,
        headers=HEADERS,
        json={
            "query": query,
            "variables": {
                "login": USERNAME
            }
        },
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if result.get("errors"):
        raise RuntimeError(result["errors"])

    user = result.get("data", {}).get("user")

    if not user:
        raise RuntimeError("GitHub user not found.")

    return user["contributionsCollection"]
