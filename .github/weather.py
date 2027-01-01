"""Render a windblown golden willow using current Hanoi conditions."""
import base64
import io
import json
from math import sin, cos, pi
from PIL import Image, ImageDraw
from scenery import glow
from atmosphere import mix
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
        tile = tile.convert("RGB").quantize(colors=256)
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
    # A dark bank with tufts of grass and reflected amber light.
    for x in range(600):
        y=int(332+((x-413)/59)**2+3*sin(x/39)+r.random()*2)
        d.line((x,y,x,410),"#10121c")
        for j in range(3):
            v=y+r.randrange(19)
            d.line((x,v,x-r.randrange(6),v-r.randrange(2,10)),r.choice(["#22202d","#342537","#54363c"]))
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

    # Light the bark from the left, leaving the middle of the fork open.
    d.polygon([(389,266),(396,294),(415,329),(437,342),(402,335),(377,344),
               (402,324),(390,294)],"#492333")
    d.polygon([(382,342),(399,329),(399,315),(405,326),(403,331)],"#955033")
    d.polygon([(384,252),(390,262),(387,279),(396,303),(386,287)],"#5e2d35")
    d.line([(406,273),(405,284),(415,312),(414,299)],"#41202c",2)
    d.line([(390,246),(389,266),(386,274),(391,291)],"#914431",2)
    # Draw the foliage at double resolution so even a fine willow blade has
    # a curved, shaded edge. Only the finished layers are animated.
    scale=3
    size=(im.width*scale,im.height*scale)
    sheets=[Image.new("RGBA",size) for _ in range(4)]
    brushes=[ImageDraw.Draw(s) for s in sheets]
    tones=["#391f35","#58263a","#84313b","#ac4433","#d36630","#e68a32",
           "#f8a93b","#ffca55","#ffdf83","#fff0b4"]
    def ink(index):
        return tones[max(0,min(len(tones)-1,index))]

    def leaf(brush,x,y,dx,dy,width,shade,side):
        # Two curved halves meet at the midrib. Their tips narrow to one point.
        left,vein,right=[],[],[]
        for k in range(8):
            t=k/7
            arc=sin(pi*t)
            u=x+dx*t+side*arc*1.65
            v=y+dy*t
            w=width*arc*(1.22-.5*t)
            left.append(((u-w)*scale,v*scale))
            right.append(((u+w)*scale,v*scale))
            vein.append(((u+.12*w)*scale,v*scale))
        brush.polygon(left+right[::-1],ink(shade))
        brush.polygon(left+vein[::-1],ink(shade+1))
        if width>1.8 and shade>3:
            brush.line(vein[:6],ink(shade+2),1)

    def frond(brush,x,y,length,dx,shade,width):
        count=max(7,round(length/r.uniform(4.6,6)))
        phase=r.random()*6.28
        last=(x*scale,y*scale)
        for j in range(count):
            t=j/count
            u=x+dx*(1-(1-t)**2.8)-11*t*t+4*t*sin(phase+5*t)
            v=y+length*(t-.095*sin(t*pi))
            brush.line((last,(u*scale,v*scale)),ink(shade-2),2)
            last=(u*scale,v*scale)
            side=1 if j%2 else -1
            length_factor=width*(1-.35*t)
            blade=length_factor*r.uniform(11,19)
            lean=(dx*.22*(1-t)**2-3+side*r.uniform(4,8))*length_factor
            gradient=round(1.05*sin(phase+t*5)-1.5*t+r.uniform(-.58,.58))
            leaf(brush,u,v,lean,blade,r.uniform(1.6,2.5)*length_factor,shade+gradient,side)

    # Lobes overlap like curtains. The lower sprays are sparse so the lake
    # shows through, with a low bough framing each side of the bench.
    lobes=[(326,104,74,48,104),(474,94,84,48,110),(404,76,91,43,87),
           (539,133,58,45,131),(294,136,48,39,119),(363,109,55,44,89),
           (465,122,51,41,76),(393,65,51,36,66)]
    for n,(cx,cy,w,h,span) in enumerate(lobes):
        for k in range(w):
            z=r.uniform(-1,1)
            x=cx+z*w
            y=cy-h*(1-z*z)**.5+5*sin(x*.13)+r.uniform(-6,h*.75)
            dx=21*z+r.uniform(-22,7)
            value=round(4.35-1.2*z+.84*sin(x*.16)+r.uniform(-1,1))
            depth=0 if k<w*.48 else 1+n%2
            if depth==0:
                value-=2
            frond(brushes[depth],x,y,span*r.uniform(.58,1.2),dx,value,r.uniform(.89,1.26))
    # Loose strands catch the rim light at the edges of the canopy.
    # Short, darker sprays fill the interior without hiding the loose tips.
    seed=r.getstate()
    for cx,cy,w,h,span in lobes:
        for _ in range(w//5):
            x=cx+r.uniform(-.86,.86)*w
            y=cy+r.uniform(-.35,.47)*h
            frond(brushes[0],x,y,span*r.uniform(.61,1.06),r.uniform(-19,8),
                  r.choice([2,3,4]),1.13)
    r.setstate(seed)
    for x,y,h,lean in [(267,146,107,-23),(293,140,159,-18),(311,135,128,-9),
                       (337,151,112,-8),(366,135,85,-14),(465,144,80,12),
                       (491,146,128,12),(526,150,149,8),(554,154,97,8),(572,142,153,16)]:
        for j in range(4):
            frond(brushes[1+j%3],x+r.uniform(-6,6),y,h-13*j,lean+r.uniform(-7,7),
                  r.choice([4,5,6,7]),r.uniform(.74,1.08))
    for i in range(58):
        x=r.uniform(282,553)
        y=66+abs(x-410)*.55+r.uniform(-22,38)
        frond(brushes[3],x,y,r.uniform(35,78),r.uniform(-22,8),r.choice([4,5,6,7]),.84)
    # Narrow highlights pick out individual leaves along the windward edge.
    for x,y,h in [(253,137,86),(283,104,98),(321,77,113),(342,116,103),
                  (387,66,72),(421,91,102),(470,49,88),(506,87,127),
                  (552,118,108),(573,150,106)]:
        for j in range(3):
            frond(brushes[2],x+7*j,y+r.randrange(-9,13),h-j*14,
                  r.randint(-22,3),r.choice([5,6,7]),.88)
    sheets=[s.resize(im.size,Image.Resampling.BOX) for s in sheets]
    im.alpha_composite(sheets.pop(0))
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

    # Groups of pink and gold flowers at the edge of the path.
    for x0 in (231,266,377,475,543,579):
        for _ in range(8):
            x=x0+r.randint(-18,18)
            y=r.randint(336,362)
            d.line((x+3,y+12,x,y),"#58603f",2)
            d.polygon([(x+1,y+9),(x-6,y+4),(x-4,y+9)],"#71734a")
            c=r.choice(["#d2686d","#ed9978","#bc535d","#ea9052"])
            d.rectangle((x-2,y-1,x+2,y+1),c)
            d.rectangle((x-1,y-2,x+1,y+2),c)
            d.point((x,y),"#ffe298")
    for _ in range(46):
        x=r.randint(205,578)
        y=r.randint(345,371)
        color=r.choice(["#915038","#d4854e","#f4b370","#b45f66"])
        d.line((x,y,x-3,y-7),"#514136")
        d.rectangle((x-4,y-9,x-2,y-7),color)


def loop(kind, seconds, sample, hz=12):
    """Only subdivide the 24 Hz scene clock. Slow visitors need fewer frames."""
    count=seconds*hz
    values=";".join(sample(j/count) for j in range(count))
    tag="animate" if kind=="opacity" else "animateTransform"
    attr='attributeName="opacity"' if kind=="opacity" else f'attributeName="transform" type="{kind}"'
    return f'<{tag} {attr} calcMode="discrete" dur="{seconds}s" repeatCount="indefinite" values="{values}"/>'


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
<defs><linearGradient id="fade"><stop stop-color="#10111b"/><stop offset=".35" stop-color="#10111b" stop-opacity=".94"/><stop offset="1" stop-color="#10111b" stop-opacity="0"/></linearGradient></defs>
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
    out.append(f"""<rect x="400" width="175" height="410" fill="url(#fade)"/>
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
