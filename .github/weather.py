"""Render a windblown golden willow using current Hanoi conditions."""
import base64
import io
import json
from math import sin, cos, pi, exp
from PIL import Image, ImageDraw
from scenery import glow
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
    # Keep the foliage seed independent of ground detail.
    r.seed(80)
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

    # Light the bark from the left, leaving the middle of the fork open.
    d.polygon([(389,266),(396,294),(415,329),(437,342),(402,335),(377,344),
               (402,324),(390,294)],"#492333")
    d.polygon([(382,342),(399,329),(399,315),(405,326),(403,331)],"#955033")
    d.polygon([(384,252),(390,262),(387,279),(396,303),(386,287)],"#5e2d35")
    d.line([(406,273),(405,284),(415,312),(414,299)],"#41202c",2)
    d.line([(390,246),(389,266),(386,274),(391,291)],"#914431",2)
    r.seed(133)
    # A canopy is built from shaded clusters, then separate hanging shoots.
    # Draw at 2x to retain the slim highlights as the tree sways.
    size=(im.width*2,im.height*2)
    sheets=[Image.new("RGBA",size) for _ in range(4)]
    brushes=[ImageDraw.Draw(s) for s in sheets]
    palette=["#361f37","#582337","#792f3a","#994339","#bd5c39",
             "#d87b38","#eca33e","#ffc652","#ffda78","#ffeab0"]
    def ink(v):
        return palette[max(0,min(9,round(v)))]

    def blade(draw,x,y,dx,dy,w,color):
        # One long, tapered lance with a curved spine.
        d=1 if dx>0 else -1
        x,y,dx,dy,w=x*2,y*2,dx*2,dy*2,w*2
        mid=x+dx*.62+d*1.2
        draw.polygon([(x,y),(mid-w,y+dy*.37),(x+dx,y+dy),
                      (mid+w,y+dy*.54)],ink(color))

    def shoot(draw,x,y,span,sweep,shade,thick):
        phase=r.uniform(0,6.28)
        count=max(4,round(span/r.uniform(4.6,6.8)))
        last=(x*2,y*2)
        for j in range(count):
            t=j/count
            u=x+sweep*(1-(1-t)**2.6)-12*t*t+sin(phase+t*6)*t*5
            v=y+span*t
            draw.line((last,(2*u,2*v)),ink(shade-2),2)
            last=2*u,2*v
            side=(-1 if j%2 else 1)
            scale=thick*(1-.45*t)
            dx=(side*r.uniform(3,8)-3+(.15*sweep)*(1-t))*scale
            length=r.uniform(9,17)*scale
            blade(draw,u,v,dx,length,scale*r.uniform(1.4,2.4),
                  shade+.6*sin(phase+5*t)-1.4*t+r.uniform(-.45,.45))

    # Build distinct low boughs instead of flooring the whole crown at one y.
    boughs=[(492,103,78,57,105),(350,96,72,54,110),(431,80,81,50,92),
            (546,142,51,38,113),(291,138,55,44,107),(390,76,65,46,93),
            (441,136,50,35,57),(335,139,57,37,86),(492,140,45,31,78)]
    for n,(cx,cy,w,h,drop) in enumerate(boughs):
        # Dark fringe seen between the more strongly lit sprays.
        for j in range(w//2):
            f=r.uniform(-1,1)
            shoot(brushes[0],cx+f*w,cy+r.uniform(-9,12),
                  drop*r.uniform(.45,1.03),f*14-8,r.uniform(2,4),1.2)
        # Speckled islands of leaves lit along the upper left edge.
        for j in range(58):
            f=r.uniform(-1,1)
            x=cx+f*w
            y=cy-h*(1-f*f)**.5+r.uniform(1,h*1.25)
            radius=r.uniform(9,23)
            brush=brushes[0 if j<26 else 1+n%2]
            shade=4.7-1.1*f-1.75*(y-cy)/h+sin(x*.10)*.8+r.uniform(-1,.6)
            for k in range(62):
                a=r.random()*2*pi
                dist=r.random()**.5
                s=cos(a)*dist
                t=sin(a)*dist
                u=x+s*radius
                v=y+t*radius*.74
                val=shade-t*1.45-.8*s+r.uniform(-.7,.65)
                blade(brush,u,v,r.uniform(-7,3),r.uniform(4,9),r.uniform(2,5),val)
        for j in range(w//3):
            f=r.uniform(-1,1)
            x=cx+f*w
            y=cy+r.uniform(-h*.37,9)
            shoot(brushes[1+n%2],x,y,drop*r.uniform(.34,1),-12+10*f,
                  4.9-f+sin(x*.12)+r.uniform(-1,.8),r.uniform(.8,1.1))
    # Separated trailing tips with clear sky between adjacent strands.
    for x,y,span,dx in [(259,144,94,-13),(284,155,135,-16),(315,156,111,-6),
                       (338,143,143,-9),(365,130,87,-4),(404,109,86,8),
                       (467,135,73,5),(495,129,139,12),(540,147,112,7),(563,142,148,16)]:
        for j in range(5):
            shoot(brushes[1+j%3],x+r.uniform(-7,7),y,span-15*j,
                  dx+r.uniform(-6,6),r.uniform(4.6,7.3),r.uniform(.75,1.05))
    for _ in range(52):
        x=r.uniform(260,574)
        y=74+abs(x-412)*.39+r.uniform(-14,27)
        shoot(brushes[3],x,y,r.uniform(38,86),r.uniform(-19,9),r.uniform(5,7.8),.82)
    sheets=[s.resize(im.size,Image.Resampling.BOX) for s in sheets]
    im.alpha_composite(sheets.pop(0))
    tones=palette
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
    return sheets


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
    if not sky.wet and sky.weather!="Fog":
        flight=loop("translate",27,lambda t:f"{int(440+1000*(t-.3))} {int(172-350*(t-.3))}" if .3<t<.6 else "0 0",24)
        light=loop("opacity",27,lambda t:fade((t-.3)/.3))
        flap=loop("scale",1,lambda t:f"1 {cos(2*pi*t):.2f}")
        parts.append(f"""<g class="moving" fill="none" stroke="#211829" stroke-width="2.4">{flight}{light}
<path d="M-11 -5Q-3 -7 0 0Q4 -7 11 -5M19 -13q7 -2 9 3q2 -5 8 -4M-35 8q6 -2 8 3q2 -5 7 -4">{flap}</path>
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
    sheets=willow(im)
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

    for i,sheet in enumerate(sheets):
        out.append(f'<defs><g id="crown{i}">{layer(sheet)}</g></defs>')
        out.append(f'<use class="still" xlink:href="#crown{i}"/>')
        values=[]
        for j in range(frames):
            phase=j*2*pi/frames-i*.82
            tilt=(1.45+i*.41+wind*.38)*(1+sin(phase)+.23*sin(phase*2+.6)+.09*cos(phase*3))
            values.append(f'{-tilt:.3f}')
        out.append(f'<g class="moving" transform="translate(0 78)"><g>{motion("skewX",values,speed)}'
                   f'<use y="-78" xlink:href="#crown{i}"/></g></g>')
    r=Random(6)
    for k in range(3):
        # A rotating spray has a local pivot; it never rotates around the origin.
        x,y=[(742,176),(949,160),(848,121)][k]
        petals=''.join(f'M{r.randrange(-21,21)} {r.randrange(-18,18)}q-5 -3 -11 5q7 2 11 -5' for _ in range(3))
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
        out.append(f'<g class="moving" transform="translate({x} {y})"><g><animate attributeName="opacity" calcMode="discrete" dur="{speed}s" values="{";".join(alpha)}" repeatCount="indefinite"/>{motion("translate",values,speed)}<g>{motion("rotate",roll,speed)}<path fill="{color}" d="{petals}"/></g></g></g>')
    # Two little silk lights under the boughs, swinging on a shared clock.
    for index,(x,y) in enumerate([(888,170),(923,149)]):
        angles=[f'{4+(4+wind)*sin(2*pi*j/frames-index*.83):.2f}' for j in range(frames)]
        out.append(f'<g transform="translate({x} {y})"><g class="moving">{motion("rotate",angles,speed)}')
        if not sky.day:
            out.append('<circle cx="0" cy="69" r="33" fill="url(#lamp)" opacity=".65"/>')
        out.append("""<path stroke="#733a2a" stroke-width="1.5" d="M0 0v62"/>
<path fill="#532838" d="M-7 55H7v26H-7Z"/>
<ellipse cy="68" rx="11" ry="11" fill="#f07952" stroke="#ffbf6c"/>
<ellipse cy="68" rx="6" ry="11" fill="#ffb959"/>
<path stroke="#ffe69c" d="M0 58v20M-6 56H6M-6 80H6M0 81v5"/>
<path fill="#ef7040" d="M0 84l-3 12h6Z"/></g></g>""")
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
