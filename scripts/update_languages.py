"""Generate assets/languages.svg from the languages of all my repositories.

Counts bytes per language (GitHub linguist) across every non-fork repository
I own, public and private, so the card reflects real work and not only what is
public. Repository names never end up in the SVG, only the totals.

Usage (needs the GitHub CLI logged in):
    python scripts/update_languages.py
"""

import collections
import json
import pathlib
import subprocess

OWNER = "NihilLeaf"
TOP = 8
IGNORE = {"Procfile", "Dockerfile", "kvlang"}

COLORS = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "Vue": "#41B883",
    "Rust": "#DEA584",
    "JavaScript": "#F1E05A",
    "HTML": "#E34C26",
    "CSS": "#663399",
    "Kotlin": "#A97BFF",
    "SCSS": "#C6538C",
    "Shell": "#89E051",
    "Java": "#B07219",
    "Go": "#00ADD8",
    "C": "#555555",
    "Ruby": "#701516",
}
OTHER_COLOR = "#8B949E"


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def collect():
    repos = gh("repo", "list", OWNER, "--limit", "500", "--source", "--json", "name")
    totals = collections.Counter()
    for repo in repos:
        totals.update(gh("api", f"repos/{OWNER}/{repo['name']}/languages"))
    for lang in IGNORE:
        totals.pop(lang, None)
    return totals


def render(totals):
    total = sum(totals.values())
    top = totals.most_common(TOP)
    rest = total - sum(v for _, v in top)
    items = [(name, v / total, COLORS.get(name, OTHER_COLOR)) for name, v in top]
    if rest:
        items.append(("Other", rest / total, OTHER_COLOR))

    width, pad = 495, 25
    bar_w = width - 2 * pad
    rows = (len(items) + 1) // 2
    height = 98 + rows * 26

    bar, x = [], pad
    for i, (_, share, color) in enumerate(items):
        w = bar_w - (x - pad) if i == len(items) - 1 else round(share * bar_w, 2)
        bar.append(f'<rect x="{x:.2f}" y="56" width="{w:.2f}" height="10" fill="{color}"/>')
        x += w

    legend = []
    col_w = bar_w / 2
    for i, (name, share, color) in enumerate(items):
        cx = pad + (i % 2) * col_w
        cy = 94 + (i // 2) * 26
        legend.append(
            f'<circle cx="{cx + 5:.1f}" cy="{cy - 4}" r="5" fill="{color}"/>'
            f'<text x="{cx + 18:.1f}" y="{cy}" class="lang">{name}</text>'
            f'<text x="{cx + col_w - 12:.1f}" y="{cy}" class="pct" text-anchor="end">{share * 100:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">Most used languages</title>
<style>
  .card {{ fill: #FFFFFF; stroke: #D0D7DE; }}
  .title {{ font: 600 16px 'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif; fill: #1F2328; }}
  .sub {{ font: 400 12px 'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif; fill: #656D76; }}
  .lang {{ font: 400 13px 'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif; fill: #1F2328; }}
  .pct {{ font: 400 12px 'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif; fill: #656D76; }}
  @media (prefers-color-scheme: dark) {{
    .card {{ fill: #0D1117; stroke: #30363D; }}
    .title, .lang {{ fill: #E6EDF3; }}
    .sub, .pct {{ fill: #8B949E; }}
  }}
</style>
<rect class="card" x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="6"/>
<text x="{pad}" y="34" class="sub">Bytes of code across all my repositories, public and private</text>
<clipPath id="bar"><rect x="{pad}" y="56" width="{bar_w}" height="10" rx="5"/></clipPath>
<g clip-path="url(#bar)">{''.join(bar)}</g>
{''.join(legend)}
</svg>
"""


def main():
    out = pathlib.Path(__file__).resolve().parent.parent / "assets" / "languages.svg"
    out.parent.mkdir(exist_ok=True)
    out.write_text(render(collect()), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
