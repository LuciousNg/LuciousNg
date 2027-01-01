"""Render the public GitHub contribution calendar as pixel art."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
import os

from scenery import station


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

colors = ["#2d2b3e", "#855572", "#cc7f91", "#f4a77d", "#ffe2a0"]
active = sum(level > 0 for level in days.values())
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="450" viewBox="0 0 1000 450" font-family="Consolas,monospace" fill="#bcb4c9" font-size="15">
<title>Night train · GitHub contributions · {min(days)} to {max(days)}</title>
<defs>
<g id="car">
<path d="M4 -3h86v3H4Z" fill="#43243b"/>
<path d="M0 0h94v25H0Z" fill="#edaa85"/>
<path d="M5 18h84v2H5Z" fill="#b6555c"/>
<path d="M0 3h94v14H0ZM0 21h94v4H0Z" fill="#57344d"/>
<path d="M6 6h9v8H6zm14 0h9v8h-9zm14 0h9v8h-9zm14 0h9v8h-9zm14 0h9v8h-9zm14 0h11v8H76z" fill="#ffd792"/>
<path d="M8 25h14v4H8zm64 0h14v4H72Z" fill="#0d1019"/>
</g>
</defs>
<style>
@media(prefers-reduced-motion:no-preference){{
@keyframes cross{{from{{transform:translateX(-350px)}}to{{transform:translateX(1020px)}}}}
.train{{animation:cross 25s steps(300) -12s infinite}}
}}
</style>
<rect width="1000" height="450" fill="#10111b"/>
<!-- station -->
<text x="42" y="38" font-size="19" fill="#f4adc2">~/night-train</text>
<text x="958" y="38" text-anchor="end" fill="#ffd499" font-size="17">{active} active days</text>"""]
start = min(days)
start -= timedelta(days=(start.weekday() + 1) % 7)
weeks = {}
for day, level in sorted(days.items()):
    week, row = divmod((day - start).days, 7)
    weeks[week] = weeks.get(week, 0) + int(level > 0)
    x,y = 49+week*17, 278+row*17
    if day.day == 1 and week < 52:
        svg.append(f'<text x="{x}" y="265">{day:%b}</text>')
    svg.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="2" fill="{colors[level]}"/>')

svg[0] = svg[0].replace("<!-- station -->", station(weeks))
svg.append("""<g transform="translate(0 148)">
<g class="train" transform="translate(350)">
<use xlink:href="#car"/><use xlink:href="#car" x="97"/><use xlink:href="#car" x="194"/>
<path fill="#e3a595" d="M288 0h13l16 16v9h-29Z"/>
<path fill="#49324b" d="M288 3h12l10 11h-22Z"/>
<path fill="#ffe3a2" d="M311 16h7v4h-7Z"/>
<path fill="#ffe3a2" opacity=".2" d="M318 16l58 -7v14l-58 -3Z"/>
</g></g>""")
svg.append(f'<text x="49" y="427">{min(days):%d %b %Y} → {max(days):%d %b %Y}</text>')
svg.append('<text x="500" y="427" text-anchor="middle">1 lit floor = 1 active day</text>')
svg.append('<text x="751" y="427">Less</text><text x="912" y="427">More</text>')
for i, color in enumerate(colors):
    svg.append(f'<rect x="{800+21*i}" y="415" width="14" height="14" rx="2" fill="{color}"/>')
svg.append('</svg>')
output = Path(__file__).resolve().parents[1] / "assets/garden.svg"
output.write_text("\n".join(svg) + "\n", encoding="utf8", newline="\n")
