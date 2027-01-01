"""Run with Python 3 to regenerate the two illustrated profile panels."""
from pathlib import Path
from random import Random

assets = Path(__file__).resolve().parents[1] / "assets"
rng = Random(37)
ink, rose, muted = "#512f42", "#a84463", "#765361"


def panel(height, title):
    return [f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="{height}" viewBox="0 0 1000 {height}" font-family="Segoe UI,Arial,sans-serif" fill="{ink}">
<title>{title}</title>
<style>
@keyframes sway {{from{{transform:rotate(-3deg)}}to{{transform:rotate(4deg)}}}}
@keyframes fall {{0%{{opacity:0;transform:translate(0,0)}}15%,75%{{opacity:1}}50%{{transform:translate(48px,100px) rotate(165deg)}}100%{{opacity:0;transform:translate(19px,225px) rotate(330deg)}}}}
@keyframes float {{to{{transform:translateY(-6px)}}}}
@media(prefers-reduced-motion:reduce){{g{{animation:none!important}}}}
</style>
<defs>
<linearGradient id="paper" x2="1" y2=".25"><stop stop-color="#ffe1e7"/><stop offset=".62" stop-color="#fff7f5"/><stop offset="1" stop-color="#ffeff2"/></linearGradient>
<path id="petal" d="M0 0Q-8 -8 -3 -11L0 -9L3 -11Q8 -8 0 0"/>
<g id="flower">{''.join(f'<use xlink:href="#petal" transform="rotate({a})"/>' for a in range(0,360,72))}<circle r="3" fill="#d96a83"/><circle r="1.5" fill="#ffe2ad"/></g>
<clipPath id="frame"><rect width="1000" height="{height}" rx="24"/></clipPath>
</defs>
<g clip-path="url(#frame)"><rect width="1000" height="{height}" fill="url(#paper)"/>"""]


def label(x, y, value, size=18, color=ink, attrs=""):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {attrs}>{value}</text>')


def save(name):
    svg.append('</g></svg>')
    (assets / name).write_text("\n".join(svg) + "\n", encoding="utf8", newline="\n")


svg = panel(416, "Nguyen Phuc Binh · LuciousNg")
svg.append("""
<circle cx="343" cy="184" r="109" fill="#fff9ec"/>
<path fill="#f4cfd6" d="M0 256Q70 202 151 269T320 264Q390 210 465 255L510 282H0"/>
<path fill="#e7bcc9" d="M0 271Q80 233 202 296Q254 314 342 281T509 299H0"/>
<path fill="#fff3ee" d="M0 301H496L427 312H0"/>
<path fill="#d79bab" d="M0 373Q181 333 304 366T492 416H0"/>
<path fill="#bc788e" d="M0 399Q119 353 317 395L402 416H0"/>
<path fill="#704055" d="M86 379Q154 361 164 318C181 257 137 241 169 182L134 157L92 137L57 140L98 130L140 148L167 162L156 112L181 171Q203 143 208 117L195 82L214 106L242 64L220 118Q216 146 185 190Q164 233 199 269Q201 232 248 200L275 178L277 131L286 169L325 136L370 124L330 145L292 183L341 178L396 151L347 187L283 195Q198 238 206 289Q214 354 277 366L209 360L223 376L171 362Z"/>
<path fill="#996075" d="M142 366Q200 339 179 271T181 193Q170 224 193 269T167 355M202 270Q219 221 278 197Q208 241 202 270"/>
""")
# Hanging shoots rotate around their individual attachment points.
for i, (x,y,h) in enumerate([(39,147,109),(70,133,164),(94,143,107),(128,161,64),
                              (232,137,63),(305,151,91),(354,161,117),(387,134,82),(414,145,146),(442,144,70)]):
    svg.append(f'<g transform="translate({x} {y})"><g style="animation:sway {3+i%4*.63}s ease-in-out -{i*1.3}s infinite alternate"><path d="M0 0Q-12 {h//2} 0 {h}" fill="none" stroke="#a67279"/>')
    for j in range(12,h,10):
        t = j/h
        color = rng.choice(["#88998a","#a1af95","#b67586","#cc8f98"])
        svg.append(f'<path transform="translate({-24*t*(1-t):.1f} {j}) scale({(-1)**(j//10)} 1)" fill="{color}" d="M0 0Q12 2 10 17Q2 13 0 0"/>')
    svg.append(f'<use xlink:href="#flower" transform="translate(0 {h}) scale(.55)" fill="#f58ca6"/></g></g>')

# Build the canopy from irregular clusters with shaded lower edges.
for x,y,w,h in [(91,121,63,35),(155,102,75,45),(227,85,79,44),(300,109,64,43),
                (360,130,69,38),(407,144,47,25),(60,145,47,27),(137,143,51,31),
                (245,128,55,30),(210,62,53,29),(324,158,43,24),(178,112,42,32)]:
    svg.append(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="#f397ad"/>')
    for _ in range(46):
        u,v = rng.uniform(-1,1),rng.uniform(-1,1)
        if u*u+v*v > 1.1:
            continue
        color = rng.choice(["#e47794","#f08fa5","#ffb5c2"] if v>.3 else ["#ffb1be","#ffced4","#fff0eb","#ff99af"])
        svg.append(f'<use xlink:href="#flower" fill="{color}" transform="translate({x+u*w:.0f} {y+v*h:.0f}) rotate({rng.randrange(72)}) scale({rng.uniform(.52,1.47):.2f})"/>')
for i in range(55):
    x = rng.randrange(12,399)
    y = 362 + int((x-165)**2*.00075) + rng.randrange(38)
    svg.append(f'<ellipse cx="{x}" cy="{y}" rx="5" ry="2" fill="#ffced6" transform="rotate({rng.randrange(-40,40)} {x} {y})"/>')
for i in range(20):
    svg.append(f'<g transform="translate({rng.randrange(12,440)} {rng.randrange(87,208)})"><g style="animation:fall {6+i%5}s linear -{i*1.73}s infinite"><use xlink:href="#petal" fill="#ea7897" transform="scale(.72)"/></g></g>')

small = 'font-weight="600" letter-spacing="2.6"'
serif = 'font-family="Georgia,serif"'
label(524,55,"@LUCIOUSNG",15,rose,small)
label(521,117,"Nguyen Phuc Binh",51,ink,serif)
label(524,156,"AI Student &amp; Researcher",24,rose)
label(524,201,"UET · Vietnam National University",20)
label(524,230,"Data Science and Knowledge Technology",18,muted)
label(524,254,"Laboratory",18,muted)
svg.append('<path d="M524 277H948" stroke="#e6b9c5"/>')
label(524,310,"Computer Vision · Edge AI · Model Optimization",18)
label(524,340,"DevOps + AI → MLOps",18)
label(524,383,"Valedictorian · A01 Entrance Exam",18,rose,serif)
save("sakura.svg")

svg = panel(420, "Languages, databases and learning path")
label(39,47,"Languages &amp; Databases",30,ink,serif)
svg.append('<path d="M0 56Q500 112 1000 56" stroke="#b87a8b" stroke-width="2" fill="none"/>')
for i,(name,sample) in enumerate([("Python","import torch"),("C++","std::vector"),("Java","class Main {}"),("Bash","#!/bin/bash"),("PostgreSQL","SELECT now();")]):
    x = 126+i*187
    y = round(56+112*x/1000*(1-x/1000))
    svg.append(f"""<g transform="translate({x} {y})">
<g style="animation:sway {3+i*.41}s ease-in-out -{i*2}s infinite alternate">
<path fill="#eab5c1" d="M-80 40L-60 20H60L80 40V119H-80Z"/>
<path fill="#fffdfa" stroke="#d89aac" d="M-80 36L-60 16H60L80 36V115H-80Z"/>
<circle cy="30" r="5" fill="#e7a2b5"/>
<path d="M0 30Q-12 -6 0 0Q12 -6 0 30" stroke="#a85b71" fill="none" stroke-width="2"/>
<use xlink:href="#flower" transform="translate(0 0) scale(.86)" fill="#f297af"/>""")
    label(0,65,name,22,ink,'text-anchor="middle" font-weight="600"')
    label(0,93,sample,15,rose,'text-anchor="middle" font-family="Consolas,monospace"')
    svg.append('</g></g>')
label(39,258,"Tools I use",27,ink,serif)
label(523,258,"Learning path",27,ink,serif)
svg.append('<path d="M491 241V392" stroke="#eac1cd"/>')
for i,line in enumerate(["PyTorch · TensorFlow · scikit-learn","OpenCV · Hugging Face · NumPy · Pandas","Matplotlib · Jupyter · LaTeX","Docker · Git · Linux"]):
    label(40,294+31*i,line)
for i,(stage,line) in enumerate([("Now","Linux administration · Networking"),("","Docker Compose · GitHub Actions"),("Next","Kubernetes · Terraform · MLOps"),("Math","Calculus · Linear algebra · Statistics")]):
    label(524,294+31*i,stage,17,rose,'font-weight="600"')
    label(598,294+31*i,line)
save("workspace.svg")
