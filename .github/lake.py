"""The bench cat's two short trips across the lake, between profile sections."""
from base64 import b64encode
from io import BytesIO
from math import pi, sin, cos
from random import Random
from PIL import Image, ImageDraw

from atmosphere import loop, mix


def picture(im):
    data=BytesIO()
    im.save(data,format="PNG",optimize=True)
    src=b64encode(data.getvalue()).decode()
    return f'<image width="{im.width*2}" height="{im.height*2}" style="image-rendering:pixelated" xlink:href="data:image/png;base64,{src}"/>'


def shore(sky,home):
    """Low shore silhouettes, distant lamps, lotus leaves and reflected light."""
    r=Random(54 if home else 472)
    im=Image.new("RGB",(500,46),"#10111b")
    d=ImageDraw.Draw(im)
    base=(16,17,27)
    for j in range(25):
        d.line((0,21+j,499,21+j),mix(base,sky.low,.27*(1-j/24)**2))
    for side in (0,499):
        for x in range(194):
            u=abs(side-x)
            y=int(21-12*(1-x/194)**2-2*sin(x/14)-2*r.random())
            d.line((u,y,u,21),"#27243a")
            d.line((u,y+3,u,21),"#191728")
        for _ in range(65):
            u=abs(side-r.randint(1,174))
            c=r.choice(["#a35e66","#b96f62","#ffcf84","#65425d"])
            d.point((u,20),c)
            d.line((u,22,u,22+r.randint(0,2)),c)
        for j in range(24):
            x=abs(side-r.randrange(78))
            h=r.randint(6,19)
            d.line((x,31,x-2,31-h),"#705659")
            d.line((x-2,32-h,x-2,36-h),"#cc8551",2)
            d.polygon([(x,31),(x+4,24),(x+2,30)],"#727558")
        for _ in range(64):
            u=abs(side-r.randrange(102))
            v=r.randint(30,40)
            d.ellipse((u-5,v-1,u+5,v+1),r.choice(["#203039","#3d4e48","#263f43"]))
    for _ in range(196):
        x,y=r.randrange(498),r.randrange(23,44)
        d.line((x,y,x+r.randrange(2,11),y),mix(base,sky.low,r.uniform(.13,.43)))
    # A lantern on the landing marks the departure and return shores.
    pier = 374 if home else 80
    for post in (pier, pier+13, pier+26):
        d.rectangle((post,18,post+1,27),"#573945")
    d.rectangle((pier-3,20,pier+30,21),"#a46c60")
    d.line((pier,16,pier+26,16),"#835653")
    d.line((pier+26,20,pier+26,8,pier+19,8),"#ad7766")
    d.rectangle((pier+18,10,pier+21,14),"#c17056")
    d.line((pier+19,10,pier+19,14),"#ffda93")
    for row,width in ((24,4),(27,2),(31,5)):
        d.line((pier+18,row,pier+18+width,row),"#b17c65")
    for x,y in [(41,34),(81,31),(139,29),(384,32),(441,31),(467,34)]:
        d.ellipse((x-11,y-1,x+11,y+1),"#548675")
        for u in (-5,0,5):
            d.polygon([(x,y),(x+u-2,y-3),(x+u,y-6+abs(u)//2),(x+u+2,y-3)],"#de7d98")
        d.rectangle((x-1,y-3,x+1,y-1),"#ffda83")
    return im


def excursion(sky, home=False):
    parts=[picture(shore(sky,home)), """<defs>
<g id="kitten">
<path d="M-6 -3h-8v-4h-4v-7h4v5h4v3h4" fill="#181423" stroke="#e09765" stroke-width="1.3"/>
<path fill="#191625" stroke="#f4af74" stroke-width="1.25" d="M-9 0v-8h3v-6h-2v-12l6 4h5l6-4v12H7v6h3v8Z"/>
<path fill="#ffd27b" d="M-5 -18h3v3h-3zm9 0h3v3H4z"/>
<path fill="#ed706a" d="M-6 -10H7v3H-6Z"/><path stroke="#ffe1b4" stroke-width="2" d="M-6 -1h4M4 -1h4"/>
</g>
<g id="lily"><path d="M-34 1l7-5h49l10 5-9 5h-47Z" fill="#356258"/>
<path d="M-31 0l9-4h43l7 3H4L-4 2H-27Z" fill="#75ac80"/>
<path d="M-15 10H15M-23 14h16" stroke="#466a68" stroke-width="2"/></g>
<path id="prize" d="M-10 3Q-5 -9 10 -5Q6 5 -10 3" fill="#ffc657" stroke="#ffe395"/>
</defs>"""]
    # A few synchronized glints follow the same low frame clock as the willow.
    for i in range(2):
        r=Random(84+i)
        d="".join(f"M{r.randrange(40,950)} {r.randrange(49,78)}h{r.randrange(4,16)}" for _ in range(13))
        travel=loop("translate",5,lambda t:f"{8*cos(2*pi*t+i*pi):.1f} 0",8)
        flash=loop("opacity",5,lambda t:f"{.32+.25*sin(4*pi*t+i*pi):.2f}",8)
        parts.append(f'<g class="moving">{travel}{flash}<path stroke="#ffcd85" stroke-width="2" d="{d}"/></g>')
    if not home:
        pads=[(356,62),(452,55),(548,63),(644,55)]
        for i,(x,y) in enumerate(pads):
            parts.append(f'<use xlink:href="#lily" x="{x}" y="{y}"/>')
        def path(t):
            # Each jump covers exactly one lily pad. Rest on the floating pads.
            k=t*6
            n=int(k)
            a,b=(0,1,2,3,2,1,0)[n:n+2]
            u=min(1,max(0,(k-n-.43)/.50))
            x,y=pads[a]
            dx,dy=pads[b][0]-x,pads[b][1]-y
            return f"{x+dx*u:.1f} {y-4+dy*u-96*u*(1-u):.1f}"
        leap=loop("translate",11,path,24)
        chase=loop("translate",11,lambda t:f"{500-148*cos(2*pi*t+.53):.1f} {21+8*cos(12*pi*t):.1f}",24)
        spin=loop("rotate",3,lambda t:f"{38*sin(2*pi*t):.1f}")
        parts.append(f"""<g class="moving">{leap}<use xlink:href="#kitten"/></g>
<g class="moving">{chase}<g>{spin}<use xlink:href="#prize"/></g></g>
<use class="still" xlink:href="#kitten" x="452" y="51"/>""")
    else:
        sail=loop("translate",24,lambda t:f"{500+186*sin(2*pi*t):.1f} {54+3*cos(12*pi*t):.1f}",12)
        rock=loop("rotate",5,lambda t:f"{3*sin(2*pi*t):.2f}")
        parts.append(f"""<defs><g id="skiff">
<use xlink:href="#kitten" y="-5"/><use xlink:href="#prize" x="3" y="-32"/>
<path fill="#fff0c6" d="M-44 -10L-26 9H25L45-10 3-2Z"/>
<path fill="#e89572" d="M-44 -10L-26 9H-6ZM45 -10L25 9H-6Z"/>
<path fill="#ffc892" d="M-26 9L-7 1 25 9Z"/>
<path d="M-26 15H26M-17 20H9" stroke="#e69a6c" opacity=".65" stroke-width="2"/>
</g></defs>
<g class="moving">{sail}<g>{rock}<use xlink:href="#skiff"/></g></g>
<use class="still" xlink:href="#skiff" x="500" y="54"/>""")
    return "".join(parts)
