
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[3]

INPUT_FILE = ROOT / "data" / "stats.json"
OUTPUT_DIR = ROOT / "assets" / "generated"
OUTPUT_FILE = OUTPUT_DIR / "languages.svg"

# GitHub dark theme
BG = "#0d1117"
WHITE = "#f0f6fc"
GREY = "#8b949e"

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
    "Dart": "#00B4AB",
    "Ruby": "#701516",
    "PHP": "#4F5D95",
}


def load_stats():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Stats file not found: {INPUT_FILE}"
        )

    with INPUT_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def get_color(language):
    return LANGUAGE_COLORS.get(language, "#8b949e")


def format_bytes(value):
    """Convert bytes into readable units."""

    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f} MB"

    if value >= 1_000:
        return f"{value / 1_000:.1f} KB"

    return f"{value} B"


def generate_svg(stats):
    language_data = stats.get(
        "language_distribution", {}
    )

    languages = language_data.get("languages", [])

    # Highest byte count first
    languages = sorted(
        languages,
        key=lambda item: item["bytes"],
        reverse=True
    )

    width = 760
    bar_x = 30
    bar_y = 100
    bar_width = 700
    bar_height = 15

    visible_languages = languages[:8]

    height = 165 + len(visible_languages) * 34

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',

        f'<rect width="{width}" height="{height}" '
        f'rx="8" fill="{BG}"/>',

        # Heading
        f'<text x="30" y="43" fill="{WHITE}" '
        f'font-size="25" font-weight="bold">'
        f'Language Distribution</text>',

        f'<text x="30" y="68" fill="{GREY}" '
        f'font-size="13">'
        f'Based on actual code bytes across repositories'
        f'</text>',
    ]

    if not languages:
        svg.append(
            f'<text x="30" y="120" fill="{GREY}" '
            f'font-size="15">No language data available</text>'
        )

        svg.append("</svg>")
        return "\n".join(svg)

    # Segmented horizontal bar
    x = bar_x
    total_width_used = 0

    for index, language in enumerate(languages):

        percentage = language["percentage"]
        color = get_color(language["name"])

        segment_width = (
            bar_width * percentage / 100
        )

        # Ensure the last segment reaches the bar edge
        if index == len(languages) - 1:
            segment_width = bar_width - total_width_used

        if segment_width > 0:
            svg.append(
                f'<rect x="{x:.2f}" y="{bar_y}" '
                f'width="{segment_width:.2f}" '
                f'height="{bar_height}" '
                f'fill="{color}"/>'
            )

        x += segment_width
        total_width_used += segment_width

    # Language legend
    for index, language in enumerate(visible_languages):

        column = index % 2
        row = index // 2

        x = 30 + column * 360
        y = 150 + row * 34

        name = escape(language["name"])
        percentage = language["percentage"]
        byte_count = format_bytes(language["bytes"])

        color = get_color(language["name"])

        svg.append(
            f'<circle cx="{x + 5}" cy="{y - 5}" '
            f'r="5" fill="{color}"/>'
        )

        svg.append(
            f'<text x="{x + 19}" y="{y}" '
            f'fill="{WHITE}" font-size="14" '
            f'font-weight="bold">{name}</text>'
        )

        svg.append(
            f'<text x="{x + 245}" y="{y}" '
            f'fill="{WHITE}" font-size="14" '
            f'font-weight="bold" text-anchor="end">'
            f'{percentage:.2f}%</text>'
        )

        svg.append(
            f'<text x="{x + 19}" y="{y + 15}" '
            f'fill="{GREY}" font-size="11">'
            f'{byte_count}</text>'
        )

    # Additional languages note
    if len(languages) > 8:
        svg.append(
            f'<text x="30" y="{height - 15}" '
            f'fill="{GREY}" font-size="12">'
            f'+ {len(languages) - 8} more languages</text>'
        )

    svg.append("</svg>")

    return "\n".join(svg)


def generate():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    stats = load_stats()

    svg = generate_svg(stats)

    OUTPUT_FILE.write_text(
        svg,
        encoding="utf-8"
    )

    print("Language visualization generated!")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    generate()
