"""Shared lighting, skies and precipitation for all three Hanoi panels."""
from math import sin, cos, exp, pi
from random import Random
from PIL import Image, ImageDraw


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


def mix(a,b,t):
    return tuple(round(x+(y-x)*max(0,min(1,t))) for x,y in zip(a,b))


class Hanoi:
    def __init__(self,current):
        self.day=bool(current["is_day"])
        self.weather=conditions(current["weather_code"])
        self.temp=round(current["temperature_2m"])
        self.wind_kmh=max(0,current["wind_speed_10m"])
        self.wind=min(4,int(self.wind_kmh/6))
        self.clear=self.weather in ("Clear","Mostly clear","Partly cloudy")
        self.wet=self.weather in ("Rain","Storm","Snow")
        self.top,self.low=((36,88,133),(255,212,151)) if self.day else ((11,16,40),(48,49,76))
        if not self.clear:
            self.top,self.low=((64,85,110),(196,196,186)) if self.day else ((12,20,42),(52,48,68))
        if self.wet:
            self.top,self.low=((48,66,90),(155,167,177)) if self.day else ((10,15,30),(43,48,65))
        self.local_time = current.get('time', '')[11:16]
        self.title=f'Hanoi · {self.weather} · {self.temp}°C'

    def sky(self,im,horizon,sun):
        """Tint the clouds before painting ridges. All panels share this sky."""
        r=Random(128+im.width)
        w,h=im.size
        cx,cy,radius=sun
        # Four bands of light, with a cool zenith over a narrow apricot horizon.
        if self.day:
            stops=[self.top,(73,151,202),(159,205,222),(255,216,163)]
            if not self.clear:
                stops=[self.top,(104,139,163),(163,181,192),(250,211,181)]
        else:
            stops=[self.top,(18,25,54),(35,38,68),self.low]
            if not self.clear:
                stops=[self.top,(24,29,49),(37,39,56),self.low]
        if self.wet:
            stops=[self.top,mix(self.top,self.low,.36),mix(self.top,self.low,.8),self.low]
        d=ImageDraw.Draw(im)
        for y in range(h):
            t=y/horizon
            u=min(2.999,3.55*t if t<=1 else max(0,2.75-3*(y-horizon)/(h-horizon)))
            i=int(u)
            d.line((0,y,w,y),mix(stops[i],stops[i+1],u-i))

        # Irregular, wind-stretched cloud edges from several scales of noise.
        fields=[]
        for f in (1,2,4,8,16):
            rows,cols=7*f,3*f
            base=Image.frombytes("L",(cols,rows),r.randbytes(cols*rows))
            fields.append(base.resize((w,horizon),Image.Resampling.BICUBIC).load())
        wet=self.wet
        threshold={"Clear":.71,"Mostly clear":.64,"Partly cloudy":.57}.get(self.weather,.48)
        for y in range(horizon):
            v=y/horizon
            for x in range(w):
                base=im.getpixel((x,y))[:3]
                distance=((x-cx)**2+(y-cy)**2)**.5/radius
                light=exp(-distance*distance*.22)
                if self.day:
                    color=mix(base,(255,200,148),light*(.3 if wet else .77 if self.clear else .46))
                else:
                    color=mix(base,(156,173,212),light*(.28 if self.clear else .035))
                if not self.day and not wet:
                    band=(y+.31*x-horizon*.65)/horizon
                    dust=exp(-band*band*33)*(.08+.24*fields[1][x,y]/255)
                    color=mix(color,(104,106,151),dust*.55)
                if self.clear and distance<1 and (self.day or (x-cx-.45*radius)**2+(y-cy+.36*radius)**2>radius**2*.9):
                    color=(255,246,210)
                cloud_x = min(w-1,max(0,(x//2)*2))
                cloud_y = (y//2)*2 if horizon>120 else y
                noise=sum(f[cloud_x,cloud_y]*weight for f,weight in zip(fields,(.36,.29,.19,.105,.055)))/255
                density=noise-threshold+.07*sin(16*v+x*.009)
                if density>0:
                    edge=(88,91,116) if not self.day else (255,239,213)
                    shadow=mix(stops[0],stops[2],v*.79)
                    if wet:
                        edge=mix(self.low,(210,200,215),.34 if self.day else .12)
                    shade=mix(edge,shadow,min(1,.32+round(density*30)/6))
                    color=mix(color,shade,min(.88,round(density*40)/2)*(.33+.67*v))
                d.point((x,y),color)
        if not self.day and not wet and self.weather!="Fog":
            # The faintest points remain visible in breaks in the cloud deck.
            for _ in range(int(w*horizon*(.004 if self.clear else .0016))):
                x,y=r.randrange(w),r.randrange(int(horizon*.6))
                if fields[0][x,y]>170:
                    continue
                fade=r.random()**3
                d.point((x,y),mix(im.getpixel((x,y)),(255,243,203),.24+.74*fade))
                if fade>.95:
                    d.line((x,y-2,x,y+2),"#ceacc1")
                    d.line((x-1,y,x+1,y),"#ffecc4")
                    d.point((x,y),"#ffffff")

    def mountains(self,im,horizon,seed):
        """Layer broken ridgelines, side-lit slopes and mist in the valleys."""
        r=Random(seed)
        d=ImageDraw.Draw(im)
        width=im.width
        for depth in range(4):
            # Midpoint displacement preserves large summits at pixel scale.
            edge=[0.]*(width+1)
            def split(a,b,rough):
                if b-a<=1:
                    return
                m=(a+b)//2
                edge[m]=(edge[a]+edge[b])/2+r.uniform(-rough,rough)
                split(a,m,rough*.71)
                split(m,b,rough*.71)
            split(0,width,.096)
            ridge=[]
            for x in range(width):
                height=.67+depth*.072+.046*sin(x*.034+depth*2)+.021*cos(x*.059-depth)
                ridge.append(int(horizon*min(.97,max(.43,height+edge[x]))))
            front=(31,27,51) if not self.day else (52,65,86)
            far=(60,55,81) if not self.day else (143,157,184)
            if self.wet:
                far=mix(front,self.low,.69)
            shade=mix(far,front,.22+depth*.24)
            lit=mix(shade,(255,181,138),.32-depth*.065)
            # Cast the reflected sky into the valley, leaving directional
            # rock faces and a narrow silhouette of pines on the near crests.
            for x,y in enumerate(ridge):
                for v in range(y,horizon):
                    t=(v-y)/horizon
                    sample=min(width-1,x+int((v-y)*.64+sin(v*.23)))
                    slope=ridge[max(0,sample-3)]-ridge[min(width-1,sample+3)]
                    key=min(1,max(0,slope*22/horizon))
                    shadow=mix(shade,lit,key*max(0,1-t*5))
                    d.point((x,v),mix(shadow,far,min(.5,t*2.3)))
                if depth>=2 and r.random()<.5:
                    tip=r.randint(1,max(4,horizon//26))
                    for k in range(3):
                        z=y-tip+int(k*tip*.24)
                        d.polygon([(x-1-k,z+tip//2),(x,z),(x+1+k,z+tip//2)],shade)

    def haze(self,im,horizon):
        if self.weather!="Fog":
            return
        for y in range(im.height):
            t=.61*max(0,1-abs(y/horizon-.83)/.55)
            for x in range(im.width):
                color=mix(im.getpixel((x,y)),(205,207,214),t*(.9+.1*sin(x*.033+y*.14)))
                im.putpixel((x,y),color)

    def rain(self,left,height,top=0):
        if not self.wet:
            return ""
        r=Random(87)
        snow=self.weather=="Snow"
        drift=0 if snow else 8+self.wind*3
        period=48 if snow else 9
        drops=[]
        for _ in range(int((1000-left)*(.066 if self.weather=="Storm" else .042))):
            x,y=r.randrange(left,1130),r.randrange(60)
            for tile in range(-1,height//60+1):
                drops.append(f'M{x-drift*tile} {y+60*tile}l{-drift/5} {3 if snow else 12}')
        values=";".join(f'{-drift*j/period:.2f} {60*j/period:.2f}' for j in range(period))
        return f"""<defs><clipPath id="rain-zone"><rect x="{left}" y="{top}" width="{1000-left}" height="{height-top}"/></clipPath></defs>
<g clip-path="url(#rain-zone)"><g class="moving">
<animateTransform attributeName="transform" type="translate" calcMode="discrete" dur="{period/24}s" values="{values}" repeatCount="indefinite"/>
<path d="{"".join(drops)}" stroke="#d3e6fa" opacity=".48"/></g></g>"""


def loop(kind, seconds, sample, hz=12):
    """Only subdivide the 24 Hz scene clock. Slow visitors need fewer frames."""
    count=seconds*hz
    values=";".join(sample(j/count) for j in range(count))
    tag="animate" if kind=="opacity" else "animateTransform"
    attr='attributeName="opacity"' if kind=="opacity" else f'attributeName="transform" type="{kind}"'
    return f'<{tag} {attr} calcMode="discrete" dur="{seconds}s" repeatCount="indefinite" values="{values}"/>'

def airborne(sky, area, seed):
    """Lights recede into the sky in dry weather. Daytime gets drifting petals."""
    left,top,width,height=area
    r=Random(seed)
    out=['''<defs><radialGradient id="bloom"><stop stop-color="#ffb547" stop-opacity=".7"/>
<stop offset="1" stop-color="#ff8131" stop-opacity="0"/></radialGradient></defs>''']
    if sky.wet:
        return "".join(out)
    if not sky.day:
        for i in range(3):
            stars=[]
            for j in range(8):
                x=r.randrange(left,left+width)
                y=r.randrange(top,top+height)
                stars.append(f"M{x-2} {y}h5m-2.5 -2.5v5")
            shine=loop("opacity",4,lambda t:f"{.85*max(0,cos(t*6.283+i*2))**4:.2f}",8)
            out.append(f'<g class="moving">{shine}<path d="{"".join(stars)}" stroke="#ffe5b8"/></g>')
    for i in range(5):
        x=r.randrange(left+60,left+width)
        start=i/5
        seconds=16+i*2
        def position(t):
            f=(t+start)%1
            u=x-52*f+8*sin(6.283*f+i)
            y=top+height*(f if sky.day else 1-f)
            return f"{u:.1f} {y:.1f}"
        route=loop("translate",seconds,position,8)
        fade=loop("opacity",seconds,lambda t:f"{min(1,sin(pi*((t+start)%1))**2*2):.2f}",4)
        if sky.day:
            shape='<path d="M-5 2Q0 -5 5 -2Q0 4 -5 2" fill="#ffcd78"/>'
        else:
            shape="""<circle r="14" fill="url(#bloom)"/>
<path d="M-4 -5h8l-1 8h-6Z" fill="#ff9250"/><path d="M-2 3v-6h4v6Z" fill="#fff6bf"/>"""
        out.append(f'<g class="moving">{route}{fade}<g transform="scale({.48+.11*i:.2f})">{shape}</g></g>')
    return "".join(out)


def surface(sky, places):
    """Ripple rings for rain, warm sparkling wavelets for calm water."""
    out=[]
    for i,(x,y) in enumerate(places):
        delay=(i*.37)%1
        dur=2 if sky.wet else 5
        strength=loop("opacity",dur,lambda t:f"{.7*sin(pi*((t+delay)%1))**3:.2f}",8)
        if sky.wet:
            action=loop("scale",dur,lambda t:f"{.08+1.1*((t+delay)%1):.2f}",12)
            wave='<ellipse rx="13" ry="2.5" stroke="#b5d5ef" fill="none"/>'
        else:
            action=loop("translate",dur,lambda t:f"{6*sin(2*pi*(t+delay)):.1f} 0",8)
            wave='<path stroke="#ffdda5" d="M-9 0h13m-8 3h5m4 0h6"/>'
        out.append(f'<g class="moving" transform="translate({x} {y})"><g>{strength}{action}{wave}</g></g>')
    return "".join(out)


def swallows(sky, railway=False):
    """Independent wing beats, glides and banking behind the crown."""
    if sky.wet or sky.weather == "Fog":
        return ""
    def route(t):
        if railway:
            return f'{-80+1170*t:.1f} {79-16*sin(pi*t)+8*sin(4*pi*t):.1f}'
        u = min(1,t*2)
        return f"{449+296*u:.1f} {133-61*u-17*sin(pi*u)+7*sin(2*pi*u):.1f}"

    period = 30 if railway else 20
    travel = loop("translate",period,route,24)
    fade = loop("opacity",period,lambda t:f"{max(0,min(1,t*16,((1 if railway else .5)-t)*16)):.2f}",12)
    parts = [f'<g class="moving" fill="#211932">{travel}{fade}']
    for i,(x,y,size) in enumerate([(0,0,.91),(-28,9,.74),(-52,13,.67),(-19,-12,.56),(-65,4,.47)]):
        drift = loop("translate",5+i%3,lambda t:f"{x+3*sin(2*pi*t+i):.1f} {y+4*sin(4*pi*t+i):.1f}")
        # Only the wing joints move. Keep the head, back and forked tail level.
        poses = []
        for j in range(36):
            u = (j+7*i)%36
            a = sin(u*pi/6) if u<24 else .2
            tip = round(8*a-2)
            elbow = round(3*a-2)
            poses.append(f"M-2 1L-6 {elbow}L-11 {tip}L-6 {elbow-3}L1 -2L4 {elbow-2}L7 {tip+2}L5 {elbow+1}L2 1Z")
        parts.append(f"""<g>{drift}<g transform="scale({size}) rotate(-10)">
<path d="M-9 -2L-4 -1L0 -2H3L4 -3H6L8 -1L6 0H4L1 2H-3L-10 4L-5 0Z"/>
<path d="{poses[0]}"><animate attributeName="d" calcMode="discrete" dur="{(36+i)/24}s"
 values="{";".join(poses)}" repeatCount="indefinite"/></path></g></g>""")
    return "".join(parts)+"</g>"
