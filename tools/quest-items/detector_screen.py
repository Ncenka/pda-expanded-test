"""Draws art/detector_screen.png, the scan on the detector prototype's display (models.py, rioc_ecolog_item): layered terrain
wireframes with hot spots, a depth column, scales and small text. python detector_screen.py"""
import os,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,S=1860,850,2; rng=np.random.default_rng(7)
im=Image.new('RGB',(W*S,H*S),(4,16,34)); d=ImageDraw.Draw(im)
F=lambda n,b=False:ImageFont.truetype('C:/Windows/Fonts/'+('consolab.ttf' if b else 'consola.ttf'),n*S)
def line(p,c,w=1): d.line([(x*S,y*S) for x,y in p],fill=c,width=int(w*S),joint='curve')
def text(x,y,t,n=20,c=(120,215,225),b=False): d.text((x*S,y*S),t,font=F(n,b),fill=c)
for x in range(0,W,62): line([(x,0),(x,H)],(7,26,48))
for y in range(0,H,62): line([(0,y),(W,y)],(7,26,48))
N=44; g=np.linspace(-1,1,N); X,Y=np.meshgrid(g,g)
def hills(seed,n,amp):
    r=np.random.default_rng(seed); Z=np.zeros_like(X)
    for _ in range(n): a,b=r.uniform(-.75,.75,2); s=r.uniform(.12,.34); Z+=r.uniform(.3,1)*np.exp(-((X-a)**2+(Y-b)**2)/(2*s*s))
    return Z/Z.max()*amp
def layer(cy,Z,lo,hi,hot=None):
    px=690+X*400-Y*190; py=cy+Y*86+X*46-Z; top=Z.max() or 1
    for j in range(N-1):                                  # back to front, filled cells hide what lies behind
        for i in range(N-1):
            q=[(px[j,i],py[j,i]),(px[j,i+1],py[j,i+1]),(px[j+1,i+1],py[j+1,i+1]),(px[j+1,i],py[j+1,i])]; t=float(Z[j,i]/top)
            col=tuple(int(a+(b-a)*t) for a,b in zip(lo,hi)); fill=tuple(int(c*.2+k) for c,k in zip(col,(2,8,18)))
            if hot is not None and hot[j,i]>.3: h=min(1,hot[j,i]); fill=tuple(int(f+(c-f)*h) for f,c in zip(fill,(95,175,255)))
            d.polygon([(x*S,y*S) for x,y in q],fill=fill,outline=col)
layer(690,hills(3,9,60),(10,92,104),(60,215,205)); layer(560,hills(5,10,80),(12,100,120),(70,225,215))
layer(400,hills(11,14,185),(14,96,128),(110,225,235),hills(21,7,1.)**1.6)
text(50,40,'ДЕТЕКТОР АНОМАЛИЙ',38,(170,235,240),True); text(50,88,'ПРОТОТИП  № 03',24); text(50,120,'СКАН: 3 СЛОЯ   ШАГ 0.5 М',22,(80,165,185))
line([(40,30),(470,30)],(50,140,160),2); line([(40,156),(470,156)],(50,140,160),2)
for x,y,a,b in ((1120,300,'A-1','4.2 мЗв'),(1130,545,'B-2','0.8 мЗв'),(1130,690,'C-3','0.3 мЗв')): line([(x-70,y+26),(x-12,y+12)],(70,180,190),1.5); text(x,y,a,24,(170,235,240),True); text(x,y+28,b,20)
for k in range(7): text(50,640+k*24,f'{rng.integers(10,99)}.{rng.integers(100,999)}  {rng.integers(100,999)}',18,(70,150,170))
x0,x1,y0,y1=1480,1700,110,730                            # depth column, an isometric prism of wavy strata
for y in range(y0,y1):
    t=(y-y0)/(y1-y0); c=.5+.5*math.sin(t*21+2*math.sin(t*7)); base=np.array((20,80,130))*(1-t)+np.array((20,40,110))*t; col=base+(np.array((70,235,215))-base)*c*(1-.55*t)
    for a,b,s,k in ((x0,(x0+x1)/2,1,.75),((x0+x1)/2,x1,-1,1.)):
        yy=y+(45 if s<0 else 0); d.line([(a*S,(y+(0 if s>0 else 45))*S),(b*S,(y+(45 if s>0 else 0))*S)],fill=tuple(int(v*k) for v in col),width=3*S)
d.polygon([(p*S,q*S) for p,q in ((x0,y0),((x0+x1)/2,y0-45),(x1,y0),((x0+x1)/2,y0+45))],fill=(60,190,190),outline=(150,240,240))
for k in range(32): y=y0+k*20; line([(1410 if k%4 else 1390,y),(1432,y)],(90,200,210),2)
for k in range(0,32,8): text(1330,y0+k*20-11,f'-{k*2:02d}',20)
text(1480,30,'ГЛУБИНА, М',22,(150,225,235),True); text(1480,795,'СИГНАЛ  87 %',22)
line([(1300,60),(1300,800)],(30,90,115),2); d.rectangle([12*S,12*S,(W-12)*S,(H-12)*S],outline=(30,100,125),width=3*S)
im=im.resize((W,H),Image.LANCZOS); a=np.asarray(im,float); gl=np.asarray(im.filter(ImageFilter.GaussianBlur(9)),float)
Image.fromarray(np.clip(a+gl*.55,0,255).astype('uint8')).save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'art/detector_screen.png'))
