"""Worn paper labels of the cleaning kits (kits.py): python kit_labels.py. Writes reports/pda-items/gd/textures_hd/kit_*.png."""
import os,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
OUT=os.path.dirname(os.path.abspath(__file__))+'/../../../../reports/pda-items/gd/textures_hd/'
os.makedirs(OUT,exist_ok=True)
def font(n,s): return ImageFont.truetype('C:/Windows/Fonts/'+n,s)
def noise(w,h,cell,seed):
    r=random.Random(seed); sm=Image.new('L',(w//cell+2,h//cell+2)); sm.putdata([r.randrange(256) for _ in range(sm.width*sm.height)])
    return sm.resize((w,h),Image.BICUBIC)
def worn(im,seed,paper):
    w,h=im.size; r=random.Random(seed)
    for cell,col,cut,k in ((90,(92,62,28),128,2.2),(28,(60,42,22),150,2.0),(7,(45,32,20),176,2.5),(40,paper,165,2.4)):
        m=noise(w,h,cell,seed+cell).point(lambda v:max(0,min(210,int((v-cut)*k)))); im=Image.composite(Image.new('RGB',(w,h),col),im,m)
    d=ImageDraw.Draw(im,'RGBA')
    for _ in range(3):                                                      # oil rings and drips
        x,y,q=r.randrange(w),r.randrange(h),r.randrange(h//6,h//2); d.ellipse((x-q,y-q,x+q,y+q),fill=(70,45,10,55),outline=(55,32,8,110),width=4)
    for _ in range(90):
        x,y=r.randrange(w),r.randrange(h); d.line((x,y,x+r.randrange(-60,60),y+r.randrange(-14,14)),fill=(*paper,r.randrange(70,190)),width=r.choice((1,1,2)))
    edge=Image.new('L',(w,h),255); ImageDraw.Draw(edge).rectangle((18,18,w-19,h-19),fill=0); edge=edge.filter(ImageFilter.GaussianBlur(14))
    return Image.composite(Image.new('RGB',(w,h),(74,52,28)),im,ImageChops.multiply(edge,noise(w,h,22,seed+1).point(lambda v:min(255,v*2))))
P=(168,148,108); INK=(36,28,22)
i=Image.new('RGB',(1024,384),P); d=ImageDraw.Draw(i); d.rectangle((26,26,997,357),outline=INK,width=6)
d.text((512,96),'ПРИНАДЛЕЖНОСТЬ ДЛЯ ЧИСТКИ',font=font('arialbd.ttf',52),fill=INK,anchor='mm')
d.text((512,160),'СТРЕЛКОВОГО ОРУЖИЯ',font=font('arialbd.ttf',52),fill=INK,anchor='mm'); d.line((60,204,964,204),fill=INK,width=4)
for k,t in enumerate(('1. Шомпол свинтить полностью.','2. Ёрш вводить со стороны патронника.','3. После чистки ствол смазать.')):
    d.text((70,226+k*40),t,font=font('arial.ttf',32),fill=INK)
d.text((950,330),'ГОСТ 1967',font=font('cour.ttf',30),fill=(120,30,20),anchor='rm')
worn(i,7,P).save(OUT+'kit_sheet.png')
i=Image.new('RGB',(512,256),P); d=ImageDraw.Draw(i); d.rectangle((0,0,511,44),fill=(96,32,22)); d.rectangle((0,212,511,255),fill=(96,32,22))
d.text((256,100),'МАСЛО',font=font('arialbd.ttf',74),fill=INK,anchor='mm'); d.text((256,166),'РУЖЕЙНОЕ  РЖ',font=font('arialbd.ttf',38),fill=INK,anchor='mm')
worn(i,23,P).save(OUT+'kit_oil.png')
