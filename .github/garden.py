"""Render the public GitHub contribution calendar as a flower garden."""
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
colors = ["#eedee3", "#f8baca", "#ef88a3", "#cd537b", "#92375b"]
active = sum(level > 0 for level in days.values())
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="283" viewBox="0 0 1000 283" font-family="Segoe UI,Arial,sans-serif" fill="#765361" font-size="15">
<title>Contribution garden Â· {min(days)} to {max(days)}</title>
<rect width="1000" height="283" rx="24" fill="#fff4f5"/>
<text x="39" y="47" font-family="Georgia,serif" font-size="30" fill="#512f42">Contribution garden</text>
<text x="959" y="45" text-anchor="end" fill="#a84463" font-size="19">{active} active days</text>
<defs>
<g id="bloom">
{''.join(f'<ellipse cy="-4.1" rx="3.2" ry="3.8" transform="rotate({a})"/>' for a in range(0,360,72))}
<circle r="1.8" fill="#fff3d3"/></g>
<path id="wing" d="M0 0C-23 -34 -31 -4 -11 1C-24 9 -6 25 0 0" fill="#aa4767" stroke="#fff6f3" stroke-width="1.4"/>
</defs>
<style>
@keyframes flutter {{to{{transform:scaleX(.35)}}}}
@media(prefers-reduced-motion:reduce){{.butterfly{{display:none}}}}
</style>"""]

start = min(days)
start -= timedelta(days=(start.weekday() + 1) % 7)
for day, level in sorted(days.items()):
    week, row = divmod((day - start).days, 7)
    x, y = 59 + week * 17, 102 + row * 17
    if day.day == 1 and week < 52:
        svg.append(f'<text x="{x-6}" y="80">{day:%b}</text>')
    if level:
        svg.append(f'<use xlink:href="#bloom" x="{x}" y="{y}" fill="{colors[level]}"/>')
    else:
        svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{colors[0]}"/>')

svg.append(f'<text x="51" y="252">{min(days):%d %b %Y} â€“ {max(days):%d %b %Y}</text>')
svg.append('<text x="761" y="252">Less</text><text x="912" y="252">More</text>')
for i, color in enumerate(colors):
    svg.append(f'<use xlink:href="#bloom" x="{810+21*i}" y="247" fill="{color}"/>')
svg.append("""
<g class="butterfly">
<animateMotion path="M350 127 C480 68 648 220 775 153 S951 171 725 194 S407 153 284 182 S116 98 350 127Z" dur="24s" repeatCount="indefinite" rotate="auto"/>
<g transform="rotate(90)">
<g style="animation:flutter .34s ease-in-out infinite alternate">
<use xlink:href="#wing"/><use xlink:href="#wing" transform="scale(-1 1)"/>
</g>
<ellipse rx="2" ry="9" fill="#542f48"/>
</g></g></svg>""")
output = Path(__file__).resolve().parents[1] / "assets/garden.svg"
output.write_text("\n".join(svg) + "\n", encoding="utf8", newline="\n")
