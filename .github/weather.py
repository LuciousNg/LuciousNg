"""Render a windblown golden willow using current Hanoi conditions."""
import json
from pathlib import Path
from random import Random
from urllib.request import urlopen

URL = ("https://api.open-meteo.com/v1/forecast?latitude=21.0285&longitude=105.8542"
       "&current=weather_code,is_day,wind_speed_10m,temperature_2m&timezone=Asia%2FBangkok")
OUTPUT = Path(__file__).resolve().parents[1] / "assets/willow.svg"


def conditions(code):
    if code >= 95:
        return "Storm"
    if code in (71, 73, 75, 77, 85, 86):
        return "Snow"
    if code >= 51:
        return "Rain"
    if code in (45, 48):
        return "Fog"
    return ["Clear", "Mostly clear", "Partly cloudy", "Overcast"][code]


def render(current):
    weather = conditions(current["weather_code"])
    day = current["is_day"] == 1
    wet = weather in ("Rain", "Storm", "Snow")
    clear = weather in ("Clear", "Mostly clear", "Partly cloudy")
    wind = min(4, int(current["wind_speed_10m"] / 6))
    temp = round(current["temperature_2m"])
    sky, horizon = (("#294862", "#ffc790") if clear else ("#3f5266", "#aab5c0")) if day else (
        ("#101325", "#40304a") if clear else ("#101320", "#343548"))
    rng = Random(51)
    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="410" viewBox="0 0 1000 410" font-family="Consolas,monospace">
