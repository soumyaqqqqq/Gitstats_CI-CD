
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

# Ensure project root is available
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.collectors.github_api import (
    get_profile,
    get_repositories,
    get_contributions,
)

OUTPUT_FILE = PROJECT_ROOT / "data" / "stats.json"


def process_repositories(repositories):
    """Calculate repository statistics."""

    owned_repositories = [
        repo for repo in repositories
        if not repo.get("fork", False)
    ]

    total_stars = sum(
        repo.get("stargazers_count", 0)
        for repo in owned_repositories
    )

    total_forks = sum(
        repo.get("forks_count", 0)
        for repo in owned_repositories
    )

    languages = {}

    for repo in owned_repositories:
        language = repo.get("language")

        if language:
            languages[language] = (
                languages.get(language, 0) + 1
            )

    top_repositories = sorted(
        owned_repositories,
        key=lambda repo: repo.get("stargazers_count", 0),
        reverse=True
    )[:5]

    return {
        "total_repositories": len(owned_repositories),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "languages": languages,
        "top_repositories": [
            {
                "name": repo["name"],
                "stars": repo.get("stargazers_count", 0),
                "forks": repo.get("forks_count", 0),
                "url": repo["html_url"],
                "language": repo.get("language"),
            }
            for repo in top_repositories
        ],
    }


def collect_stats():
    """Collect and combine GitHub statistics."""

    print("Starting GitHub statistics collection...")

    try:
        # 1. Fetch profile
        print("Fetching profile information...")
        profile = get_profile()

        # 2. Fetch repositories
        print("Fetching repositories...")
        repositories = get_repositories()

        # 3. Process repository statistics
        print("Processing repository statistics...")
        repository_stats = process_repositories(
            repositories
        )

        # 4. Fetch contributions
        print("Fetching contribution statistics...")
        contributions = get_contributions()

        # 5. Combine all statistics
        stats = {
            "profile": {
                "username": profile["login"],
                "name": profile.get("name"),
                "bio": profile.get("bio"),
                "followers": profile["followers"],
                "following": profile["following"],
                "public_repositories": profile["public_repos"],
                "profile_url": profile["html_url"],
            },

            "repositories": repository_stats,

            "contributions": {
                "total_contributions":
                    contributions[
                        "contributionCalendar"
                    ]["totalContributions"],

                "commits":
                    contributions[
                        "totalCommitContributions"
                    ],

                "issues":
                    contributions[
                        "totalIssueContributions"
                    ],

                "pull_requests":
                    contributions[
                        "totalPullRequestContributions"
                    ],

                "repository_contributions":
                    contributions[
                        "totalRepositoryContributions"
                    ],

                "restricted_contributions":
                    contributions[
                        "restrictedContributionsCount"
                    ],

                "calendar":
                    contributions[
                        "contributionCalendar"
                    ]["weeks"],
            },

            "metadata": {
                "updated_at": datetime.now(
                    timezone.utc
                ).isoformat(),

                "repositories_collected": len(
                    repositories
                ),
            },
        }

        # 6. Save JSON
        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        OUTPUT_FILE.write_text(
            json.dumps(stats, indent=4),
            encoding="utf-8"
        )

        print("\nGitHub statistics collected successfully!")
        print(f"Username: {profile['login']}")
        print(
            f"Repositories: "
            f"{repository_stats['total_repositories']}"
        )
        print(
            f"Stars: "
            f"{repository_stats['total_stars']}"
        )
        print(
            f"Forks: "
            f"{repository_stats['total_forks']}"
        )
        print(
            f"Contributions: "
            f"{stats['contributions']['total_contributions']}"
        )
        print(f"\nOutput saved to: {OUTPUT_FILE}")

    except Exception as error:
        print("\nStatistics collection failed!")
        print(f"Error: {error}")
        raise


if __name__ == "__main__":
    collect_stats()
