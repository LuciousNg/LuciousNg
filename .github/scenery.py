"""Pixel scenery shared by the potion shelf and the activity calendar."""
from base64 import b64encode
from io import BytesIO
from math import sin, cos, sqrt
from random import Random
from pathlib import Path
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


def picture(im):
    data=BytesIO()
    im.save(data,format="PNG",optimize=True)
    src=b64encode(data.getvalue()).decode()
    return f'<image width="{im.width*2}" height="{im.height*2}" style="image-rendering:pixelated" xlink:href="data:image/png;base64,{src}"/>'


def station(weeks):
    r=Random(58)
    im=Image.new("RGB",(500,126))
    d=ImageDraw.Draw(im)
    for y in range(126):
        t=y/86 if y<86 else (125-y)/39
        d.line((0,y,500,y),blend("#10111b","#c26775",t**2))
    for _ in range(200):
        x,y=r.randrange(500),r.randrange(58)
        if y<25 and (x<110 or x>392):
            continue
        d.point((x,y),r.choice(["#625168","#ffce98","#86667d"]))
    glow(im,306,35,46,"#ffb377",.94)
    d.ellipse((293,22,319,48),"#ffe8b1")
    for _ in range(36):
        x,y=r.randrange(500),r.randrange(28,63)
        for q in range(3):
            a=x+r.randrange(-11,12)
            d.line((a,y+q,a+r.randrange(6,45),y+q),blend("#573048","#ec9a86",y/96))
    for k,color in enumerate(["#693856","#492e4d","#35243f"]):
        for x in range(500):
            y=int(57+8*k+5*cos(x/27+k)+4*sin(x/10+k)+r.uniform(-1,1))
            d.line((x,y,x,86),color)
    for _ in range(560):
        x,y=r.randrange(500),r.randrange(87,124)
        c=blend("#181526","#9d5865",(124-y)/42*r.random())
        if abs(x-306)<r.randrange(6,30):
            c=r.choice(["#f4a376","#bd645f","#e2907c"])
        d.line((x,y,x+r.randrange(1,10),y),c)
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
        glow(im,x,75,8,"#ffab70",.8)
        d.rectangle((x-1,74,x+1,76),"#ffe5a4")
    for y,color in [(88,"#986270"),(90,"#493044"),(94,"#322437")]:
        d.line((0,y,500,y),color)
    for side in [0,499]:
        for i in range(11):
            x=abs(side-r.randrange(43))
            base=125
            h=int(18+67*(1-abs(side-x)/49)*r.uniform(.55,1))
            for j in range(h):
                w=int(j*.16*r.uniform(.45,1.2))
                d.line((x-w,base-h+j,x+w,base-h+j),"#11121e")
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


