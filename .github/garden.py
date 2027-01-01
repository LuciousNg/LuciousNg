"""Render the public GitHub contribution calendar as pixel art."""
from datetime import date, timedelta
from html.parser import HTMLParser
from urllib.request import urlopen
import os

from scenery import station
from lake import excursion
from atmosphere import airborne, surface, loop
from math import sin, pi


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "td" and "data-date" in data and "data-level" in data:
            self.days[date.fromisoformat(data["data-date"])] = int(data["data-level"])


def fetch_calendar():
    owner = os.getenv("GITHUB_REPOSITORY_OWNER", "LuciousNg")
    calendar = Calendar()
    with urlopen(f"https://github.com/users/{owner}/contributions", timeout=30) as response:
        calendar.feed(response.read().decode())
    days = calendar.days
    if len(days) < 365 or (max(days) - min(days)).days + 1 != len(days):
        raise ValueError("Incomplete GitHub contribution calendar")
    return days


def render(days,sky):
    colors = ["#2d2b3e", "#855572", "#cc7f91", "#f4a77d", "#ffe2a0"]
    active = sum(level > 0 for level in days.values())
    # The engine, its reflection and signals use the same timeline.
    def progress(t):
        return (t+11/23)%1

    train=loop("translate",23,lambda t:f"{-420+1440*progress(t):.1f} 0",24)
    smoke=[]
    for i in range(4):
        def drift(t):
            return (t+i/4)%1
        spread=loop("scale",3,lambda t:f"{.35+2.1*drift(t):.2f}")
        rise=loop("translate",3,lambda t:f"{-drift(t)*(105+sky.wind*6):.1f} {-31*drift(t)**.72:.1f}",24)
        opacity=loop("opacity",3,lambda t:f"{.77*(1-drift(t)):.2f}")
        smoke.append(f'<g class="moving">{rise}{opacity}<g>{spread}<path d="M-7 -1h-3v-5h4v-4h8v2h4v6H2v3h-9Z"/></g></g>')
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="536" viewBox="0 0 1000 536" font-family="Consolas,monospace" fill="#bcb4c9" font-size="15">
    <title>{sky.title} · GitHub contributions · {min(days)} to {max(days)}</title>
    <defs>
    <linearGradient id="beam"><stop stop-color="#ffdf8b" stop-opacity=".65"/><stop offset="1" stop-color="#ffd98c" stop-opacity="0"/></linearGradient>
    <g id="wheel">
    <circle r="6" fill="#151321" stroke="#ba7163" stroke-width="2"/>
    <circle r="2" fill="#f9b776"/></g>
    <g id="car">
    <rect x="2" y="1" width="98" height="23" rx="3" fill="#9a4753"/>
    <path d="M0 0h4v-3h92v3h6v3H0Z" fill="#382638"/>
    <path d="M6 -4h87v2H6ZM2 4h98v12H2z" fill="#fbb479"/>
    <path d="M2 6h98v9H2ZM0 23h105v3H0Z" fill="#332237"/>
    <path d="M8 6h9v8H8zm14 0h9v8h-9zm14 0h9v8h-9zm14 0h9v8h-9zm14 0h9v8h-9zm14 0h9v8h-9z" fill="#ffe9a2"/>
    <path d="M8 10h3v4H8zm17 1h4v3h-4zm26-2h4v5h-4zm29 2h3v3h-3z" fill="#ba6b5b"/>
    <path d="M4 19h94M90 5v17" stroke="#f0a270"/>
    <path d="M8 24h14v5H8zm68 0h14v5H76z" fill="#100e17"/>
    </g>
    <g id="engine">
    <path fill="#242033" d="M0 0h39v9h44v13h7v4H0Z"/>
    <path fill="#a94c4c" d="M4 1h32v17H4zM0 21h86v3H0zM43 8h38v3H43z"/>
    <path fill="#ffc877" d="M7 4h10v10H7zm15 0h10v10H22zm15 14h45v2H37z"/>
    <path fill="#1c192b" d="M0 0v-4h39v4zm68 9V-2h-3v-5h17v5h-3V9Zm-20 0V2h10v7Z"/>
    <path fill="#f6a363" d="M0 -5h39v2H0zm66-2h15v2H66zm3 6h10v2H69Z"/>
    <use xlink:href="#wheel" x="14" y="23"/><use xlink:href="#wheel" x="37" y="23"/><use xlink:href="#wheel" x="60" y="23"/>
    <path d="M14 23h46" stroke="#e2a06d" stroke-width="2"/>
    <path fill="url(#beam)" d="M84 12l82 -12v28L84 17Z"/>
    <rect x="81" y="11" width="6" height="6" fill="#fff6b8"/>
    <g transform="translate(73 -7)" fill="#ffe4c8">
    {"".join(smoke)}
    </g></g>
    <clipPath id="arches">{"".join(f'<rect x="{12+84*i}" y="198" width="60" height="26" rx="13"/>' for i in range(12))}</clipPath>
    </defs>
    <style>
    @media(prefers-reduced-motion:reduce){{.moving{{display:none}}}}
    @media(prefers-reduced-motion:no-preference){{.still{{display:none}}}}
    </style>
    <rect width="1000" height="536" fill="#10111b"/>
    <!-- station -->
    <defs><linearGradient id="topFade" x2="0" y2="1"><stop stop-color="#10111b" stop-opacity=".90"/><stop offset="1" stop-color="#10111b" stop-opacity="0"/></linearGradient></defs>
    <rect width="1000" height="74" fill="url(#topFade)"/>
    <text x="42" y="38" font-size="19" fill="#f4adc2">~/lake-express</text>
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

    svg[0] = svg[0].replace("<!-- station -->", station(weeks,sky))
    svg.append(airborne(sky,(34,43,932,62),416))
    svg.append(surface(sky,[(42+84*j,217+j%3*4) for j in range(1,11,2)]))
    if not sky.wet:
        flight=loop("translate",30,lambda t:f"{int(1100-t*1200)} {int(72+sin(4*pi*t)*18)}",24)
        wings=loop("scale",1,lambda t:f"1 {sin(2*pi*t):.2f}")
        svg.append(f"""<g class="moving">{flight}
<path stroke="#241c32" stroke-width="2" fill="none" d="M-10 -5q7 0 10 5q2 -5 10 -5M14 6q6 0 8 4q2 -4 7 -4M34 15q5 0 7 4q3 -4 7 -4">{wings}</path></g>""")
    for x in (182,814):
        # Switch the signal as the engine crosses it, then clear the block.
        crossing=(x+420-400)/1440
        red=loop("opacity",23,lambda t:"1" if ((progress(t)-crossing)%1)<.34 else "0",8)
        svg.append(f"""<g transform="translate({x} 152)">
<path fill="#171526" d="M-2 0h4v25h-4ZM-6 -16h12V1H-6Z"/>
<circle cy="-5" r="2.7" fill="#9affcc"/>
<g class="moving">{red}<circle cy="-5" r="3" fill="#453340"/><circle cy="-12" r="2.7" fill="#ff7859"/></g></g>""")
    svg.append(f"""<g class="moving" clip-path="url(#arches)" opacity=".56">
    <g fill="#ffb46f">{train}
    <path d="M0 205h88v2H0zm105 0h88v2h-88zm105 0h88v2h-88zm105 0h38v2h-38z"/>
    <path opacity=".75" d="M12 211h48v2H12zm103 0h62v2h-62zm107 0h56v2h-56zm110 0h29v2h-29zM51 217h28v2H51zm96 0h21v2h-21zm106 0h32v2h-32z"/>
    </g></g><g transform="translate(0 148)">
    <defs><g id="train">
    <use xlink:href="#car"/><use xlink:href="#car" x="105"/><use xlink:href="#car" x="210"/>
    <use xlink:href="#engine" x="315"/>
    </g></defs>
    <use class="still" xlink:href="#train" x="350"/>
    <g class="moving">{train}<use xlink:href="#train"/></g></g>""")
    svg.append(sky.rain(0,244,43))
    svg.append(f'<text x="49" y="427">{min(days):%d %b %Y} → {max(days):%d %b %Y}</text>')
    svg.append('<text x="500" y="427" text-anchor="middle">1 lit floor = 1 active day</text>')
    svg.append('<text x="751" y="427">Less</text><text x="912" y="427">More</text>')
    for i, color in enumerate(colors):
        svg.append(f'<rect x="{800+21*i}" y="415" width="14" height="14" rx="2" fill="{color}"/>')
    svg.append('<g transform="translate(0 444)">'+excursion(sky,home=True)+'</g>')
    svg.append('</svg>')
    return "\n".join(svg) + "\n"
