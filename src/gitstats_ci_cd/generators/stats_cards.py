
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = ROOT / "data" / "stats.json"
OUTPUT_DIR = ROOT / "assets" / "generated"

# GitHub dark theme
BG = "#0d1117"
CARD = "#161b22"
BORDER = "#30363d"
WHITE = "#f0f6fc"
GREY = "#8b949e"

LANGUAGE_COLORS = [
    "#3178c6",
    "#f1e05a",
    "#3572A5",
    "#e34c26",
    "#b07219",
    "#563d7c",
    "#178600",
    "#dea584",
    "#4F5D95",
    "#a97bff",
]


def load_stats():
    with open(INPUT_FILE, encoding="utf-8") as file:
        return json.load(file)


def language_ring(languages, cx=540, cy=145, radius=55):
    """Generate a language distribution donut."""

    if not languages:
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" '
            f'fill="none" stroke="{BORDER}" stroke-width="9"/>'
        ), "N/A"

    sorted_languages = sorted(
        languages.items(),
        key=lambda item: item[1],
        reverse=True
    )

    total = sum(languages.values())
    circumference = 2 * math.pi * radius
    offset = 0

    elements = []

    for index, (name, count) in enumerate(sorted_languages):
        percentage = count / total
        segment = percentage * circumference

        color = LANGUAGE_COLORS[
            index % len(LANGUAGE_COLORS)
        ]

        elements.append(
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" '
            f'fill="none" stroke="{color}" '
            f'stroke-width="10" '
            f'stroke-dasharray="{segment:.2f} '
            f'{circumference - segment:.2f}" '
            f'stroke-dashoffset="{-offset:.2f}"/>'
        )

        offset += segment

    top_language = sorted_languages[0][0]
    initial = escape(top_language[:1].upper())

    elements.append(
        f'<text x="{cx}" y="{cy + 7}" '
        f'text-anchor="middle" fill="{WHITE}" '
        f'font-size="24" font-weight="bold">'
        f'{initial}</text>'
    )

    return (
        '<g transform="rotate(-90 '
        f'{cx} {cy})">'
        + "".join(elements)
        + '</g>',
        top_language
    )


def create_stats_card(stats):

    profile = stats["profile"]
    repos = stats["repositories"]
    contributions = stats["contributions"]

    username = escape(profile.get("username", "GitHub User"))

    languages = repos.get("languages", {})

    metrics = [
        ("Total Stars Earned", repos["total_stars"]),
        ("Total Commits (last year)", contributions["commits"]),
        ("Total PRs", contributions["pull_requests"]),
        ("Total Issues", contributions["issues"]),
        (
            "Contributed to (last year)",
            contributions["repository_contributions"]
        ),
    ]

    width = 680
    height = 285

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',

        f'<rect width="{width}" height="{height}" '
        f'rx="5" fill="{CARD}" stroke="{BORDER}"/>',

        f'<text x="28" y="42" fill="{WHITE}" '
        f'font-size="21" font-weight="bold">'
        f'{username}&#39;s GitHub Stats</text>',

        f'<line x1="28" y1="59" x2="652" y2="59" '
        f'stroke="{BORDER}"/>',
    ]

    # Statistics list
    start_y = 91
    spacing = 35

    for index, (label, value) in enumerate(metrics):

        y = start_y + index * spacing

        svg.append(
            f'<text x="30" y="{y}" fill="{GREY}" '
            f'font-size="15" font-weight="600">'
            f'{escape(label)}:</text>'
        )

        svg.append(
            f'<text x="340" y="{y}" fill="{WHITE}" '
            f'font-size="15" font-weight="bold">'
            f'{escape(str(value))}</text>'
        )

    # Language distribution ring
    ring, top_language = language_ring(languages)

    svg.append(ring)

    svg.append(
        f'<text x="540" y="225" text-anchor="middle" '
        f'fill="{GREY}" font-size="12">'
        f'{escape(top_language)}</text>'
    )

    svg.append("</svg>")

    return "\n".join(svg)


def generate():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    stats = load_stats()

    svg_content = create_stats_card(stats)

    output_file = OUTPUT_DIR / "github-stats.svg"

    output_file.write_text(
        svg_content,
        encoding="utf-8"
    )

    print("GitHub stats card generated!")
    print(f"Location: {output_file}")


if __name__ == "__main__":
    generate()
