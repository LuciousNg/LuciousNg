"""Hand-shaped lakeside tree. Coordinates are on a two-pixel grid."""
from math import sin, pi
from random import Random

from PIL import Image, ImageDraw

from atmosphere import loop
from lake import picture


INK = ["#21172b","#3a2032","#512637","#71303c","#984338",
       "#c86636","#df8b3b","#f5b84e","#ffce72","#ffe09b"]


def trunk(d):
    def patch(c,*pts):
        d.polygon(pts,INK[c])

    patch(0,(85,169),(106,162),(116,149),(118,135),(113,120),
          (102,110),(89,105),(70,103),(54,93),(40,88),(32,72),
          (47,84),(69,94),(86,95),(75,82),(64,58),(82,78),
          (99,95),(113,101),(107,84),(102,53),(117,82),(124,90),
          (139,77),(152,52),(147,79),(135,97),(133,111),
          (152,99),(166,80),(163,98),(188,87),(184,94),
          (160,106),(144,119),(134,135),(133,148),(140,160),
          (167,168),(142,167),(150,172),(115,168),(99,172))
    patch(1,(93,167),(112,160),(121,142),(119,129),(106,110),
          (78,98),(98,101),(118,110),(111,88),(125,105),
          (129,120),(124,140),(120,158))
    patch(2,(99,165),(113,157),(121,137),(117,122),(112,115),
          (124,125),(123,140),(116,158))
    patch(1,(127,165),(126,145),(130,133),(132,153),(140,162),(151,166),(134,164))
    patch(2,(126,115),(128,100),(143,80),(133,99))
    patch(2,(132,128),(139,114),(161,103),(145,115))
    patch(3,(106,165),(119,156),(124,148),(120,158))
    for pts in ([(91,167),(110,160),(116,152)],[(116,148),(118,136),(115,126)],
                [(68,96),(87,98),(105,106)],[(133,140),(135,131),(142,121)]):
        d.line(pts,INK[4])