def inventory():
    r=Random(31)
    im=Image.new("RGB",(500,125),"#10111b")
    d=ImageDraw.Draw(im)
    for x in range(12,495,38):
        d.rectangle((x,29,x+35,104),"#191723")
        for _ in range(12):
            a,b=x+r.randrange(36),r.randrange(29,90)
            d.line((a,b,a,b+r.randrange(3,26)),r.choice(["#221c2a","#161522"]))
    for y,h,c in [(99,6,"#633f39"),(105,2,"#945b48"),(107,5,"#3a2530"),(113,1,"#61353b")]:
        d.rectangle((9,y,490,y+h),c)
    for _ in range(85):
        x,y=r.randrange(12,455),r.randrange(100,112)
        d.line((x,y,x+r.randrange(3,23),y),"#51303a")
    # Five different silhouettes, lit from inside.
    for i,(name,color,icon) in enumerate(ITEMS):
        x=66+92*i
        glow(im,x,82,46,color,.54)
        d.ellipse((x-29,98,x+29,103),"#281923")
        for v in range(49):
            if i==0:
                w=int(sqrt(max(0,24**2-(v-24)**2)))
            elif i==1:
                w=min(23,12+v//2,12+(48-v)//2)
            elif i==2:
                w=min(26,8+int(v*.62),18+2*(48-v))
            elif i==3:
                w=min(23,8+v*2,16+(48-v)*2)
            else:
                w=min(22,7+v,12+(48-v))
            w=max(9,w)
            y=53+v
            base=blend("#171320",color,.25 if v<12 else .74-.39*(v-12)/36)
            d.line((x-w,y,x+w,y),blend(color,"#fff8ea",.38))
            d.line((x-w+1,y,x+w-1,y),"#312536")
            d.line((x-w+2,y,x+w-2,y),base)
            d.line((x-w+3,y,x-w+5,y),blend(base,color,.55))
            if 5<v<20 or 23<v<30:
                d.line((x-w+3,y,x-w+4,y),"#fff1ce")
            if v in (12,13,45):
                d.line((x-w+4,y,x+w-4,y),color)
        d.line((x-10,101,x+10,101),blend(color,"#fff0ed",.55))
        for y,w,c in [(39,7,"#b77846"),(41,7,"#885039"),(44,7,"#5e352b"),(47,11,"#e7c397"),(49,11,"#664952"),(51,9,"#9d6442")]:
            d.rectangle((x-w,y,x+w,y+2),c)
        d.rectangle((x-5,39,x-3,43),"#d69859")
        d.rectangle((x-8,47,x-5,49),"#fff3d6")
        rows=icon.split()
        for j,row in enumerate(rows):
            for a,ch in enumerate(row):
                if ch!='.':
                    u=x-len(row)+2*a
                    v=81-len(rows)+2*j
                    d.rectangle((u,v,u+1,v+1),"#fff5db" if ch=="1" else "#ffdeb0")
        for _ in range(12):
            u=x+r.choice([-1,1])*r.randrange(24,38)
            y=r.randrange(40,95)
            d.point((u,y),color)
    for x in [16,22,29,470,478,485]:
        y=29
        for j in range(r.randrange(8,17)):
            dx=r.choice([-1,1])
            d.line((x,y,x+dx,y+5),"#435344")
            x+=dx
            d.polygon([(x,y),(x+dx*5,y+2),(x+dx*4,y+6),(x,y+3)],r.choice(["#56715b","#93a365","#40594d"]))
            y+=5
    svg=['''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="434" viewBox="0 0 1000 434" font-family="Consolas,monospace" font-size="17" fill="#e9e0e6">
<title>Inventory · Languages and databases</title>
<style>
@keyframes sparkle{0%,100%{opacity:.15}50%{opacity:1;transform:translateY(-7px)}}
@media(prefers-reduced-motion:no-preference){.spark{animation:sparkle 4s steps(8) infinite}}
</style>
<rect width="1000" height="434" fill="#10111b"/>''',picture(im),
         '<text x="42" y="38" font-size="19" fill="#f4adc2">~/inventory</text>']
    for i,(name,color,_) in enumerate(ITEMS):
        x=132+184*i
        svg.append(f'''<g transform="translate({x} 0)" fill="{color}">
<path class="spark" style="animation-delay:-{i*.8}s" d="M-52 112h3v12h-3zm-5 5h13v3h-13zM34 83h3v9h-3zm-3 3h9v3h-9z"/>
<text text-anchor="middle" y="256" font-size="19" font-weight="bold">{name}</text></g>''')
    svg.append('<path d="M500 288V407" stroke="#373040"/>')
    for x,title,lines in [(42,"toolkit",["PyTorch · TensorFlow · scikit-learn","OpenCV · Hugging Face · NumPy · Pandas","Matplotlib · Jupyter · LaTeX","Docker · Git · Linux"]),
                          (533,"learning",["Linux · Networking · Sysadmin","Docker Compose · GitHub Actions","Next: Kubernetes · Terraform · MLOps","Calculus · Linear algebra · Statistics"])]:
        svg.append(f'<text x="{x}" y="303" fill="#efacc4">~/{title}</text>')
        for j,line in enumerate(lines):
            svg.append(f'<text x="{x}" y="{331+j*25}" font-size="16">{line}</text>')
    return '\n'.join(svg+['</svg>'])+'\n'


if __name__=="__main__":
    (Path(__file__).resolve().parents[1]/'assets/workspace.svg').write_text(inventory(),encoding='utf8',newline='\n')
