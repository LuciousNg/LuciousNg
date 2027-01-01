"""Render a windblown golden willow using current Hanoi conditions."""
import base64
import io
import json
from math import sin, cos, pi, exp
from PIL import Image, ImageDraw
from scenery import glow
from willow import canopy
from atmosphere import mix, loop, airborne
from random import Random
from urllib.request import urlopen

URL = ("https://api.open-meteo.com/v1/forecast?latitude=21.0285&longitude=105.8542"
       "&current=weather_code,is_day,wind_speed_10m,temperature_2m&timezone=Asia%2FBangkok")


def layer(im):
    """Pack static details once. The browser only animates whole layers."""
    x,y,right,bottom = im.getbbox()
    buf = io.BytesIO()
    tile = im.crop((x,y,right,bottom))
    if tile.getextrema()[3] == (255,255):
        tile = tile.convert("RGB")
    else:
        tile = tile.quantize(colors=128)
    tile.save(buf, format="PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode("ascii")
    return (f'<image x="{x+400}" y="{y}" width="{right-x}" height="{bottom-y}" '
            f'xlink:href="data:image/png;base64,{data}"/>')


def landscape(sky):
    r=Random(12)
    top,low,day=sky.top,sky.low,sky.day
    im=Image.new("RGBA",(600,410))
    d=ImageDraw.Draw(im)
    sky.sky(im,282,(164,99,25))
    sky.mountains(im,282,48)
    foothills(im,sky)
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
    # Lakeside houses seen through the distant haze.
    for x in range(0,600,11):
        y=r.randint(257,277)
        d.rectangle((x,y,x+10,281),"#30293f" if not day else "#4e4e60")
        for j in range(y+2,280,5):
            for a in (x+1,x+6):
                if r.random()<.3:
                    d.rectangle((a,j,a+2,j+1),r.choice(["#f7c882","#ca8379","#926072"]))
    turtle_tower(im,day)
    sky.haze(im,282)
    return im


def turtle_tower(im, day):
    """Three illuminated terraces and broken reflections on Hoan Kiem Lake."""
    d=ImageDraw.Draw(im)
    r=Random(71)
    x=169
    glow(im,x,249,93,"#ff9964",.5 if not day else .21)
    d.ellipse((x-66,281,x+66,293),"#17192a")
    for _ in range(50):
        a=r.randint(x-58,x+58)
        y=r.randint(280,286)
        d.ellipse((a-5,y-6,a+4,y+2),r.choice(["#272233","#4d3232","#312939"]))
    for y,w,h,n in [(258,37,25,5),(238,30,18,3),(221,18,15,3)]:
        d.rectangle((x-w,y,x+w,y+h),"#b87456")
        d.rectangle((x-w,y,x+w-6,y+h),"#eeb46f")
        d.rectangle((x-w,y+1,x+w,y+4),"#94504a")
        for k in range(n):
            a=x-w+int((2*w-5)*(k+.5)/n)
            radius=4 if h>=18 else 2
            d.ellipse((a-radius,y+6,a+radius,y+6+2*radius),"#4c2d3e")
            d.rectangle((a-radius,y+7+radius,a+radius,y+h),"#4c2d3e")
            d.line((a-radius-2,y+6,a-radius-2,y+h),"#ffe6a1")
        d.rectangle((x-w-3,y-2,x+w+3,y),"#74404a")
        d.line((x-w-2,y-2,x+w+2,y-2),"#ffe4a2")
        for u in range(-w,w,5):
            d.rectangle((x+u,y-5,x+u+2,y-4),"#e2a465")
    for side in (-1,1):
        d.polygon([(x,204),(x+7*side,210),(x+22*side,216),(x+26*side,211),
                   (x+22*side,220),(x,220)],"#673847")
        d.line([(x,204),(x+7*side,210),(x+22*side,216),(x+26*side,211)],"#ffd486",2)
    d.rectangle((x-1,198,x+1,205),"#ffda8c")
    # The island's stone steps and lanterns break up its reflection.
    for j in range(4):
        d.line((x-18-j*2,283+j*2,x+18+j*2,283+j*2),"#996049")
    for offset in (-48,-34,32,47):
        a=x+offset
        d.line((a,278,a,286),"#49303b",2)
        if not day:
            glow(im,a,277,10,"#ff9a54",.67)
        d.rectangle((a-1,275,a+1,278),"#ffcb79")
    for _ in range(160):
        y=r.randrange(293,366)
        a=x+r.randrange(-36,36)
        shade=mix((255,186,95),(47,34,60),min(1,(y-293)/79+r.uniform(-.18,.38)))
        d.line((a,y,a+r.randint(2,14),y),shade)


def willow(im):
    r=Random(104)
    d=ImageDraw.Draw(im)
    # Stepped shoreline with pools of warm light on slate paving stones.
    ground=Random(48)
    for x in range(600):
        y=int(331+((x-410)/56)**2+3*sin(x/35)+2*sin(x/13))
        d.line((x,y,x,410),"#10111b")
        for row in range(4):
            v=y+row*5
            color=["#504353","#403445","#2a2739","#231e30"][row]
            d.line((x,v,x,v+4),color)
        for i in range(2):
            a=y+ground.randrange(6)
            d.line((x,a,x-ground.randrange(5),a-ground.randrange(1,7)),
                   ground.choice(["#6c6044","#45412f","#a27149","#34363c"]))
    for j in range(5):
        y=344+j*6
        a=200+j%2*16
        while a<600:
            w=ground.randrange(17,41)
            if a>240 or j>=2:
                c=mix((43,34,48),(172,101,61),.68*exp(-((a-275)/76)**2))
                c=mix(c,(16,17,27),.15*j)
                d.polygon([(a,y),(a+w-3,y),(a+w,y+4),(a-3,y+4)],c)
                d.line((a+3,y,a+w-5,y),mix(c,(201,140,96),ground.random()*.27))
            a+=w+2
    for _ in range(86):
        x=ground.randrange(166,282)
        y=ground.randrange(343,381)
        if y>339+(276-x)*.26:
            w=ground.randint(3,13)
            d.polygon([(x-w,y),(x,y-5),(x+w,y-3),(x+w+3,y+2),(x-w,y+2)],"#211d30")
            d.line((x-w,y,x,y-5),"#564054")
    tones=["#392438","#462131","#863e39","#ba6234","#eb9743","#ffd578"]
    # Amber leaves on the footpath.
    for _ in range(84):
        x=r.randint(216,595)
        y=r.randint(346,372)
        d.polygon([(x,y),(x+4,y-2),(x+7,y-1),(x+2,y+1)],r.choice(tones[2:6]))
    # Warm lights in the grass contrast with the blue shadows.
    for _ in range(20):
        x,y=r.randrange(248,594),r.randrange(276,363)
        glow(im,x,y,r.randint(5,11),"#ffb74c",.45)
        d.rectangle((x,y,x+1,y+1),"#ffe995")


def lakeside(im,sky):
    """A bench, a cast iron lamp and a small patch of wildflowers."""
    d=ImageDraw.Draw(im)
    r=Random(328)
    for x in (302,360):
        d.rectangle((x,319,x+3,349),"#161323")
        d.rectangle((x-3,345,x+5,348),"#171421")
        d.line((x,321,x,339),"#cc8052")
    for y in (318,324,333):
        d.rectangle((296,y,369,y+4),"#5e3233")
        d.line((296,y,369,y),"#d18c55")
        d.point((301,y+1),"#ffe39c")
        d.point((361,y+1),"#ffe39c")
    x=275
    d.rectangle((x-2,254,x+2,348),"#171728")
    d.line((x-2,258,x-2,344),"#97563e")
    for y,w in ((346,7),(340,5),(321,3),(261,5),(256,7)):
        d.rectangle((x-w,y-2,x+w,y+2),"#1f1722")
    d.polygon([(x-8,256),(x-12,234),(x+12,234),(x+8,256)],"#271e2b")
    d.polygon([(x-5,253),(x-9,237),(x+9,237),(x+5,253)],"#ffcf83" if not sky.day else "#b2927f")
    d.line((x,235,x,256),"#3f2631",2)
    d.polygon([(x-15,235),(x,223),(x+15,235)],"#271c27")
    d.line((x,221,x,226),"#241829",3)

    # Shade the transition from the trunk into the garden.
    for x0 in [410,447,487,525]:
        for _ in range(45):
            x=x0+r.randrange(-25,25)
            y=340+r.randrange(-4,10)
            tint=r.choice(["#24192b","#3c2931","#713632","#88432e"])
            d.ellipse((x-5,y-3,x+4,y+2),tint)
            d.line((x-1,y-1,x-5,y-5),r.choice(["#a95b31","#d48532","#ffe588"]))
    # Rose-coloured lakeside flower beds leave a path open to the bench.
    for x0,y0,w in [(204,365,32),(262,366,26),(422,365,35),(502,359,54),(580,352,38)]:
        for _ in range(w*3):
            x=x0+r.randint(-w,w)
            y=y0-int(9*(1-((x-x0)/w)**2))+r.randrange(-6,8)
            if y>370:
                continue
            c=r.choice(["#263437","#253037","#39413b","#38433b","#544536"])
            d.ellipse((x-4,y-2,x+4,y+4),c)
            d.polygon([(x,y+2),(x-4,y-4),(x+1,y)],"#626035")
        for _ in range(w):
            x=x0+r.randint(-w,w)
            y=y0-int(10*(1-((x-x0)/w)**2))+r.randrange(-8,4)
            c=r.choice(["#d3687e","#ed9978","#aa435e","#ad5863","#f1ab71"])
            d.line((x,y,x+1,y+4),"#646536")
            d.line((x-2,y,x+2,y),c,2)
            d.line((x,y-2,x,y+1),c,2)
            d.point((x,y),"#ffe197")


def swallows(sky):
    """Independent wing beats, glides and banking behind the crown."""
    if sky.wet or sky.weather == "Fog":
        return ""
    def route(t):
        u = min(1,t*2)
        return f"{449+296*u:.1f} {136-85*u-19*sin(pi*u)+6*sin(3*pi*u):.1f}"

    travel = loop("translate",20,route,24)
    fade = loop("opacity",20,lambda t:f"{max(0,min(1,t*16,(.5-t)*16)):.2f}",12)
    parts = [f'<g class="moving" fill="#211932">{travel}{fade}']
    for i,(x,y,size) in enumerate([(0,0,1),(-22,13,.75),(-42,19,.58),(-26,-9,.62),(-56,1,.48)]):
        drift = loop("translate",5+i%3,lambda t:f"{x+3*sin(2*pi*t+i):.1f} {y+4*sin(4*pi*t+i):.1f}")
        # Only the wing joints move. Keep the head, back and forked tail level.
        poses = []
        for j in range(36):
            u = (j+7*i)%36
            a = sin(u*pi/6) if u<24 else .2
            tip = round(8*a-2)
            elbow = round(3*a-2)
            poses.append(f"M-2 0L-5 {elbow}L-10 {tip}L-5 {elbow-2}L0 -1L5 {elbow-2}L10 {tip}L5 {elbow}L2 0Z")
        parts.append(f"""<g>{drift}<g transform="scale({size}) rotate(-10)">
<path d="M-5 -1L-2 0L1 -2H3L5 0H3L1 2H-2L-6 3L-3 1Z"/>
<path d="{poses[0]}"><animate attributeName="d" calcMode="discrete" dur="{(36+i)/24}s"
 values="{";".join(poses)}" repeatCount="indefinite"/></path></g></g>""")
    return "".join(parts)+"</g>"


def foothills(im,sky):
    """Pine silhouettes above a winding line of distant lights."""
    r = Random(901)
    d = ImageDraw.Draw(im)
    for layer in range(2):
        base = (44,46,72) if sky.day else (36,27,53)
        tone = mix(base,sky.low,.25 if not layer else .09)
        for x in range(265):
            y = round(206+29*layer+13*sin(x*.033+layer*3)+5*sin(x*.082)+r.uniform(-1,1))
            d.line((x,y,x,276),tone)
            if r.random()<.38:
                h = r.randrange(3,14)
                d.polygon([(x-2,y+1),(x,y-h),(x+2,y+1)],tone)
            if not layer and 60<x<190 and x%10==0:
                v = y+6
                if not sky.day:
                    glow(im,x,v,7,"#f0976a",.48)
                d.line((x,v,x+1,v),"#ffd89c")
    # Ribbons of haze soften the valley between silhouettes.
    for _ in range(38):
        x,y = r.randrange(55,195),r.randrange(171,208)
        for j in range(r.randrange(10,58)):
            c = im.getpixel((x+j,y))
            d.point((x+j,y),mix(c[:3],sky.low,.13*sin(j*.06)**2))


def visitors(sky):
    def fade(t):
        return f"{max(0,min(1,7*t,7*(1-t))):.2f}"

    # Stationary features remain visible with reduced motion.
    parts=["""<g transform="translate(739 333)">
<path fill="#12121f" stroke="#c77c51" stroke-width=".8" d="M-8 0Q-9 -6 -5 -15L-9 -20V-26L-3 -23H3L8 -27V-19L5 -15Q11 -8 10 0Z"/>
<path fill="#f0a15c" d="M-6 -13h12v2H-6Z"/>"""]
    eyes=loop("opacity",9,lambda t:"0" if .75<t<.77 or .89<t<.91 else "1")
    angle=loop("rotate",8,lambda t:f"{int(18*sin(12*pi*t)*sin(3*pi*t)) if t>2/3 else 0} 7 -2")
    parts.append(f"""<g class="moving">{eyes}<path fill="#ffe19e" d="M-5 -20h3v2h-3ZM2 -20h3v2H2Z"/></g>
<path stroke="#141321" stroke-width="4" stroke-linecap="round" fill="none" d="M7 -2q12 0 10 10t6 6">{angle}</path>
</g>""")
    if sky.weather!="Storm":
        route=loop("translate",32,lambda t:f"{int(436+365*t)} {int(319+2*sin(24*pi*t))}")
        light=loop("opacity",32,lambda t:fade(t*1.75),6)
        parts.append(f"""<g class="moving">{route}{light}
<path fill="#f6ad6e" d="M-20 0h41l-7 6h-26Z"/>
<path fill="#3c2132" d="M-18 2h36l-5 6h-23Z"/>
<path stroke="#f6c381" stroke-width="1.4" d="M-12 -1v-14h15v3"/>
<rect x="-1" y="-12" width="8" height="10" rx="3" fill="#ffd188"/>
<circle cx="3" cy="-7" r="13" fill="url(#lamp)"/>
<path stroke="#ffbc78" opacity=".68" d="M-29 10h21m-14 3h12m7 0h10m-9 4h7m-4 3h9"/>
</g>""")
    for delay in (0,.1):
        scale=loop("scale",8,lambda t:f"{((t+delay)%1)*6:.2f}")
        light=loop("opacity",8,lambda t:fade(((t+delay)%1)*2.7))
        parts.append(f'<g class="moving" transform="translate(587 329)"><ellipse stroke="#ffdead" stroke-width=".65" fill="none" rx="11" ry="2">{light}{scale}</ellipse></g>')
    if not sky.day and sky.clear:
        streak=loop("translate",27,lambda t:f"{int(750-4080*(t-.4))} {int(6+1820*(t-.4))}" if .4<t<.46 else "0 0",24)
        light=loop("opacity",27,lambda t:fade((t-.4)/.06),24)
        parts.append(f'<g class="moving">{streak}{light}<path fill="#ffedba" d="M0 0l-85 39 5 -5Z"/></g>')
    if sky.day and not sky.wet:
        flutter=loop("translate",14,lambda t:f"{int(721+68*sin(2*pi*t))} {int(299+22*sin(4*pi*t))}",24)
        wings=loop("scale",1,lambda t:f"1 {cos(6*pi*t):.2f}",24)
        parts.append(f"""<g class="moving">{flutter}<g>{wings}
<path fill="#ffc64c" stroke="#613047" d="M0 0Q-14 -16 -9 -2Q-13 8 0 1Q13 8 9 -2Q14 -16 0 0Z"/>
<path stroke="#392033" stroke-width="2" d="M0 -4v8"/></g></g>""")
    if not sky.day and not sky.wet:
        drift=loop("translate",6,lambda t:f"{int(9*sin(2*pi*t))} {int(7*cos(4*pi*t))}")
        light=loop("opacity",6,lambda t:f"{.56+.43*sin(4*pi*t):.2f}")
        parts.append(f'<g class="moving">{drift}{light}<path fill="#ffe495" d="M740 282h3v3h-3ZM860 296h3v3h-3ZM923 315h3v3h-3ZM644 330h2v2h-2Z"/></g>')
    return "".join(parts)


def render(sky):
    weather,temp,wind=sky.weather,sky.temp,sky.wind
    frames=132-wind*12
    speed=frames/24  # Keep all moving layers on the same 24 Hz clock.
    out=[f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="410" viewBox="0 0 1000 410" font-family="Consolas,monospace" fill="#ede5ea">
<title>Nguyen Phuc Binh · Hanoi · {weather} · {temp}°C</title>
<defs><linearGradient id="fade"><stop stop-color="#10111b"/><stop offset=".35" stop-color="#10111b"/><stop offset=".53" stop-color="#10111b" stop-opacity=".82"/><stop offset=".83" stop-color="#10111b" stop-opacity=".12"/><stop offset="1" stop-color="#10111b" stop-opacity="0"/></linearGradient></defs>
<style>
@media(prefers-reduced-motion:reduce){{.moving{{display:none}}}}
@media(prefers-reduced-motion:no-preference){{.still{{display:none}}}}
</style><rect width="1000" height="410" fill="#10111b"/>"""]
    out.append("""<defs><radialGradient id="lamp"><stop stop-color="#ffe278" stop-opacity=".82"/><stop offset="1" stop-color="#ff892c" stop-opacity="0"/></radialGradient></defs>
""")
    im=landscape(sky)
    willow(im)
    front=Image.new("RGBA",im.size)
    lakeside(front,sky)
    if not sky.day:
        glow(im,293,340,45,"#f59946",.29)
    out.append(layer(im))
    out.append(airborne(sky,(462,12,500,173),178))
    def motion(kind, values, duration):
        return (f'<animateTransform attributeName="transform" type="{kind}" '
                f'calcMode="discrete" dur="{duration:.4f}s" repeatCount="indefinite" '
                f'values="{";".join(values)}"/>')

    # Broken lines of light move in opposite directions on the lake.
    for k in range(2):
        shimmer=Random(27+k)
        strokes=[]
        for _ in range(19):
            x=shimmer.randrange(520,636)
            y=shimmer.randrange(294,346)
            strokes.append(f'M{x} {y}h{shimmer.randint(3,15)}')
        shift=[f'{(6*sin(2*pi*j/frames+k*pi)):.2f} 0' for j in range(frames)]
        light=[f'{.3+.24*cos(4*pi*j/frames+k*pi):.2f}' for j in range(frames)]
        out.append(f'<g class="moving">{motion("translate",shift,speed)}<path d="{"".join(strokes)}" stroke="#ffe8ad"><animate attributeName="opacity" calcMode="discrete" dur="{speed}s" values="{";".join(light)}" repeatCount="indefinite"/></path></g>')

    out.append(swallows(sky))
    out.append(canopy(sky))
    out.append("""<defs><g id="fallenLeaf">
<path d="M0 -3H4V-5H7V-3H5V0H3V2H-2V4H-7V2H-5V0H-3V-2H0Z"/>
<path fill="#ffdf8e" d="M-5 2V0H-2V-2H2V-3H4V-1H1V1H-2V2Z"/>
</g></defs>""")
    r=Random(6)
    for k in range(3):
        # A rotating spray has a local pivot; it never rotates around the origin.
        x,y=[(742,176),(949,160),(848,121)][k]
        leaves=''.join(
            f'<use xlink:href="#fallenLeaf" transform="translate({r.randrange(-21,21)} {r.randrange(-18,18)}) rotate({angle}) scale({scale})"/>'
            for angle,scale in [(-25,1),(38,.72),(12,.85)])
        values=[]
        roll=[]
        alpha=[]
        for j in range(frames):
            t=((j+k*frames//3)%frames)/frames
            drift=(85+wind*12+k*8)*t+17*sin(2*pi*t)+5*sin(4*pi*t)
            values.append(f'{-drift:.2f} {(164+9*k)*t+4*sin(4*pi*t):.2f}')
            roll.append(f'{120*t+36*sin(t*4*pi+k):.2f}')
            alpha.append(f'{min(1,7*t,5*(1-t)):.2f}')
        color=("#ffd779","#ffb459","#ed8351")[k]
        out.append(f'<g class="moving" transform="translate({x} {y})"><g><animate attributeName="opacity" calcMode="discrete" dur="{speed}s" values="{";".join(alpha)}" repeatCount="indefinite"/>{motion("translate",values,speed)}<g>{motion("rotate",roll,speed)}<g fill="{color}">{leaves}</g></g></g></g>')
    out.append(layer(front))
    if not sky.day:
        out.append('<circle cx="675" cy="245" r="48" fill="url(#lamp)" opacity=".58"/>')
    out.append(visitors(sky))
    out.append(sky.rain(445,410))
    out.append(f"""<rect x="316" width="269" height="410" fill="url(#fade)"/>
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


def fetch_weather():
    with urlopen(URL,timeout=25) as response:
        return json.load(response)["current"]
