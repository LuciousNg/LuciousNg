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
colors = ["#262431", "#795069", "#c5798f", "#ec9d83", "#ffda86"]
active = sum(level > 0 for level in days.values())
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="356" viewBox="0 0 1000 356" font-family="Consolas,monospace" fill="#c1afc7" font-size="15">
<title>Contribution calendar · {min(days)} to {max(days)}</title>
<rect width="1000" height="356" fill="#10111b"/>
<text x="36" y="43" font-size="19" fill="#efacc4">~/contribution-meadow</text>
<text x="959" y="43" text-anchor="end" fill="#e9bcab" font-size="17">{active} active days</text>
<text x="500" y="43" font-size="14" text-anchor="middle">One flower per active week</text>
<style>
@keyframes grow {{from{{transform:rotate(-6deg)}}to{{transform:rotate(9deg)}}}}

@keyframes patrol {{
  0% {{transform:translateX(87px)}}
  49% {{transform:translateX(891px)}}
  50% {{transform:translateX(891px) scaleX(-1)}}
  99%,100% {{transform:translateX(87px) scaleX(-1)}}
}}
@keyframes hop {{to{{transform:translateY(-4px)}}}}
@keyframes paws {{to{{transform:translateX(4px)}}}}
@media(prefers-reduced-motion:no-preference){{
  .cat{{animation:patrol 30s steps(250) infinite}}
  .body{{animation:hop .3s steps(2) infinite alternate}}
  .feet{{animation:paws .3s steps(1) infinite alternate}}
  .star{{animation:hop .6s steps(3) infinite alternate}}
}}
</style>
"""]

start = min(days)
start -= timedelta(days=(start.weekday() + 1) % 7)
weekly = {}
for day, level in sorted(days.items()):
    week, row = divmod((day - start).days, 7)
    x, y = 49 + week * 17, 91 + row * 17
    weekly[week] = weekly.get(week, 0) + int(level > 0)
    if day.day == 1 and week < 52:
        svg.append(f'<text x="{x}" y="78">{day:%b}</text>')
    svg.append(f'<rect x="{x}" y="{y}" width="14" height="14" fill="{colors[level]}"/>')

# Each stem is aligned with its calendar column and grows six pixels per active day.
for week, count in weekly.items():
    x = 56 + week * 17
    svg.append(f'<g transform="translate({x} 303)">')
    svg.append('<path d="M-8 0v-5h3v-6h2v6h4v-3h3v4h4v4Z" fill="#39524d"/>')
    if count:
        height = 20 + count * 6
        color = colors[1 + (count // 2)]
        svg.append(f"""<g style="animation:grow {2.5+week%4*.3}s ease-in-out -{week*.51:.2f}s infinite alternate">
<path d="M0 0V-{height}" stroke="#699687" stroke-width="3"/>
<path fill="#78ae90" d="M0 -10h-5v-4h-3v-5h5v4h3ZM0 -15h4v-6h4v-3H3v4H0Z"/>
<g transform="translate(0 -{height})">
<path fill="{color}" d="M-3 -8h6v5h5v6H3v5h-6V3h-5v-6h5Z"/>
<rect x="-2" y="-2" width="4" height="4" fill="#ffedb4"/>
</g></g>""")
    svg.append('</g>')
svg.append('<path stroke="#465a52" stroke-width="2" d="M49 303H952"/>')
svg.append("""<g transform="translate(0 287)">
<g class="cat" style="transform:translateX(460px)" fill="#eaa7c2">
<g class="star"><path d="M44 -10h4v6h6v4h-6v6h-4V0h-6v-4h6Z" fill="#ffe1b8"/></g>
<path class="feet" d="M-15 9h6v7h-6zM3 9h6v7H3z"/>
<g class="body">
<path d="M-17 12V6h-7V1h-4v-12h5v9h6v-3h13v-12h4v4h4v3h6v-3h4v-4h4V5h-4v7Z"/>
<path d="M0 -6h3v5H0zM12 -6h3v5h-3zM6 0h3v2H6z" fill="#302134"/>
<path d="M-13 -5h4v7h-4zM-6 -5h3v5h-3z" fill="#be7395"/>
</g></g></g>""")
svg.append(f'<text x="49" y="337">{min(days):%d %b %Y} → {max(days):%d %b %Y}</text>')
svg.append('<text x="751" y="337">Less</text><text x="912" y="337">More</text>')
for i, color in enumerate(colors):
    svg.append(f'<rect x="{800+21*i}" y="325" width="14" height="14" fill="{color}"/>')
svg.append('</svg>')
output = Path(__file__).resolve().parents[1] / "assets/garden.svg"
output.write_text("\n".join(svg) + "\n", encoding="utf8", newline="\n")
