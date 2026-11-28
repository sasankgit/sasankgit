import base64
import html
import json
import urllib.request
from pathlib import Path


root = Path(__file__).resolve().parent

request = urllib.request.Request(
    "https://api.github.com/users/sasankgit/repos?per_page=100&sort=updated",
    headers={"User-Agent": "sasankgit-metro-generator"},
)
with urllib.request.urlopen(request) as response:
    repos = json.loads(response.read())

lanes = [
    ("Python", "#3b82f6"),
    ("JavaScript", "#facc15"),
    ("Jupyter Notebook", "#f97316"),
    ("Java", "#ef4444"),
    ("Dart", "#22d3ee"),
    ("C++", "#a855f7"),
    ("HTML", "#ec4899"),
    ("TypeScript", "#14b8a6"),
    ("C", "#22c55e"),
]

groups = {name: [] for name, _ in lanes}
other = []
known = {name for name, _ in lanes}
for repo in repos:
    language = repo.get("language")
    if language in known:
        groups[language].append(repo)
    else:
        other.append(repo)

if other:
    lanes.append(("Other", "#94a3b8"))
    groups["Other"] = other

lanes = [(name, color) for name, color in lanes if groups[name]]

avatar_request = urllib.request.Request(
    "https://avatars.githubusercontent.com/u/175498798?v=4&s=256",
    headers={"User-Agent": "sasankgit-metro-generator"},
)
with urllib.request.urlopen(avatar_request) as response:
    avatar = base64.b64encode(response.read()).decode("ascii")

width, height = 1800, 2200
top_x = [140, 300, 470, 645, 820, 980, 1155, 1330, 1505, 1660]

parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
    f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
    '<title id="title">Sasank&apos;s animated project metro</title>',
    f'<desc id="desc">An animated metro map for {len(repos)} public GitHub repositories.</desc>',
    '<defs>',
    '<clipPath id="avatarClip"><circle cx="900" cy="920" r="66"/></clipPath>',
    '<filter id="glow" x="-40%" y="-40%" width="180%" height="180%">',
    '<feGaussianBlur stdDeviation="4" result="blur"/>',
    '<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>',
    '</filter>',
    '</defs>',
    '<rect width="1800" height="2200" rx="22" fill="#090f20"/>',
    '<text x="48" y="48" fill="#70aaff" font-family="Consolas, monospace" '
    f'font-size="16" letter-spacing="4">COMMIT METRO // {len(repos)} PROJECTS</text>',
    '<text x="48" y="94" fill="#f8fafc" font-family="Arial, sans-serif" '
    'font-size="34" font-weight="800">Every line is a language, every stop a project</text>',
]

for index, (language, color) in enumerate(lanes):
    tx = top_x[index]
    repo_count = len(groups[language])
    upper_count = min(repo_count, 10 if repo_count >= 14 else repo_count)

    if language in ("Python", "JavaScript", "Other"):
        upper_count = min(repo_count, 12)
    elif language in ("Java", "Dart", "C++", "HTML", "TypeScript", "C"):
        upper_count = 0

    lower_count = repo_count - upper_count
    upper_start = 220 + (index % 4) * 24
    horizontal_y = 430 + (index % 4) * 70
    track_id = f"track{index}"
    if language in ("Python", "JavaScript", "Other"):
        track_path = (
            f"M {tx} 162 L {tx} {upper_start} "
            f"L {tx + (1 if tx < 900 else -1) * 120} {upper_start} "
            f"L {tx + (1 if tx < 900 else -1) * 120} {horizontal_y} "
            f"L 900 {horizontal_y} L 900 920 "
            f"L {tx} 1050 L {tx} 2110"
        )
    else:
        track_path = (
            f"M {tx} 162 L {tx} 700 L 900 920 "
            f"L {tx} 1050 L {tx} 2110"
        )

    parts.append(
        f'<rect x="{tx - 82}" y="118" width="164" height="44" rx="22" fill="{color}"/>'
    )
    text_color = "#111827" if language in ("JavaScript", "Dart") else "#ffffff"
    parts.append(
        f'<text x="{tx}" y="146" fill="{text_color}" '
        f'font-family="Arial, sans-serif" font-size="15" font-weight="900" '
        f'text-anchor="middle">{html.escape(language.upper())}</text>'
    )
    parts.append(
        f'<path id="{track_id}" d="{track_path}" fill="none" stroke="{color}" '
        'stroke-width="12" stroke-linecap="butt" stroke-linejoin="miter"/>'
    )

    lane_repos = groups[language]
    for station_index, repo in enumerate(lane_repos):
        if station_index < upper_count:
            upper_index = station_index
            sx = tx
            sy = round(230 + upper_index * 470 / max(upper_count - 1, 1))
        else:
            lower_index = station_index - upper_count
            sx = tx
            sy = round(1050 + lower_index * 1050 / max(lower_count - 1, 1))

        repo_name = repo["name"]
        repo_url = repo["html_url"]
        label = repo_name if len(repo_name) <= 20 else repo_name[:18] + "..."
        lx = sx
        anchor = "middle"

        parts.append(
            f'<a href="{html.escape(repo_url)}" target="_blank">'
            f'<circle cx="{sx}" cy="{sy}" r="10" fill="{color}" stroke="#090f20" stroke-width="4">'
            f'<title>{html.escape(repo_name)}</title></circle>'
            f'<text x="{lx}" y="{sy - 18}" fill="#f1f5ff" '
            f'font-family="Arial, sans-serif" font-size="13" font-weight="800" '
            f'text-anchor="{anchor}">{html.escape(label)}</text>'
            '</a>'
        )

    duration = 12 + (index % 5) * 2
    begin = index * 0.7
    parts.append(
        '<g>'
        '<rect x="-20" y="-9" width="40" height="18" rx="5" fill="#ffffff" '
        'filter="url(#glow)">'
        f'<animateMotion dur="{duration}s" begin="-{begin}s" repeatCount="indefinite" rotate="0">'
        f'<mpath href="#{track_id}"/>'
        '</animateMotion>'
        '</rect>'
        '</g>'
    )

parts.extend([
    '<circle cx="900" cy="900" r="84" fill="#090f20" stroke="#f8fafc" '
    'stroke-width="6" filter="url(#glow)"/>',
    '<circle cx="900" cy="900" r="68" fill="#1e293b"/>',
    f'<image href="data:image/png;base64,{avatar}" x="832" y="832" '
    'width="136" height="136" clip-path="url(#avatarClip)" '
    'preserveAspectRatio="xMidYMid slice"/>',
    '<circle cx="900" cy="900" r="66" fill="none" stroke="#ffffff" '
    'stroke-opacity=".18" stroke-width="2"/>',
    '<text x="900" y="1012" fill="#f8fafc" font-family="Arial, sans-serif" '
    'font-size="18" font-weight="900" text-anchor="middle">@sasankgit</text>',
    f'<text x="1752" y="2078" fill="#64748b" font-family="Consolas, monospace" '
    f'font-size="13" text-anchor="end">{len(repos)} public repositories · intersecting metro</text>',
    '</svg>',
])

(root / "metro-map.svg").write_text("".join(parts), encoding="utf-8")
print(f"Generated metro for {len(repos)} repositories")
