"""Pixel scenery shared by the lantern walk and the activity calendar."""
from lake import excursion, picture
from math import sin, cos, sqrt, pi
from atmosphere import airborne, surface, loop
from random import Random
from PIL import Image, ImageDraw, ImageColor


def blend(a,b,t):
    if isinstance(a,str):
        a=ImageColor.getrgb(a)
    if isinstance(b,str):
        b=ImageColor.getrgb(b)
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))


def glow(im,x,y,r,color,strength):
    for i in range(max(0,x-r),min(im.width,x+r+1)):
        for j in range(max(0,y-r),min(im.height,y+r+1)):
            t=max(0,1-((x-i)**2+(y-j)**2)**.5/r)
            im.putpixel((i,j),blend(im.getpixel((i,j)),color,t*t*strength))


def station(weeks,sky):
    r=Random(58)
    im=Image.new("RGB",(500,126))
    d=ImageDraw.Draw(im)
    sky.sky(im,86,(306,35,13))
    sky.mountains(im,86,67)
    for _ in range(560):
        x,y=r.randrange(500),r.randrange(87,124)
        c=blend(sky.top,sky.low,(124-y)/42*r.random())
        if sky.clear and abs(x-306)<r.randrange(6,30):
            c=r.choice(["#f4a376","#bd645f","#e2907c"])
        d.line((x,y,x+r.randrange(1,10),y),c)
    # Rooftops beyond the viaduct, kept dimmer than the data windows.
    roof_rng=Random(92)
    for x in range(0,500,6):
        y=roof_rng.randint(60,78)
        d.rectangle((x,y,x+5,83),"#39273f")
        d.line((x,y,x+4,y),"#704158")
        if x%18==0:
            d.line((x+2,y,x+2,y-6),"#382338")
    # Towers share their x coordinates with the corresponding weeks.
    for week,count in weeks.items():
        x=round(24.5+week*8.5)
        roof=72-count*4
        d.rectangle((x,roof,x+7,86),"#20182c")
        d.rectangle((x+1,roof-2,x+5,roof),"#20182c")
        d.line((x+7,roof,x+7,86),"#39243b")
        if count>3:
            d.line((x+2,roof-2,x+2,roof-6),"#302039")
            d.point((x+2,roof-6),"#ffb58d")
        for floor in range(count):
            y=roof+2+floor*4
            for u in (1,4):
                d.rectangle((x+u,y,x+u+1,y+1),r.choice(["#f99672","#ffde9f","#eb907b"]))
            j=r.randrange(87,106)
            d.line((x+1,j,x+5,j),"#cb746e")
    sky.haze(im,86)
    # Stone viaduct. Reflections remain visible through its arches.
    for x in range(500):
        u=x%42-21
        bottom=112 if abs(u)>18 else 115-round(sqrt(324-u*u))
        d.line((x,89,x,bottom),"#141423")
        d.line((x,bottom-1,x,bottom),"#492a3e")
        if x%42 in (0,1,2):
            d.line((x,95,x,115),"#2b2033")
    for x in range(0,500,42):
        d.rectangle((x-4,113,x+4,115),"#161321")
        d.line((x,74,x,89),"#181628")
        glow(im,x,75,8,"#ffab70",.22 if sky.day else .8)
        d.rectangle((x-1,74,x+1,76),"#ffe5a4")
    for y,color in [(88,"#986270"),(90,"#493044"),(94,"#322437")]:
        d.line((0,y,500,y),color)
    for x in range(0,500,42):
        for j in range(6):
            d.line((x-2,97+j*3,x+2,97+j*3),"#41263a")
        for u in range(6,35,4):
            y=115-round(sqrt(324-(u-21)**2))
            d.line((x+u,y-2,x+u,y-4),"#63344a")
        d.rectangle((x-4,94,x+4,95),"#744155")
    for x in range(0,500,7):
        d.line((x,85,x,88),"#231e30")
    d.line((0,85,499,85),"#302339")
    for side in [0,499]:
        for i in range(11):
            x=abs(side-r.randrange(43))
            base=125
            h=int(18+67*(1-abs(side-x)/49)*r.uniform(.55,1))
            for j in range(h):
                w=int(j*.16*r.uniform(.45,1.2))
                d.line((x-w,base-h+j,x+w,base-h+j),"#11121e")
    # A small tiled platform shelter sits just behind the rails.
    for x in (104,119,136):
        d.rectangle((x,73,x+1,84),"#352437")
        d.line((x,78,x+4,74),"#90605e")
    d.polygon([(98,73),(106,68),(135,68),(144,73)],"#473246")
    d.line((99,72,106,67,135,67,143,72),"#cb8972")
    for x in range(106,136,4):
        d.line((x,69,x-3,72),"#74505a")
    d.line((98,74,144,74),"#e7ad7f")
    d.rectangle((107,79,115,80),"#bd8268")
    for x in (111,129):
        d.line((x,74,x,76),"#614559")
        d.rectangle((x-1,76,x+1,77),"#ffe0a3")
    # Stepped stones and reeds break up the near bank.
    for _ in range(115):
        x=r.randrange(500)
        y=int(122-7*cos(x/37))+r.randrange(-2,3)
        d.line((x,y,x+r.randrange(1,5),y),"#534052")
        if x%5==0:
            d.line((x,y,x-2,y-r.randrange(3,8)),"#655052")
    for x in range(500):
        d.line((x,int(123-7*cos(x/37)+r.uniform(-2,1)),x,125),"#10111b")
    return picture(im)


