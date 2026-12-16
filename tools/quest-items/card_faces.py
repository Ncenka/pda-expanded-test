"""Playing card faces for the deck picture (remade.py cards()): python card_faces.py. Writes reports/pda-items/gd/textures_hd/card_*.png."""
import os
from PIL import Image,ImageDraw,ImageFont
OUT=os.path.dirname(os.path.abspath(__file__))+'/../../../../reports/pda-items/gd/textures_hd/'
W,H=496,720; PAPER=(206,196,170)
def font(n,s): return ImageFont.truetype('C:/Windows/Fonts/'+n,s)
SUIT={'S':('♠',(22,20,20)),'H':('♥',(170,24,24)),'C':('♣',(22,20,20)),'D':('♦',(170,24,24))}
os.makedirs(OUT,exist_ok=True)
for name in ('AS','KH','QC','JD'):
    rank,(sym,col)=name[0],SUIT[name[1]]
    i=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(i)
    corner=Image.new('RGBA',(150,300),(0,0,0,0)); c=ImageDraw.Draw(corner)
    c.text((75,70),rank,font=font('georgiab.ttf',150),fill=col,anchor='mm'); c.text((75,210),sym,font=font('seguisym.ttf',140),fill=col,anchor='mm')
    i.paste(corner,(6,6),corner); r=corner.rotate(180); i.paste(r,(W-156,H-306),r)
    if rank=='A': d.text((W//2,H//2),sym,font=font('seguisym.ttf',330),fill=col,anchor='mm')
    else:
        d.rectangle((150,120,W-150,H-120),outline=col,width=9,fill=(190,150,70))
        d.text((W//2,H//2-70),rank,font=font('georgiab.ttf',210),fill=col,anchor='mm'); d.text((W//2,H//2+120),sym,font=font('seguisym.ttf',170),fill=col,anchor='mm')
    i.save(OUT+'card_%s.png'%name)
i=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(i); d.rectangle((34,34,W-34,H-34),fill=(120,18,18))
for k in range(-H,W+H,44):
    d.line((k,34,k+H,H-34),fill=(176,70,56),width=5); d.line((k,H-34,k+H,34),fill=(176,70,56),width=5)
d.rectangle((0,0,W,33),fill=PAPER); d.rectangle((0,H-34,W,H),fill=PAPER); d.rectangle((0,0,33,H),fill=PAPER); d.rectangle((W-34,0,W,H),fill=PAPER)
d.rectangle((60,60,W-60,H-60),outline=PAPER,width=8); i.save(OUT+'card_back.png')
# the flat battery's label (review.py inscription())
i=Image.new('RGB',(640,320),(196,184,150)); d=ImageDraw.Draw(i)
d.rectangle((14,14,626,306),outline=(96,26,18),width=12); d.rectangle((14,14,626,100),fill=(96,26,18))
d.text((320,58),'БАТАРЕЯ',font=font('arialbd.ttf',66),fill=(226,214,180),anchor='mm')
d.text((320,172),'3336Л   4,5 В',font=font('arialbd.ttf',84),fill=(28,22,18),anchor='mm')
d.text((320,260),'СДЕЛАНО В СССР',font=font('arialbd.ttf',42),fill=(96,26,18),anchor='mm')
i.save(OUT+'battery_label.png')