<title>Nguyen Phuc Binh · Hanoi · {weather} · {temp}°C</title>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset=".78" stop-color="{horizon}"/><stop offset="1" stop-color="#10111b"/></linearGradient>
<linearGradient id="shade"><stop stop-color="#10111b"/><stop offset=".44" stop-color="#10111b"/><stop offset=".63" stop-color="#10111b" stop-opacity="0"/></linearGradient>
<radialGradient id="light"><stop stop-color="#ffcb79" stop-opacity=".55"/><stop offset="1" stop-color="#ffb469" stop-opacity="0"/></radialGradient>
<path id="leaf" d="M0 0h4v5H2v5H0v4h-3V6h3Z"/>
<g id="cloud"><path d="M0 0h25v-8h24v-8h36v-7h55v9h21v7h28v7h53v6H0Z"/></g>
</defs>
<style>
@keyframes wind {{
  0%,100% {{transform:rotate(4deg)}} 32% {{transform:rotate({13+wind*3}deg)}}
  53% {{transform:rotate(8deg)}} 72% {{transform:rotate({10+wind*2}deg)}}
}}
@keyframes tip {{0%,100%{{transform:rotate(-6deg)}}45%{{transform:rotate({12+wind*2}deg)}}75%{{transform:rotate(1deg)}}}}
@keyframes drift {{to{{transform:translate(-60px,3px)}}}}
@keyframes glow {{to{{opacity:.2;transform:translate(-14px,-8px)}}}}
@keyframes fall {{
  0%{{opacity:0}} 10%,80%{{opacity:1}}
  34%{{transform:translate(-80px,55px) rotate(130deg)}}
  60%{{transform:translate(-102px,114px) rotate(260deg)}}
  100%{{transform:translate(-182px,185px) rotate(405deg);opacity:0}}
}}
@keyframes shower {{to{{transform:translate(-74px,460px)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.rain{{display:none}}}}
</style>
<rect width="1000" height="410" fill="url(#sky)"/>"""]
    add = out.append

    def rect(x, y, w, h, c):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')

    def label(x, y, value, size=18, color="#e9dfe6", attrs=""):
        add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {attrs}>{value}</text>')

    if clear:
        if not day:
            for _ in range(48):
                label(rng.randrange(470,1000), rng.randrange(10,255), rng.choice("...+*"), 11, "#dfc5be")
        add('<circle cx="592" cy="89" r="87" fill="url(#light)"/>')
        for i in range(-9,10):
            for j in range(-9,10):
                if i*i+j*j <= 81 and (day or (i-4)**2+(j+3)**2 > 70):
                    rect(592+i*4,89+j*4,4,4,"#ffe6b4")
    if weather != "Clear":
        for i in range(3 if clear else 14):
            x, y = rng.randrange(490,1000), rng.randrange(28,235)
            add(f'<g transform="translate({x} {y}) scale({rng.choice([.6,1,1.6])})"><use xlink:href="#cloud" fill="#d2d0dd" opacity="{.18 if day else .065}" style="animation:drift {12+i}s ease-in-out -{i*3}s infinite alternate"/></g>')

    # Distant windows and their reflections across the lake.
    rect(420,285,580,125,"#292735" if not day else "#647583")
    for x in range(440,1000,16):
        y = rng.randrange(239,277,4)
        rect(x,y,16,285-y,"#232232" if not day else "#515969")
        for j in range(y+5,282,7):
            if rng.random()<.38:
                rect(x+4,j,5,2,"#eda878" if not day else "#838794")
    for i in range(110):
        x,y = rng.randrange(470,1000),rng.randrange(287,365)
        c = rng.choice(["#51404a","#756055","#3e3849"] if not day else ["#83919a","#afb0ac"])
        rect(x,y,rng.randrange(4,33),2,c)
    add('<path fill="#191822" d="M470 410v-26h60v-8h75v-8h48v-8h54v-7h65v-6h117v6h72v5h39v52Z"/>')
    for _ in range(164):
        x=rng.randrange(640,1000)
        y=rng.randrange(362+max(0,(740-x)//6),410)
        rect(x,y,rng.choice([3,5,8]),2,rng.choice(["#916243","#594033","#cd8950","#493540"]))

    # Branches taper from root to tip. Leave open space below the crown.
    for points,width in [
        ([(851,351),(831,308),(816,251),(824,190),(791,131),(757,90)],38),
        ([(820,254),(780,209),(732,181),(701,128)],18),
        ([(822,231),(872,177),(906,112)],20),
        ([(814,200),(842,156),(846,87)],12),
        ([(835,300),(866,232),(930,184),(970,128)],12)]:
        for k,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
            for step in range(12):
                a,b = int(x+(u-x)*step/12),int(y+(v-y)*step/12)
                w=max(5,int(width*(1-(k+step/12)/len(points))))
                rect(a-w//2,b,w,9,"#30212a")
                rect(a-w//2,b,4,9,"#86563c")
    add('<path fill="#30212a" d="M830 321l-13 29-40 12h126l-34-12-22-27Z"/>')

    # Reuse curved sprays. Each tip follows the upper branch with a phase lag.
    rng.seed(712)
    add('<defs>')
    for variant in range(6):
        add(f'<g id="spray{variant}"><path d="M0 0l-4 24v28l-5 22" stroke="currentColor" stroke-width="1.6" fill="none"/>')
        for j in range(14):
            x = rng.randrange(-8,2)
            angle = rng.randrange(-29,48)
            add(f'<use xlink:href="#leaf" transform="translate({x} {j*5}) rotate({angle})" opacity="{rng.choice([.65,.85,1])}"/>')
        add('</g>')
    add('</defs>')
    palette = ["#62402b","#8c582e","#b87934","#e5a947","#ffd479"]
    clusters = [(722,138,91,54),(904,128,116,78),(811,100,138,78),
                (963,151,58,41),(773,147,90,41),(853,136,87,51)]
    for layer,(cx,cy,w,h) in enumerate(clusters):
        # A dark core keeps the crown continuous between gusts.
        for y in range(-h,h,5):
            half = int(w*(1-(y/h)**2)**.5*rng.uniform(.87,1))
            rect(cx-half,cy+y,2*half,6,palette[0 if y>0 else 1])
        texture = Random(cx)
        for _ in range(w//2):
            u = texture.uniform(-1,1)
            x=int(cx+w*u)
            y=int(cy-h*(1-u*u)**.5+texture.randrange(-4,h//2))
            color=texture.choice(palette[1:4])
            add(f'<use xlink:href="#spray{texture.randrange(6)}" transform="translate({x} {y}) rotate(24) scale(1 .54)" fill="{color}" color="{color}"/>')
        for i in range(w//3):
            u=rng.uniform(-1,1)
            x=int(cx+w*u)
            y=int(cy-h*(1-u*u)**.5+rng.randrange(-7,h))
            length=rng.uniform(.43,.95)
            if layer in (0,3) or (layer==1 and x>897):
                length+=rng.uniform(.04,.36)
            shade=rng.choices(range(5),[2,4,5,3,1])[0]
            if x<730:
                shade=min(4,shade+1)
            color=palette[shade]
            duration=round(7.8-wind*.7+rng.uniform(-.6,.6),2)
            phase=round(-3+x*.002+rng.uniform(-.5,.5),2)
            add(f'''<g transform="translate({x} {y}) scale({rng.choice([.85,1,1.3])} {length:.2f})" fill="{color}" color="{color}">
<g style="animation:wind {duration}s ease-in-out {phase}s infinite">
<use xlink:href="#spray{i%6}"/>
<g transform="translate(-8 70)"><g style="animation:tip {duration}s ease-in-out {phase+.4:.2f}s infinite"><use xlink:href="#spray{(i+1)%6}"/></g></g>
</g></g>''')
    if weather == "Fog":
        for i in range(5):
            add(f'<g style="animation:drift {9+i}s ease-in-out -{i*4}s infinite alternate"><ellipse cx="{640+i*90}" cy="{216+i*26}" rx="380" ry="56" fill="#ccd3dc" opacity=".16"/></g>')
    if wet:
        add('<g class="rain" opacity=".49">')
        for i in range(145 if weather=="Storm" else 96):
            x=rng.randrange(500,1080)
            speed=rng.uniform(.64,1.1) if weather!="Snow" else rng.uniform(4,7)
            add(f'<g transform="translate({x} -25)"><g style="animation:shower {speed:.2f}s linear -{rng.random()*speed:.2f}s infinite">')
            if weather=="Snow":
                rect(0,0,4,4,"white")
            else:
                add('<path d="M0 0l-3 18" stroke="#b8d2e9" stroke-width="1.4"/>')
            add('</g></g>')
        add('</g>')
    elif not day:
        for i in range(10):
            x,y=rng.randrange(578,994),rng.randrange(265,382)
            add(f'<g style="animation:glow {3+i%3}s ease-in-out -{i*1.7}s infinite alternate"><circle cx="{x}" cy="{y}" r="10" fill="url(#light)"/>')
            rect(x-1,y-1,3,3,"#ffdf9c")
            add('</g>')
    for i in range(19):
        x,y=rng.randrange(663,1030),rng.randrange(125,218)
        add(f'<g transform="translate({x} {y})"><g style="animation:fall {7+i%4-wind*.8:.1f}s linear -{i*1.37:.2f}s infinite"><use xlink:href="#leaf" fill="{rng.choice(palette[2:])}" transform="scale(.76)"/></g></g>')
    add('<rect width="1000" height="410" fill="url(#shade)"/>')
    label(42,50,"~/luciousng",18,"#efa8be")
    label(42,109,"Nguyen Phuc Binh",44,"#fff0ed",'font-weight="bold"')
    label(42,146,"AI Student &amp; Researcher",22,"#efa8be")
    label(42,193,"UET · Vietnam National University")
    label(42,222,"Data Science and Knowledge Technology",17,"#b9afc1")
    label(42,246,"Laboratory",17,"#b9afc1")
    label(42,287,"Computer Vision · Edge AI · MLOps",18)
    label(42,314,"Model Optimization",18)
    label(42,358,"★ Valedictorian · A01 Entrance Exam",17,"#e9bcab")
    rect(652,372,348,38,"#10111b")
    label(977,397,f"Hanoi · {weather} · {temp}°C",17,"#ffda98",'text-anchor="end"')
    add('</svg>')
    return "\n".join(out)+"\n"


if __name__ == "__main__":
    with urlopen(URL, timeout=25) as response:
        state = json.load(response)["current"]
    print(state)
    OUTPUT.write_text(render(state),encoding="utf8",newline="\n")