ITEMS=[
    ("Python","#ffba56","...11111... ..1.11111.. ..1111111.. .....1111.. 11111111122 11111111.22 11.22222222 ..2222..... ..2222222.. ..22222.2.. ...22222..."),
    ("C++","#de92db","..1111....... .11..11...... 11........... 11.....2...2. 11....222.222 11.....2...2. 11........... .11..11...... ..1111......."),
    ("Java","#fb827d",".....1..... ....1...... .....11.... ....11..... ...1....... ........... 22222222.22 .2222222..2 .222222222. ..22222.... ........... 2222222222."),
    ("Bash","#6be5ad","111111111111 1..........1 1.2........1 1..2.......1 1...2......1 1..2.......1 1.2...2222.1 1..........1 111111111111"),
    ("PostgreSQL","#78bcff","..111111.. 1111111111 1111111111 2........2 2211111122 2222222222 2........2 2211111122 2222222222 .22222222."),
]


def lantern(i,color,icon,day):
    """Paint bamboo ribs, a silk shade, the emblem and a knotted tassel."""
    im=Image.new("RGBA",(68,103))
    d=ImageDraw.Draw(im)
    x=34
    dark="#412338"
    gold="#ecc07a"
    for v in range(53):
        t=v/52
        profile=[(11+15*sin(t*3.14159)**.64),
                 min(25,11+v*1.2,11+(52-v)*1.2),
                 11+17*sin(t*3.14159)**.9,
                 min(24,14+v*2,14+(52-v)*2),
                 12+14*sin(t*3.14159)**.54]
        w=round(profile[i])
        y=18+v
        for u in range(-w,w+1):
            light=(1-(abs(u)/w)**1.8)*sin(t*3.14159)**.7
            c=blend(dark,color,.34+.62*light)
            if abs(u)>=w-1:
                c=blend(color,"#ffe3ae",.28)
            elif v%5==0:
                c=blend(c,dark,.17)
            elif abs(abs(u)-w*.73)<.65:
                c=blend(c,"#fff3b7",.48)
            elif light>.6:
                c=blend(c,"#fff2a7",(light-.6)*(.36 if day else .65))
            d.point((x+u,y),c)
    # Embroidered silk and gold fittings.
    for u in (-1,1):
        for off in (0,1,2):
            d.line((x+u*(17+off),38,x+u*(17+off),50),blend(color,"#fff6bf",.32))
    for y in (25,62):
        for u in (-12,-6,0,6,12):
            d.line((x+u-2,y,x+u,y+2,x+u+2,y),"#ffdda2")
    for y in (14,70):
        d.rectangle((x-12,y,x+12,y+4),dark)
        d.line((x-11,y+1,x+11,y+1),gold)
        d.line((x-8,y+4,x+8,y+4),"#b46b4b")
    d.line((x,0,x,13),"#b68454",2)
    d.rectangle((x-3,9,x+3,12),gold)
    d.line((x,75,x,81),gold)
    d.polygon([(x,77),(x-4,81),(x,85),(x+4,81)],gold)
    for j in range(-3,4):
        d.line((x+j//2,85,x+j-2,97-abs(j)),color if j%2 else "#b36650")
    # Dark ink on illuminated silk remains readable against every tint.
    rows=icon.split()
    for j,row in enumerate(rows):
        for a,ch in enumerate(row):
            if ch!='.':
                u=x-len(row)+2*a
                v=44-len(rows)+2*j
                d.rectangle((u,v,u+1,v+1),"#281b34" if ch=="1" else "#49253c")
    return picture(im)


def inventory(sky):
    r=Random(31)
    im=Image.new("RGB",(500,140),"#10111b")
    d=ImageDraw.Draw(im)
    sky.sky(im,103,(203,36,11))
    sky.mountains(im,103,83)
    for x in range(0,500,7):
        y=r.randrange(89,99)
        d.rectangle((x,y,x+5,103),"#1b1829")
        d.polygon([(x-2,y),(x+2,y-4),(x+7,y)],"#1b1829")
        for j in range(y+2,102,4):
            if r.random()<.65:
                d.rectangle((x+1,j,x+3,j+1),"#ffc586")
    for _ in range(410):
        a,y=r.randrange(500),r.randrange(104,139)
        d.line((a,y,a+r.randint(2,13),y),blend(sky.top,sky.low,r.uniform(.22,.7)))
    sky.haze(im,103)
    for i,(_,color,_) in enumerate(ITEMS):
        x=66+i*92
        glow(im,x,73,59,color,.35 if sky.day else .68)
        for _ in range(55):
            u,y=r.randint(x-19,x+19),r.randrange(104,135)
            d.line((u,y,u+r.randint(1,10),y),blend("#19182b",color,r.uniform(.28,.86)))
    # A tiled eave frames the lake. Small brass studs mark the beams.
    d.rectangle((0,0,499,23),"#10111b")
    for x in range(0,500,9):
        d.rectangle((x,22,x+7,27),"#422738")
        d.line((x,27,x+7,27),"#885043")
        d.line((x+1,25,x+5,25),"#2d2134")
    d.rectangle((0,28,499,30),"#1e1626")
    for x in range(4,500,23):
        d.rectangle((x,28,x+1,29),"#c69259")
    # Small festival lights hang in the gaps between the large lanterns.
    for pair in range(4):
        left=66+pair*92
        for a in range(93):
            y=31+round(14*sin(a*3.14159/92))
            d.point((left+a,y),"#654446")
            if a in (24,35,46,57,68):
                u=left+a
                d.line((u,y,u,y+3),"#734835")
                if not sky.day:
                    glow(im,u,y+4,9,"#ff993e",.88)
                d.rectangle((u-1,y+3,u+1,y+5),"#ffda8e")
    # A few fine, graceful vines beneath the outer brackets.
    for side in (-1,1):
        for j in range(10):
            start=2+j*3 if side<0 else 498-j*3
            x=start
            for y in range(29,101-j*6+r.randrange(-6,9),3):
                u=start+round(2*sin(.15*y+j)-.08*(y-29))
                d.line((x,y,u,y+3),"#744434")
                dx=3 if y%2 else -3
                d.polygon([(x,y),(x+dx,y+1),(x+dx-1,y+5)],r.choice(["#bb7034","#ebb965","#805039"]))
                x=u
    for y in range(122,140):
        for x in range(500):
            d.point((x,y),blend(im.getpixel((x,y)),"#10111b",(y-122)/17))
    svg=[f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="564" viewBox="0 0 1000 564" font-family="Consolas,monospace" font-size="17" fill="#e9e0e6">
<title>Lantern inventory · {sky.title}</title>
<style>
@media(prefers-reduced-motion:reduce){{.moving{{display:none}}}}
@media(prefers-reduced-motion:no-preference){{.still{{display:none}}}}
</style>
<rect width="1000" height="564" fill="#10111b"/>''',picture(im),sky.rain(0,268,60),
         '<text x="42" y="32" font-size="19" fill="#f4adc2">~/inventory</text>']
    svg.append(airborne(sky,(26,69,944,109),317))
    svg.append(surface(sky,[(72,239),(246,227),(378,247),(548,233),(682,243),(921,230)]))
    # A pair of lotus lanterns floating in the foreground.
    for i,(x,y) in enumerate([(219,238),(758,246),(552,224)]):
        sway=loop("translate",10+i*2,lambda t:f"{22*sin(2*pi*t+i):.2f} {2*cos(6*pi*t+i):.2f}")
        svg.append(f"""<g transform="translate({x} {y})"><g class="moving">{sway}
<circle cy="-6" r="16" fill="url(#bloom)"/>
<path fill="#e46b75" d="M-13 -5l8 2 -2 -5 7 4 7 -4 -2 5 8 -2 -6 7h-14Z"/>
<path fill="#ffbaa1" d="M-6 -4l6 3 6 -3 -4 6h-4Z"/>
<path fill="#fff2a9" d="M0 -12q6 9 0 9q-5 0 0 -9"/>
<path stroke="#f89975" d="M-7 5h14m-10 3h8m-7 3h3"/></g></g>""")
    for i,(name,color,icon) in enumerate(ITEMS):
        x=132+184*i
        art=lantern(i,color,icon,sky.day)
        swing=loop("rotate",7-sky.wind,lambda t:f"{2+(2.5+.6*sky.wind)*sin(2*pi*t-i*.57)+.7*cos(4*pi*t+i):.2f}",24)
        glowshift=loop("translate",5,lambda t:f"{6*cos(2*pi*t+i):.1f} 0")
        light=loop("opacity",5,lambda t:f"{.54+.36*sin(4*pi*t+i):.2f}",8)
        pulse=loop("opacity",4,lambda t:f"{.5+.4*cos(2*pi*t+i):.2f}",8)
        svg.append(f"""<g transform="translate({x} 60)">
<g class="moving" stroke="{color}" stroke-width="2" fill="none">{glowshift}{light}
<path d="M-31 162h19m12 0h18m-42 7h26m5 1h16m-35 6h19m-10 8h12m-30 5h16"/></g>
<defs><g id="silk{i}" transform="translate(-68 0)">{art}</g></defs>
<use class="still" xlink:href="#silk{i}"/>
<g class="moving">{swing}<use xlink:href="#silk{i}"/>
<path fill="#fff3bb" d="M-25 62h2v7h-2zm-2 2h6v2h-6zM22 105h3v3h-3Z">{pulse}</path></g>
<text text-anchor="middle" y="240" font-size="19" fill="{color}" font-weight="bold">{name}</text></g>""")
    svg.append('<path d="M500 333V455M42 322H955" stroke="#373040" stroke-dasharray="3 6"/>')
    for x,title,lines in [(42,"toolkit",["PyTorch · TensorFlow · scikit-learn","OpenCV · Hugging Face · NumPy · Pandas","Matplotlib · Jupyter · LaTeX","Docker · Git · Linux"]),
                          (533,"learning",["Linux · Networking · Sysadmin","Docker Compose · GitHub Actions","Next: Kubernetes · Terraform · MLOps","Calculus · Linear algebra · Statistics"])]:
        svg.append(f'<text x="{x}" y="348" fill="#efacc4">~/{title}</text>')
        for j,line in enumerate(lines):
            svg.append(f'<text x="{x}" y="{376+j*25}" font-size="16">{line}</text>')
    svg.append(f'<g transform="translate(0 472)">{excursion(sky)}</g>')
    return '\n'.join(svg+['</svg>'])+'\n'
