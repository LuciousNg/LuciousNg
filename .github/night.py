"""Render the night landscape with a fixed seed. Run python .github/night.py."""
from pathlib import Path
from random import Random
from math import sin
from collections import defaultdict

r = Random(51)
out = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="408" viewBox="0 0 1000 408" font-family="Consolas,monospace">
<title>Nguyen Phuc Binh · LuciousNg</title>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#101222"/><stop offset=".68" stop-color="#493147"/><stop offset="1" stop-color="#151624"/></linearGradient>
<linearGradient id="shade"><stop stop-color="#10111b"/><stop offset=".44" stop-color="#10111b"/><stop offset=".62" stop-color="#10111b" stop-opacity="0"/></linearGradient>
<radialGradient id="light"><stop stop-color="#ffac78" stop-opacity=".5"/><stop offset="1" stop-color="#ff946c" stop-opacity="0"/></radialGradient>
</defs>
<style>
@keyframes sway{from{transform:rotate(-4deg)}to{transform:rotate(6deg)}}
@keyframes drift{to{transform:translate(13px,-18px);opacity:.15}}
@keyframes glow{to{opacity:.25}}
@keyframes fall{0%{opacity:0}12%,78%{opacity:1}50%{transform:translate(-42px,100px)}100%{transform:translate(-64px,194px);opacity:0}}
@keyframes ripple{to{transform:translateX(8px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>
<rect width="1000" height="408" fill="url(#sky)"/>''']
add = out.append


def rect(x,y,w,h,c):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')


def label(x,y,value,size=18,c="#e9dfe6",attrs=""):
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" {attrs}>{value}</text>')


for _ in range(86):
    x,y = r.randrange(475,1000),r.randrange(12,223)
    label(x,y,r.choice("...+*"),r.randrange(7,15),"#fdd9c7",f'style="animation:glow {r.randrange(2,6)}s ease-in-out -{y}s infinite alternate"')
# Crescent cut from two offset discs.
for i in range(-10,11):
    for j in range(-10,11):
        if i*i+j*j<=100 and (i-4)**2+(j+3)**2>87:
            rect(600+i*4,83+j*4,4,4,"#ffe3c2")

for k,color in enumerate(["#362b43","#252338","#1b1c30"]):
    d="M428 300"
    for x in range(428,1004,4):
        y = int((180+30*k+24*sin(x/52+k*3)+14*sin(x/25+k)+r.randrange(6))/4)*4
        d+=f'V{y}h4'
    add(f'<path fill="{color}" d="{d}V300Z"/>')
rect(424,284,576,124,"#222137")
for i in range(90):
    x,y=r.randrange(500,945),r.randrange(286,405)
    c=r.choice(["#393047","#302c46","#453249"])
    if abs(x-584)<32:
        c=r.choice(["#986272","#68455d"])
    add(f'<g style="animation:ripple {2+i%4}s steps(4) -{i}s infinite alternate">')
    rect(x,y,r.randrange(6,45),2,c)
    add('</g>')
# Torii and stepping stones.
for x in [622,695]:
    rect(x,218,10,83,"#9a4f60")
    rect(x+6,218,5,83,"#5b344c")
    rect(x-2,282,15,19,"#171725")
add('<path fill="#bc6370" d="M600 207h14v4h100v-4h14v8h-11v5H611v-5h-11Z"/>')
add('<path fill="#161522" d="M594 199h12v4h16v3h84v-3h16v-4h12v8h-12v4h-16v2h-84v-2h-16v-4h-12Z"/>')
rect(612,237,104,6,"#b15b69")
rect(657,220,14,18,"#613047")
rect(660,222,8,12,"#ffc697")
for x,y,w in [(598,299,132),(625,310,42),(682,318,57),(734,331,70),(783,344,50)]:
    rect(x,y,w,5,"#161522")
    rect(x+5,y-2,w-12,2,"#725067")
add('<path fill="#11121d" d="M708 408v-18h34v-15h40v-11h42v-12h32v-12h62v-10h82v78Z"/>')
# Stepped trunk with branching limbs and moonlit bark.
for points,width in [
    ([(902,353),(874,314),(862,266),(881,204),(851,154),(830,100)],32),
    ([(874,236),(824,210),(798,166),(741,145),(718,118)],16),
    ([(872,272),(934,208),(948,168),(994,136)],17),
    ([(822,204),(778,196),(714,154)],9),
    ([(882,212),(907,140),(956,91)],12),
    ([(904,310),(966,258),(984,193)],10)]:
    for k,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
        for step in range(16):
            a,b = ((x+(u-x)*step/16)//4*4,(y+(v-y)*step/16)//4*4)
            w=max(5,int(width*(1-(k+step/16)/len(points))))
            rect(int(a-w/2),int(b),w,9,"#211827")
            rect(int(a-w/2),int(b),3,6,"#724458")
for _ in range(110):
    x=r.randrange(750,1000)
    y=r.randrange(348+max(0,(920-x)//4),408)
    rect(x,y,r.choice([3,5,8]),2,r.choice(["#714355","#b96580","#4a3345"]))
# Hanging paper lanterns.
for x,y in [(760,222),(948,248)]:
    rect(x,138,2,y-138,"#412537")
    add(f'<circle cx="{x}" cy="{y}" r="44" fill="url(#light)" style="animation:glow 3s ease-in-out infinite alternate"/>')
    rect(x-6,y-15,12,34,"#291929")
    rect(x-10,y-11,20,24,"#ec826c")
    rect(x-6,y-11,12,24,"#ffd094")
    for dy in [-6,0,6]:
        rect(x-10,y+dy,20,2,"#dd7864")
    rect(x-1,y+19,3,10,"#ec826c")
for i,(x,y,n) in enumerate([(686,135,6),(708,140,9),(733,138,6),(791,146,10),(815,143,6),(924,150,8),(977,151,12)]):
    add(f'<g transform="translate({x} {y})"><g style="animation:sway {3+i*.34}s ease-in-out -{i*1.7}s infinite alternate">')
    for j in range(n):
        label(-3,j*9,"|",11,"#896077")
        label(-8 if j%2 else 2,j*9,r.choice("vx*"),10,r.choice(["#ce829e","#eeaec3","#927791"]))
    add('</g></g>')
# ASCII crown. Shade each overlapping cluster from top to bottom.
crown={}
for x,y,w,h in [(827,108,109,62),(977,88,91,79),(719,122,64,34),(775,88,70,43),(880,58,78,44),(940,145,78,30),(802,139,45,26),(1000,157,34,40)]:
    for a in range(x-w,x+w,6):
        for b in range(y-h,y+h,8):
            t=(b-y)/h
            if ((a-x)/w)**2+t*t<r.uniform(.73,1.2):
                crown[a//6*6,b//8*8]=max(0,min(4,int(2-t*2+r.uniform(-1,1.6))))
groups=defaultdict(list)
for (x,y),shade in sorted(crown.items()):
    groups[y,shade].append(x)
add('<g font-weight="bold">')
for (y,shade),xs in groups.items():
    label(' '.join(map(str,xs)),y,''.join(r.choice("x*+ovY") for _ in xs),10,["#874563","#b35879","#da7896","#efa4b6","#ffd1d5"][shade])
add('</g>')
for i in range(21):
    add(f'<g transform="translate({r.randrange(679,1020)} {r.randrange(115,193)})"><g style="animation:fall {7+i%5}s linear -{i*1.33}s infinite">')
    label(0,0,r.choice("*+x"),12,"#ffb6c8")
    add('</g></g>')
add('<rect width="1000" height="408" fill="url(#shade)"/>')
label(42,56,"~/luciousng",18,"#efa8be")
label(42,121,"Nguyen Phuc Binh",44,"#fff0ed",'font-weight="bold"')
label(42,161,"AI Student &amp; Researcher",22,"#efa8be")
label(42,212,"UET · Vietnam National University")
label(42,242,"Data Science and Knowledge Technology",17,"#b9afc1")
label(42,267,"Laboratory",17,"#b9afc1")
label(42,311,"Computer Vision · Edge AI · MLOps",18)
label(42,338,"Model Optimization",18)
label(42,379,"★  Valedictorian · A01 Entrance Exam",17,"#e9bcab")
for i,(x,y) in enumerate([(565,269),(727,282),(789,301),(829,265),(839,330),(938,317),(976,302),(683,355)]):
    add(f'<g style="animation:drift {3+i%3}s ease-in-out -{i*1.7}s infinite alternate"><circle cx="{x}" cy="{y}" r="10" fill="url(#light)"/>')
    rect(x-1,y-1,3,3,"#ffdf9c")
    add('</g>')
add('</svg>')
(Path(__file__).resolve().parents[1]/'assets/sakura.svg').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
