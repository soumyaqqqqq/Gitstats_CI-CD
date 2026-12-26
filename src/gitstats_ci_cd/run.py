
from gitstats_ci_cd.collectors.main import collect_stats

from gitstats_ci_cd.generators.stats_cards import generate as generate_stats_card
from gitstats_ci_cd.generators.languages import generate as generate_languages
from gitstats_ci_cd.generators.repositories import generate as generate_repositories


def main():
    print("\n" + "=" * 50)
    print("       GITHUB PROFILE STATS PIPELINE")
    print("=" * 50)

    try:
        print("\n[1/4] Collecting GitHub statistics...")
        collect_stats()
        print("Collection completed.")

        print("\n[2/4] Generating GitHub stats card...")
        generate_stats_card()

        print("\n[3/4] Generating language distribution...")
        generate_languages()

        print("\n[4/4] Generating top repositories...")
        generate_repositories()

        print("\n" + "=" * 50)
        print("       PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 50)

    except Exception as error:
        print("\nPIPELINE FAILED")
        print(f"Error: {error}")
        raise


if __name__ == "__main__":
    main()
