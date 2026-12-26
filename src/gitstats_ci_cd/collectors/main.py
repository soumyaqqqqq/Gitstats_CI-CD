
import json
from pathlib import Path
from datetime import datetime, timezone

from gitstats_ci_cd.collectors.github_api import (
    get_profile,
    get_repositories,
    get_contributions,
)

from gitstats_ci_cd.collectors.languages import collect_language_stats


# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# JSON output location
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

    top_repositories = sorted(
        owned_repositories,
        key=lambda repo: repo.get("stargazers_count", 0),
        reverse=True
    )[:5]

    return {
        "total_repositories": len(owned_repositories),
        "total_stars": total_stars,
        "total_forks": total_forks,

        "top_repositories": [
            {
                "name": repo["name"],
                "stars": repo.get("stargazers_count", 0),
                "forks": repo.get("forks_count", 0),
                "url": repo["html_url"],
                "language": repo.get("language"),
                "description": repo.get("description"),
            }
            for repo in top_repositories
        ],
    }


def collect_stats():
    """Collect and combine GitHub statistics."""

    print("\nStarting GitHub statistics collection...\n")

    try:

        # 1. Fetch profile
        print("[1/5] Fetching profile information...")

        profile = get_profile()

        # 2. Fetch repositories
        print("[2/5] Fetching repositories...")

        repositories = get_repositories()

        # 3. Process repository statistics
        print("[3/5] Processing repository statistics...")

        repository_stats = process_repositories(
            repositories
        )

        # 4. Collect actual language bytes
        print("[4/5] Collecting language statistics...")

        language_stats = collect_language_stats(
            repositories
        )

        # 5. Fetch contributions
        print("[5/5] Fetching contribution statistics...")

        contributions = get_contributions()

        # Combine all statistics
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

            "language_distribution": language_stats,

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

        # Save JSON
        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        OUTPUT_FILE.write_text(
            json.dumps(stats, indent=4),
            encoding="utf-8"
        )

        print("\n" + "=" * 45)
        print("GITHUB STATISTICS COLLECTED SUCCESSFULLY")
        print("=" * 45)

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
            f"Languages: "
            f"{len(language_stats['languages'])}"
        )

        print(
            f"Contributions: "
            f"{stats['contributions']['total_contributions']}"
        )

        print(f"\nOutput: {OUTPUT_FILE}")

    except Exception as error:

        print("\nStatistics collection failed!")
        print(f"Error: {error}")

        raise


if __name__ == "__main__":
    collect_stats()
