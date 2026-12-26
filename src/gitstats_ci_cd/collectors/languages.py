
from collections import defaultdict

from gitstats_ci_cd.collectors.github_api import (
    USERNAME,
    HEADERS,
    BASE_URL,
)

import requests


def get_repository_languages(repo_name):
    """Fetch language byte counts for one repository."""

    url = (
        f"{BASE_URL}/repos/"
        f"{USERNAME}/{repo_name}/languages"
    )

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=20,
    )

    response.raise_for_status()
    return response.json()


def collect_language_stats(repositories):
    """
    Aggregate actual language bytes across owned repositories.
    """

    language_bytes = defaultdict(int)

    for repo in repositories:

        if repo.get("fork", False):
            continue

        repo_name = repo["name"]

        print(f"Collecting languages: {repo_name}")

        languages = get_repository_languages(repo_name)

        for language, byte_count in languages.items():
            language_bytes[language] += byte_count

    total_bytes = sum(language_bytes.values())

    if total_bytes == 0:
        return {
            "total_bytes": 0,
            "languages": [],
        }

    sorted_languages = sorted(
        language_bytes.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    language_data = []

    for language, byte_count in sorted_languages:

        percentage = (byte_count / total_bytes) * 100

        language_data.append({
            "name": language,
            "bytes": byte_count,
            "percentage": round(percentage, 2),
        })

    return {
        "total_bytes": total_bytes,
        "languages": language_data,
    }


if __name__ == "__main__":

    from gitstats_ci_cd.collectors.github_api import get_repositories

    repos = get_repositories()

    result = collect_language_stats(repos)

    print("\nLanguage Distribution")

    for language in result["languages"]:
        print(
            f"{language['name']}: "
            f"{language['percentage']}%"
        )
