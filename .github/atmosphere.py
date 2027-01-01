"""Shared lighting, skies and precipitation for all three Hanoi panels."""
from math import sin
from random import Random
from PIL import ImageDraw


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
        self.wind=min(4,int(current["wind_speed_10m"]/6))
        self.clear=self.weather in ("Clear","Mostly clear","Partly cloudy")
        self.wet=self.weather in ("Rain","Storm","Snow")
        self.top,self.low=((36,88,133),(255,212,151)) if self.day else ((11,16,40),(155,90,118))
        if not self.clear:
            self.top,self.low=((64,85,110),(196,196,186)) if self.day else ((12,20,42),(199,115,120))
        if self.wet:
            self.top,self.low=((48,66,90),(155,167,177)) if self.day else ((10,15,30),(91,86,117))
        self.title=f'Hanoi · {self.weather} · {self.temp}°C'

    def sky(self,im,horizon,sun):
        r=Random(12)
        d=ImageDraw.Draw(im)
        w,h=im.size
        for y in range(h):
            t=y/horizon if y<horizon else .82-(y-horizon)/(h-horizon)
            d.line((0,y,w,y),mix(self.top,self.low,max(0,t)**1.48))
        if not self.day and self.clear:
            for _ in range(175):
                x,y=r.randrange(w),r.randrange(int(horizon*.68))
                d.point((x,y),r.choice(["#f5d9ba","#857c94","#686283"]))
                if r.random()<.05:
                    d.line((x,y-1,x,y+1),"#ebced5")
                    d.line((x-1,y,x+1,y),"#ebced5")
        if self.clear:
            cx,cy,radius=sun
            for y in range(max(0,cy-4*radius),min(h,cy+4*radius)):
                for x in range(max(0,cx-4*radius),min(w,cx+4*radius)):
                    dist=((x-cx)**2+(y-cy)**2)**.5/radius
                    if dist<4:
                        base=im.getpixel((x,y))
                        tint=mix(base[:3],(255,195,133),.83*(1-dist/4)**2)
                        d.point((x,y),tint)
                    if dist<=1 and (self.day or (x-cx-.47*radius)**2+(y-cy+.35*radius)**2>.85*radius**2):
                        d.point((x,y),"#fff0c5")
        # Long ragged cloud banks, backlit along the lower edge.
        count={"Clear":3,"Mostly clear":6,"Partly cloudy":11}.get(self.weather,21)
        for _ in range(count):
            x,y=r.randrange(w),r.randint(int(horizon*.10),int(horizon*.72))
            width=r.randrange(24,104)
            height=max(2,int(horizon*r.uniform(.022,.085)))
            tint=mix(self.top,self.low,min(1,y/horizon+.08))
            for j in range(5):
                mid=x+r.randint(-width,width)
                rad=r.randint(12,width)
                high=r.randrange(1,height+1)
                for k in range(high):
                    edge=round(rad*((high-k)/high)**.4)
                    # Narrow underlighting against the softer cloud body.
                    col=mix(tint,self.low,.22 if k==0 else .11*(1-k/high)**2)
                    d.line((mid-edge,y-k,mid+edge,y-k),col)
                if high>4:
                    d.line((mid-rad-6,y+2,mid-rad//2,y+2),mix(tint,self.low,.2))
                    d.line((mid+3,y+4,mid+rad+13,y+4),mix(tint,self.low,.14))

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
