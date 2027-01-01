"""Render a windblown golden willow using current Hanoi conditions."""
import base64
import io
import json
from math import sin, cos, pi
from PIL import Image, ImageDraw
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



def mix(a, b, t):
    return tuple(round(x+(y-x)*max(0,min(1,t))) for x,y in zip(a,b))


def layer(im):
    """Pack static details once. The browser only animates whole layers."""
    x,y,right,bottom = im.getbbox()
    buf = io.BytesIO()
    im.crop((x,y,right,bottom)).quantize(colors=128).save(buf, format="PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode("ascii")
    return (f'<image x="{x+400}" y="{y}" width="{right-x}" height="{bottom-y}" '
            f'xlink:href="data:image/png;base64,{data}"/>')


def landscape(day, weather):
    r = Random(12)
    clear = weather in ("Clear", "Mostly clear", "Partly cloudy")
    top, low = ((40,81,113),(255,206,141)) if day else ((12,17,35),(142,96,119))
    if not clear:
        top,low = ((64,85,110),(196,196,186)) if day else ((14,19,37),(105,89,119))
    im = Image.new("RGBA",(600,410))
    d = ImageDraw.Draw(im)
    for y in range(410):
        t = y/282 if y<282 else .8-(y-282)/135
        d.line((0,y,600,y),mix(top,low,t**1.55 if t>0 else 0))
    if not day:
        for _ in range(90 if clear else 24):
            x,y = r.randrange(600),r.randrange(160)
            d.point((x,y),r.choice(["#e2c8bb","#9e9ab8"]))
    if clear:
        for y in range(25,192):
            for x in range(91,258):
                distance=((x-174)**2+(y-108)**2)**.5
                if distance<83:
                    fade=(1-distance/83)**2*.75
                    im.putpixel((x,y),mix(im.getpixel((x,y)),(255,196,126,255),fade))
                if distance<=22 and (day or (x-183)**2+(y-100)**2>21**2):
                    im.putpixel((x,y),(255,241,187,255))
    for _ in range(14 if clear else 48):
        x,y=r.randrange(560),r.randrange(30,205)
        tint=mix(mix(top,low,(y/282)**1.55),low,.12)
        for j in range(5):
            dx=r.randrange(-25,25)
            d.line((x+dx,y+j,x+dx+r.randrange(25,93),y+j),tint)
    # Successive mountain ridges and a low line of shore lights.
    for k in range(4):
        tint=mix(low,top,.38+.14*k)
        for x in range(600):
            y=int(210+k*19+14*sin(x/51+2*k)+9*cos(x/29+k)+3*sin(x/8)+r.uniform(-1,2))
            d.line((x,y,x,281),tint)
    for _ in range(430):
        x,y=r.randrange(600),r.randrange(283,366)
        c=mix(top,low,r.uniform(.35,.9)*(365-y)/82)
        d.line((x,y,x+r.randrange(3,31),y),c)
    for _ in range(43):
        x=r.randrange(600)
        y=r.randrange(273,281)
        d.rectangle((x,y,x+2,y+1),"#ffdb99" if not day else "#ddd3b3")
        for j in range(4):
            v=r.randrange(285,310)
            d.line((x-1,v,x+3,v),"#ab7967")
    if weather=="Fog":
        for y in range(150,350):
            for x in range(600):
                m=.58*sin(pi*(y-150)/200)**2
                im.putpixel((x,y),mix(im.getpixel((x,y)),(207,207,210,255),m))
    return im


def willow(im):
    r=Random(104)
    d=ImageDraw.Draw(im)
    # A dark bank with tufts of grass and reflected amber light.
    for x in range(600):
        y=int(332+((x-413)/59)**2+3*sin(x/39)+r.random()*2)
        d.line((x,y,x,410),"#10121c")
        for j in range(3):
            v=y+r.randrange(19)
            d.line((x,v,x-r.randrange(6),v-r.randrange(2,10)),r.choice(["#232130","#423039","#735041"]))
    for _ in range(380):
        x,y=r.randrange(200,600),r.randrange(341,371)
        d.line((x,y,x+r.randrange(1,5),y),r.choice(["#302030","#4f3433","#805239"]))
    # Curved limbs with a narrow rim facing the lake.
    def branch(points, width):
        a,b,c,e=points
        for i in range(121):
            t=i/120
            x,y=[round(u*(1-t)**3+3*v*t*(1-t)**2+3*w*t*t*(1-t)+z*t**3) for u,v,w,z in zip(a,b,c,e)]
            rad=max(1,int(width*(1-t)**1.35))
            d.ellipse((x-rad,y-rad,x+rad,y+rad),"#211820")
            d.line((x-rad,y,x-rad+rad//4,y),"#774137")
    branch([(421,330),(353,239),(474,175),(343,89)],21)
    branch([(400,263),(381,209),(320,229),(286,116)],12)
    branch([(405,240),(435,180),(503,198),(533,98)],14)
    branch([(397,219),(417,167),(320,162),(318,109)],8)
    branch([(414,282),(447,219),(518,243),(555,162)],8)
    branch([(409,196),(458,135),(433,124),(463,69)],9)
    d.polygon([(360,344),(394,330),(396,305),(421,310),(440,333),(484,346)],"#211820")
    for _ in range(52):
        x,y=r.randrange(238,600),r.randrange(340,367)
        d.line((x,y,x+2,y-1),"#cd8d43")

    # Thin, tapered leaves follow a shared curve. Separate sheets flex at
    # different rates, keeping the trunk and upper canopy anchored.
    sheets=[Image.new("RGBA", im.size) for _ in range(3)]
    brushes=[ImageDraw.Draw(s) for s in sheets]
    clusters=[(301,134,72,43,124),(490,127,87,53,123),(411,96,101,63,93),
              (351,108,88,45,109),(535,155,51,36,99),(447,131,59,34,55),
              (273,164,51,29,130),(372,71,65,32,73)]
    tones=[(69,38,38),(103,56,36),(148,81,38),(189,117,42),(220,154,60),(245,190,87),(255,217,132)]
    for n,(cx,cy,w,h,length) in enumerate(clusters):
        for _ in range(260):
            angle=r.random()*pi*2
            dist=.83*r.random()**.5
            x=cx+int(w*dist*cos(angle))
            y=cy+int(h*dist*sin(angle))
            size=r.randint(4,10)
            d.ellipse((x-size,y-size,x+size,y+size),tones[1 if y<cy else 0])
    for n,(cx,cy,w,h,length) in enumerate(clusters):
        for j in range(int(w*1.45)):
            u=r.uniform(-1,1)
            x=cx+u*w
            y=cy-h*(1-u*u)**.5+r.uniform(-10,h*.92)+6*sin(x/12)
            span=length*r.uniform(.45,1.28)*(.83+.19*sin(x/14))
            bend=r.uniform(16,39)
            shade=2.3-1.4*u+r.uniform(-.95,.95)+.88*sin(x/7)
            brush=brushes[(n+j//16)%3] if j%3 else d
            prev=None
            for step in range(25):
                t=step/24
                a=round(x-bend*t**.74+3*sin(t*5+u*4)*t)
                b=round(y+span*t)
                tone=max(0,min(6,round(shade+1.15-2.7*t+r.uniform(-.35,.35))))
                if prev:
                    brush.line((*prev,a,b),tones[max(0,tone-1)])
                prev=(a,b)
                dx=r.randint(1,6) if step%2 else r.randint(-3,1)
                dy=r.randint(6,13)
                brush.polygon([(a,b),(a-dx//2-2,b+dy//2),(a-dx-1,b+dy),(a-dx//2+1,b+dy//2)],tones[tone])
    # Longer individual boughs hang free below the dense part of the crown.
    for x,y,span in [(280,174,131),(301,186,94),(341,147,129),(467,163,101),(511,170,119),(552,165,122)]:
        for q in range(3):
            brush=brushes[q%3]
            a=x+r.randint(-10,10)
            end=span-14*q+r.randint(-10,10)
            for j in range(0,end,4):
                t=j/end
                u=a-int(21*t+6*sin(3*t))
                v=y+j
                offset=3 if j%8 else -2
                tint=tones[r.choice([2,3,3,4])]
                brush.line((u,v,u-1,v+5),tones[2])
                brush.polygon([(u,v),(u-offset-1,v+4),(u-offset-2,v+10),(u-offset+1,v+5)],tint)
    return sheets


def render(current):
    weather=conditions(current["weather_code"])
    day=bool(current["is_day"])
    wind=min(4,int(current["wind_speed_10m"]/6))
    speed=10-wind
    temp=round(current["temperature_2m"])
    out=[f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="410" viewBox="0 0 1000 410" font-family="Consolas,monospace" fill="#ede5ea">
<title>Nguyen Phuc Binh · Hanoi · {weather} · {temp}°C</title>
<defs><linearGradient id="fade"><stop stop-color="#10111b"/><stop offset=".35" stop-color="#10111b" stop-opacity=".94"/><stop offset="1" stop-color="#10111b" stop-opacity="0"/></linearGradient></defs>
<style>
@media(prefers-reduced-motion:reduce){{.moving{{display:none}}}}
@media(prefers-reduced-motion:no-preference){{.still{{display:none}}}}
</style><rect width="1000" height="410" fill="#10111b"/>"""]
    im=landscape(day,weather)
    sheets=willow(im)
    out.append(layer(im))
    # Discrete animation avoids repainting on every display refresh.
    def motion(kind, values):
        return (f'<animateTransform attributeName="transform" type="{kind}" '
                f'calcMode="discrete" dur="{speed}s" repeatCount="indefinite" '
                f'values="{";".join(values)}"/>')

    for i,sheet in enumerate(sheets):
        out.append(f'<defs><g id="crown{i}">{layer(sheet)}</g></defs>')
        out.append(f'<use class="still" xlink:href="#crown{i}"/>')
        values=[]
        for j in range(50):
            phase=j*pi/25-i*.55
            tilt=(1.2+wind*.38)*(1+sin(phase)+.25*cos(phase*2))
            values.append(f'{-tilt:.2f}')
        out.append(f'<g class="moving" transform="translate(0 70)"><g>{motion("skewX",values)}'
                   f'<use y="-70" xlink:href="#crown{i}"/></g></g>')
    r=Random(6)
    for k in range(2):
        petals=''.join(f'M{r.randrange(655,1000)} {r.randrange(124,223)}l-6 3 2 2z' for _ in range(8))
        values=[]
        for j in range(50):
            t=((j+k*25)%50)/50
            values.append(f'{-round(96*t+12*sin(2*pi*t))} {round(133*t)}')
        out.append(f'<g class="moving">{motion("translate",values)}<path fill="#ffc76e" d="{petals}"/></g>')
    if weather in ("Rain","Storm","Snow"):
        drops=''.join(f'M{r.randrange(490,1040)} {r.randrange(-60,410)}l-2 {3 if weather=="Snow" else 10}' for _ in range(130 if weather=="Rain" else 190))
        values=[f'{-j} {5*j}' for j in range(12)] * 8
        out.append(f'<g class="moving">{motion("translate",values)}<path d="{drops}" stroke="#c2dbed" opacity=".44"/></g>')
    out.append(f"""<rect x="400" width="238" height="410" fill="url(#fade)"/>
<text x="42" y="51" fill="#e6a3b9" font-size="17">~/luciousng</text>
<text x="40" y="112" font-size="44" font-weight="bold">Nguyen Phuc Binh</text>
<text x="42" y="150" fill="#efadc2" font-size="22">AI Student &amp; Researcher</text>
<text x="42" y="197" font-size="18">UET · Vietnam National University</text>
<g fill="#c0b6c6" font-size="17">
<text x="42" y="226">Data Science and Knowledge Technology</text>
<text x="42" y="250">Laboratory</text></g>
<text x="42" y="293" font-size="18">Computer Vision · Edge AI · MLOps</text>
<text x="42" y="319" font-size="18">Model Optimization</text>
<text x="42" y="368" fill="#f2c69e" font-size="17">★ Valedictorian · A01 Entrance Exam</text>
<text x="973" y="391" text-anchor="end" font-size="16" fill="#ffda98">Hanoi · {weather} · {temp}°C</text>
</svg>""")
    return "\n".join(out)+"\n"


if __name__ == "__main__":
    with urlopen(URL, timeout=25) as response:
        state = json.load(response)["current"]
    print(state)
    OUTPUT.write_text(render(state),encoding="utf8",newline="\n")
