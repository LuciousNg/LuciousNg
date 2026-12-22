"""Render the public GitHub contribution calendar as a koi pond."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
import os
import math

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

colors = ["#2a2137", "#663654", "#ac497a", "#ed77a5", "#ffd1da"]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="282" viewBox="0 0 1000 282" font-family="Consolas, monospace">
<defs>
  <linearGradient id="pond" x2=".9" y2="1">
    <stop stop-color="#241326"/><stop offset=".55" stop-color="#100e19"/><stop offset="1" stop-color="#142831"/>
  </linearGradient>
  <path id="petal" d="M0 0Q-12 -5 -6 -13L-2 -10L1 -14Q7 -6 0 0" fill="#ffabc8"/>
  <g id="bloom">
    <use xlink:href="#petal"/><use xlink:href="#petal" transform="rotate(72)"/>
    <use xlink:href="#petal" transform="rotate(144)"/><use xlink:href="#petal" transform="rotate(216)"/>
    <use xlink:href="#petal" transform="rotate(288)"/><circle r="3" fill="#ffe1a8"/>
  </g>
  <g id="koi">
    <path fill="#ffd4bb" d="M-24 0Q-36 -12 -47 -10Q-44 -1 -37 0Q-45 3 -46 11Q-32 8 -24 0">
      <animateTransform attributeName="transform" type="rotate" values="-19 -24 0;19 -24 0;-19 -24 0" dur=".85s" repeatCount="indefinite"/>
    </path>
    <path fill="#ffad9c" d="M-15 0Q-2 -20 6 -16L5 0L6 16Q-4 19 -15 0"/>
    <path fill="#fff3e0" d="M-31 0C-15 -4 -2 -15 12 -10Q28 0 12 10C-2 15 -15 4 -31 0"/>
    <path fill="#ff645b" d="M-22 -3L-14 -6Q-8 1 -15 6L-21 3ZM-5 -10Q4 -14 6 -9Q-2 -3 2 4Q-7 6 -5 -10M0 11Q5 2 11 10Z"/>
    <circle cx="12" r="5.5" fill="#fa534f"/><circle cx="14" cy="-6" r="1.6"/><circle cx="14" cy="6" r="1.6"/>
  </g>
</defs>
<style>@media(prefers-reduced-motion:reduce){.motion{display:none}}</style>
<rect x="1" y="1" width="998" height="280" rx="17" fill="url(#pond)" stroke="#663950"/>
<use xlink:href="#bloom" x="44" y="35"/>
<text x="70" y="42" fill="#fff0f6" font-family="Georgia, serif" font-size="25">Koi Pond</text>
<text x="192" y="40" fill="#ffabc8" font-size="16">桜 · Contribution calendar</text>''']
active = sum(level > 0 for level in days.values())
svg.append(f'<text x="966" y="41" fill="#9cdbcb" text-anchor="end" font-size="16">{active} active days</text>')
start = min(days)
start -= timedelta(days=(start.weekday() + 1) % 7)
for day, level in sorted(days.items()):
    week, row = divmod((day - start).days, 7)
    x, y = 49 + week * 17, 88 + row * 17
    if day.day == 1 and week < 52:
        svg.append(f'<text x="{x}" y="76" fill="#c9b2c6" font-size="13">{day:%b}</text>')
    svg.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="4" fill="{colors[level]}"/>')

# The fish passes six flowers on a closed route. Each catch starts a ripple.
svg.append('<g class="motion">')
route = [(143, 114), (431, 178), (774, 111), (884, 176), (574, 126), (267, 184)]
for index, (x, y) in enumerate(route):
    delay = 3 * index - 18
    svg.append(f'''<g transform="translate({x} {y})">
  <use xlink:href="#bloom">
    <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.48;.54;.97;1" begin="{delay}s" dur="18s" repeatCount="indefinite"/>
  </use>
  <circle fill="none" stroke="#a2f7ed" stroke-width="2">
    <animate attributeName="r" values="4;38;38" keyTimes="0;.09;1" begin="{delay}s" dur="18s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;0;0" keyTimes="0;.09;1" begin="{delay}s" dur="18s" repeatCount="indefinite"/>
  </circle>
</g>''')

# Sample a periodic Catmull-Rom curve at equal time intervals between flowers.
points = []
for index in range(len(route)):
    neighbors = [route[(index + offset) % len(route)] for offset in (-1, 0, 1, 2)]
    for step in range(30):
        t = step / 30
        coords = []
        for a, b, c, d in zip(*neighbors):
            value = b + .5 * t * (c-a + t * (2*a-5*b+4*c-d + t * (3*b-3*c+d-a)))
            coords.append(round(value, 2))
        points.append(coords)
points.append(points[0])
positions = ";".join(f"{x},{y}" for x,y in points)
angles = []
for index in range(len(points) - 1):
    x, y = points[index - 1 if index else -2]
    nx, ny = points[index + 1]
    angle = math.degrees(math.atan2(ny - y, nx - x))
    if angles:
        angle += 360 * round((angles[-1] - angle) / 360)
    angles.append(round(angle, 2))
angles.append(angles[0] + 360 * round((angles[-1] - angles[0]) / 360))
svg.append(f'''<g>
  <animateMotion values="{positions}" calcMode="linear" dur="18s" repeatCount="indefinite"/>
  <use xlink:href="#koi">
    <animateTransform attributeName="transform" type="rotate" values="{';'.join(map(str, angles))}" dur="18s" repeatCount="indefinite"/>
  </use>
</g></g>
<text x="49" y="252" font-size="15" fill="#ffb4cb">❯ koi collects sakura blossoms</text>
<text x="765" y="252" fill="#c9b2c6" font-size="14">Less</text>''')
for index, color in enumerate(colors):
    svg.append(f'<rect x="{811+index*18}" y="240" width="14" height="14" rx="4" fill="{color}"/>')
svg.append('<text x="911" y="252" fill="#c9b2c6" font-size="14">More</text></svg>')
Path("assets/koi.svg").write_text(chr(10).join(svg) + chr(10), encoding="utf-8")