def blade(d,x,y,side,tone,glint):
    """A curved willow leaf with a lit edge and a tapered tip."""
    for row,(dx,width) in enumerate(((0,1),(1,2),(1,3),(2,4),(2,3),(2,2),(2,1))):
        a = x+dx*side-row//4
        b = a+side*(width-1)
        d.line((a,y+row,b,y+row),INK[max(1,tone-1)])
        if row<6:
            edge = min(a,b)
            d.line((edge,y+row,edge+width//2,y+row),INK[tone])
            if glint and row in (2,3):
                d.point((edge,y+row),INK[tone+1])


def crown(d,seed,w,light):
    """Fans of overlapping leaves along the ridge of each arch."""
    r = Random(901+seed)
    center = 30+w//2
    for _ in range(w//4):
        x = r.uniform(-.86,.88)
        u = center+round(x*w*.33)
        v = round(5+9*x*x+2*sin(5*x+seed)+4*x)+r.randint(-4,14)
        v = max(2,v)
        tone = light+1-round(x)+int(seed in (5,6,7) and x<0)+r.choice([-1,0,0,1])
        # Outer blades sweep outwards before the tips turn down.
        angles = [-5,-3,0,2,4]
        r.shuffle(angles)
        for angle in angles:
            dx = angle+r.randint(-1,1)
            h = r.randint(6,10)
            c = min(8,max(2,tone-(angle>0)+r.choice([-1,0,0])))
            for k in range(h):
                t = k/(h-1)
                a = round(u+dx*(2*t-t*t)-t*t)
                b = v+k
                size = round(2.5*sin(pi*t))
                d.line((a,b,a+size,b),INK[max(1,c-2)])
                if size:
                    d.line((a,b,a+size-1,b),INK[c])
                    if 1<=k<h//2 and dx<=0:
                        d.point((a,b),INK[c+1])
        # Slender shoots curl over the rim of the crown.
        if x<-.35 and v<16:
            d.line((u,v,u-4,v+1,u-8,v+5,u-10,v+9),INK[max(2,tone-2)])
            blade(d,u-5,v+2,-1,min(8,tone),True)
            blade(d,u-9,v+7,1,min(8,tone-1),False)
        if v<13 and tone>=5:
            edge = INK[min(9,tone+1)]
            d.line((u,v,u-4,v+1,u-6,v+3),edge)
            d.line((u,v-1,u+2,v-2),INK[tone])
            d.point((u-4,v+2),INK[tone])


def spray(seed,w,h,light,wet):
    """Tuck shorter sprays into the arch and taper the lower leaves."""
    im = Image.new("RGBA",(w+44,h+24))
    d = ImageDraw.Draw(im)
    r = Random(seed)
    for tier in range(3):
        for j in range(w*2):
            x = r.uniform(-1,1)
            y = 6+int(9*x*x+2*sin(5*x+seed)+x*4)+r.randint(-2,2)
            reach = (1-.34*x*x+.13*sin(x*5+seed))*r.uniform(.52,1.03)
            length = round(h*reach*(1-.24*tier))
            lean = r.uniform(.19,.37)
            value = light+tier-3-round(x)+r.choice([0,0,0,1])
            prev = None
            for k in range(0,length,2):
                t = k/length
                a = int(30+w*.5+x*w*.48*(.50+.5*(1-(1-t)**4))-lean*k+3*sin(5*t+seed)*t)
                b = y+k
                # Amber light from the street lamp and the silk lanterns.
                lit = seed in (8,9,10,12) and t>.68
                c = max(1,min(8,value+round(1.55*sin(pi*t))-int(t*2)+lit))
                if prev:
                    d.line((prev,(a,b)),INK[max(1,c-1)])
                prev = (a,b)
                if r.random()<.81:
                    dx = r.choice([-3,-2,-1,0])
                    d.line((a,b,a+dx,b+4),INK[c if tier==2 else max(1,c-1)],2 if t<.79 else 1)
                    if r.random()<.075:
                        d.line((a,b,a-1,b+2),INK[c+1])
    # A few sprays stand out against the softer mass of smaller leaves.
    if seed>=5:
        r = Random(seed+613)
        for j in range(w//3):
            x = r.uniform(-.84,.86)
            start = int(10+9*x*x+2*sin(5*x+seed)+x*4+r.randrange(0,h//4))
            length = round(h*r.uniform(.29,.53))
            lean = r.uniform(.16,.4)
            val = light-round(x)+r.choice([-1,0,0])
            for k in range(0,length,5):
                t = k/length
                u = int(30+w*.5+x*w*.35-lean*(start-6+k)+2*sin(t*3+j))
                v = start+k
                c = max(2,min(8,val+1-int(t*2)))
                side = 1 if (k//5+j)%3==0 else -1
                blade(d,u,v,side,c,t<.6 and j%3!=0)
            if wet and j%4==1:
                d.point((u+side*2-1,v+7),'#c4d2dc')
        if seed in (5,6,7,8,11,12,13):
            crown(d,seed,w,light)
    return picture(im)


class Breeze:
    """One travelling gust, with delayed responses for heavier objects."""
    def __init__(self, sky):
        self.strength = min(1, sky.wind_kmh/30)
        self.period = 7-sky.wind//2
        self.wet = sky.wet

    def wave(self, t, x, delay=0):
        p = 2*pi*t-(x-600)*.006-delay
        return sin(p)+.34*sin(2*p+.6)+.12*sin(3*p)

    def sway(self, kind, x, amount, delay=0):
        return loop(kind,self.period,
                    lambda t:f"{amount*self.wave(t,x,delay):.2f}",24)


def pendant(n, x, y, length, light, breeze):
    """The stem inherits its bough's movement. Only the free end bends further."""
    r = Random(340+n)
    im = Image.new("RGBA",(28,length+9))
    d = ImageDraw.Draw(im)
    for j in range(3):
        span = round(length*(1,.72,.52)[j])
        last = (18,0)
        for k in range(0,span,5):
            t = k/span
            u = round(18-8*t+sin(t*5+n)*2+(j-1)*5*sin(t*2))
            d.line((last,(u,k)),INK[3])
            last = (u,k)
            s = 1 if (k//5+j)%2 else -1
            c = light-r.randrange(2)-int(t>.7)-int(j>0)
            blade(d,u,k,s,c,j==0)
    bend = (2+6*breeze.strength)*(.76 if breeze.wet else 1)
    swing = breeze.sway("skewX",x,bend,.55+length*.007)
    return f"""<g transform="translate({x} {y})">
<defs><g id="tip{n}" transform="translate(-36 0)">{picture(im)}</g></defs>
<use class="still" xlink:href="#tip{n}"/>
<g class="moving">{swing}<use xlink:href="#tip{n}"/></g></g>"""


def lanterns(sky, breeze):
    """Tie the cord to three points on the right limb. Each lamp pivots at a knot."""
    parts = ["""<path fill="#351e2c" d="M866 240L879 218L902 209L922 197L932 186L929 197L945 190L962 176L953 189L925 202L906 215L884 225Z"/>
<path fill="none" stroke="#a45239" stroke-width="1.5" d="M873 228L880 219L900 210M916 201L923 197L931 188M940 193L950 188"/>
<path fill="none" d="M880 219l3 5m-1-6 3 5M921 197l3 5m-1-6 3 5M954 182l3 5" stroke="#e29a55" stroke-width="2"/>"""]
    # Sample each sagging cord to keep the sockets on the wire.
    for a,b,c in [((882,221),(906,235),(923,199)),((923,199),(944,213),(956,184))]:
        parts.append(f'<path d="M{a[0]} {a[1]}Q{b[0]} {b[1]} {c[0]} {c[1]}" stroke="#4b2431" stroke-width="2" fill="none"/>')
        for t in (.2,.4,.6,.8):
            x,y = (round((1-t)**2*u+2*t*(1-t)*v+t*t*w) for u,v,w in zip(a,b,c))
            if not sky.day:
                parts.append(f'<circle cx="{x}" cy="{y+2}" r="8" fill="url(#lamp)"/>')
            parts.append(f'<rect x="{x-1}" y="{y}" width="3" height="4" fill="#ffe195"/>')
    for i,(x,y,drop) in enumerate([(882,221,33),(923,199,35)]):
        swing = breeze.sway("rotate",x,-(2+6*breeze.strength),.85+i*.14)
        halo = '' if sky.day else '<circle r="31" fill="url(#lamp)" opacity=".63"/>'
        silk = "#bc4540" if sky.day else "#ef7042"
        rib = "#f6a052" if sky.day else "#ffce69"
        parts.append(f"""<g transform="translate({x} {y})">
<defs><g id="silkLamp{i}">
<path stroke="#e59b5d" stroke-width="1.6" d="M0 0V{drop-10}"/>
<g transform="translate(0 {drop})">{halo}
<path fill="{silk}" stroke="{rib}" d="M-6 -10H6V-8H9V-5H11V5H9V8H6V10H-6V8H-9V5H-11V-5H-9V-8H-6Z"/>
<path fill="{rib}" d="M-3 -10H3V-7H5V7H3V10H-3V7H-5V-7H-3Z"/>
<path fill="#512438" d="M-6 -12H6V-9H-6ZM-6 9H6V12H-6Z"/>
<path stroke="{rib}" d="M-6 -11H6M-6 11H6M0 12V16"/>
<path fill="{silk}" d="M-1 15H1L3 23H-3Z"/></g></g></defs>
<use class="still" xlink:href="#silkLamp{i}"/>
<g class="moving">{swing}<use xlink:href="#silkLamp{i}"/></g></g>""")
    return "".join(parts)


def canopy(sky):
    breeze = Breeze(sky)
    # Absolute attachment points, free length in pixels of the drawing grid, light.
    tips = {9:(665,202,37,7), 10:(735,193,43,6), 13:(794,166,42,6),
            12:(981,198,44,6), 11:(866,145,29,5)}
    im = Image.new("RGBA",(200,173))
    trunk(ImageDraw.Draw(im))
    # Draw the trunk between shadowed and front-facing branches.
    parts = []
    for n,(x,y,w,h,light) in enumerate([
        (148,27,66,78,3),(92,25,69,81,3),(66,46,47,79,4),
        (175,51,51,82,4),(114,46,42,53,4),
        (165,27,57,62,4),(121,15,68,66,4),(87,23,59,65,5),
        (60,42,44,62,6),(49,68,30,61,6),(84,58,46,64,5),
        (148,54,42,46,4),(181,56,45,63,5),(114,39,39,57,5)]):
        if n==5:
            parts.append(f'<g transform="translate(600 0)">{picture(im)}</g>')
        swing = breeze.sway("skewX",600+2*x,1.65+3.9*breeze.strength)
        tail = ""
        if n in tips:
            strand = pendant(n,*tips[n],breeze)
            tail = f'<g transform="translate({-600-2*x} {-2*y})">{strand}</g>'
        parts.append(f"""<g transform="translate({600+x*2} {y*2})">
<defs><g id="stem{n}"><g transform="translate({-60-w} 0)">{spray(n,w,h,light,sky.wet)}</g>{tail}</g></defs>
<use class="still" xlink:href="#stem{n}"/>
<g class="moving">{swing}<use xlink:href="#stem{n}"/></g></g>""")
    parts.append(lanterns(sky,breeze))
    return "".join(parts)
