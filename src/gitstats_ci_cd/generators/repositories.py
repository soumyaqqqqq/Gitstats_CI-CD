
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = ROOT / "data" / "stats.json"
OUTPUT_DIR = ROOT / "assets" / "generated"
OUTPUT_FILE = OUTPUT_DIR / "repositories.svg"

# GitHub-inspired dark theme
BG = "#0d1117"
WHITE = "#f0f6fc"
GREY = "#8b949e"
GREEN = "#3fb950"
BLUE = "#58a6ff"
BORDER = "#30363d"

LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Java": "#b07219",
    "C": "#555555",
    "C++": "#f34b7d",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Jupyter Notebook": "#DA5B0B",
    "Shell": "#89e051",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "Kotlin": "#A97BFF",
}


def load_stats():
    """Load collected GitHub statistics."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Statistics file not found: {INPUT_FILE}"
        )

    with INPUT_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def language_color(language):
    """Return the appropriate language color."""

    return LANGUAGE_COLORS.get(
        language,
        "#8b949e"
    )


def create_repository_svg(stats):
    """Generate the top repositories SVG."""

    repositories = stats["repositories"]["top_repositories"]

    width = 760
    row_height = 105
    header_height = 95
    footer_height = 35

    height = (
        header_height
        + len(repositories) * row_height
        + footer_height
    )

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',

        f'<rect width="{width}" height="{height}" '
        f'rx="8" fill="{BG}"/>',

        # Header
        f'<text x="30" y="43" fill="{WHITE}" '
        f'font-size="25" font-weight="bold">'
        f'Top Repositories</text>',

        f'<text x="30" y="69" fill="{GREY}" '
        f'font-size="13">'
        f'Most starred projects</text>',
    ]

    if not repositories:
        svg.append(
            f'<text x="30" y="125" fill="{GREY}" '
            f'font-size="15">'
            'No repositories available</text>'
        )

    for index, repo in enumerate(repositories):

        y = header_height + index * row_height

        name = escape(str(repo.get("name", "Unnamed")))
        description = escape(
            str(repo.get("description") or "No description provided")
        )

        language = repo.get("language") or "Unknown"
        language = escape(str(language))

        stars = repo.get("stars", 0)
        forks = repo.get("forks", 0)

        url = escape(str(repo.get("url", "")), {'"': "&quot;"})

        color = language_color(
            repo.get("language")
        )

        # Repository name
        svg.append(
            f'<a xlink:href="{url}" target="_blank">'
            f'<text x="30" y="{y + 28}" '
            f'fill="{BLUE}" font-size="19" '
            f'font-weight="bold">{name}</text>'
            f'</a>'
        )

        # Description
        svg.append(
            f'<text x="30" y="{y + 52}" '
            f'fill="{GREY}" font-size="13">'
            f'{description[:85]}'
            f'</text>'
        )

        # Language indicator
        svg.append(
            f'<circle cx="38" cy="{y + 77}" '
            f'r="5" fill="{color}"/>'
        )

        svg.append(
            f'<text x="50" y="{y + 82}" '
            f'fill="{WHITE}" font-size="12">'
            f'{language}</text>'
        )

        # Stars
        svg.append(
            f'<text x="540" y="{y + 82}" '
            f'fill="{WHITE}" font-size="13">'
            f'★ {stars}</text>'
        )

        # Forks
        svg.append(
            f'<text x="640" y="{y + 82}" '
            f'fill="{GREY}" font-size="13">'
            f'⑂ {forks}</text>'
        )

        # Subtle separator
        if index < len(repositories) - 1:
            svg.append(
                f'<line x1="30" y1="{y + 95}" '
                f'x2="730" y2="{y + 95}" '
                f'stroke="{BORDER}" stroke-opacity="0.5"/>'
            )

    svg.append("</svg>")

    return "\n".join(svg)


def generate():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    stats = load_stats()

    svg_content = create_repository_svg(stats)

    OUTPUT_FILE.write_text(
        svg_content,
        encoding="utf-8"
    )

    print("Repository visualization generated!")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    generate()
