"""Render the public GitHub contribution calendar as pixel art."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
import os


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "td" and "data-date" in data and "data-level" in data:
            self.days[date.fromisoformat(data["data-date"])] = int(data["data-level"])


owner = os.getenv("GITHUB_REPOSITORY_OWNER", "LuciousNg")
calendar = Calendar()
with urlopen(f"https://github.com/users/{owner}/contributions", timeout=30) as response:
    calendar.feed(response.read().decode())
days = calendar.days
if len(days) < 365 or (max(days) - min(days)).days + 1 != len(days):
    raise ValueError("Incomplete GitHub contribution calendar")
colors = ["#2b2536", "#633e59", "#a35e80", "#db87a8", "#ffcbdb"]
active = sum(level > 0 for level in days.values())
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="280" viewBox="0 0 1000 280" font-family="Consolas,monospace" fill="#c1afc7" font-size="15">
<title>Contribution calendar · {min(days)} to {max(days)}</title>
<rect x="1" y="1" width="998" height="278" rx="8" fill="#14121e" stroke="#453448"/>
<text x="36" y="43" font-size="19" fill="#efacc4">❯ git log --graph</text>
<text x="959" y="43" text-anchor="end" fill="#bbb2df" font-size="17">{active} active days</text>
<style>
@keyframes patrol {{
  0% {{transform:translateX(270px)}}
  49% {{transform:translateX(725px)}}
  50% {{transform:translateX(725px) scaleX(-1)}}
  99%,100% {{transform:translateX(270px) scaleX(-1)}}
}}
@keyframes hop {{to{{transform:translateY(-4px)}}}}
@keyframes paws {{to{{transform:translateX(4px)}}}}
@media(prefers-reduced-motion:no-preference){{
  .cat{{animation:patrol 18s steps(110) infinite}}
  .body{{animation:hop .3s steps(2) infinite alternate}}
  .feet{{animation:paws .3s steps(1) infinite alternate}}
  .star{{animation:hop .6s steps(3) infinite alternate}}
}}
</style>
<g transform="translate(0 34)">
<g class="cat" style="transform:translateX(460px)" fill="#eaa7c2">
<g class="star"><path d="M44 -10h4v6h6v4h-6v6h-4V0h-6v-4h6Z" fill="#ffe1b8"/></g>
<path class="feet" d="M-15 9h6v7h-6zM3 9h6v7H3z"/>
<g class="body">
<path d="M-17 12V6h-7V1h-4v-12h5v9h6v-3h13v-12h4v4h4v3h6v-3h4v-4h4V5h-4v7Z"/>
<path d="M0 -6h3v5H0zM12 -6h3v5h-3zM6 0h3v2H6z" fill="#302134"/>
<path d="M-13 -5h4v7h-4zM-6 -5h3v5h-3z" fill="#be7395"/>
</g></g></g>"""]

start = min(days)
start -= timedelta(days=(start.weekday() + 1) % 7)
for day, level in sorted(days.items()):
    week, row = divmod((day - start).days, 7)
    x, y = 49 + week * 17, 91 + row * 17
    if day.day == 1 and week < 52:
        svg.append(f'<text x="{x}" y="78">{day:%b}</text>')
    svg.append(f'<rect x="{x}" y="{y}" width="14" height="14" fill="{colors[level]}"/>')

svg.append(f'<text x="49" y="249">{min(days):%d %b %Y} → {max(days):%d %b %Y}</text>')
svg.append('<text x="751" y="249">Less</text><text x="912" y="249">More</text>')
for i, color in enumerate(colors):
    svg.append(f'<rect x="{800+21*i}" y="237" width="14" height="14" fill="{color}"/>')
svg.append('</svg>')
output = Path(__file__).resolve().parents[1] / "assets/garden.svg"
output.write_text("\n".join(svg) + "\n", encoding="utf8", newline="\n")
