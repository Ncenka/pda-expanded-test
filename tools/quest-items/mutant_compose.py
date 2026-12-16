"""Mutant hunt pictures in the look of HD PDA Icons: cut-outs (mutant_portraits.py) over blurred game locations, then its painted
finish. The poltergeist is lightning in a room (poltergeist.py). Species that HD PDA Icons already shows take its picture as it is (REUSE). Writes reports/pda-items/mut/final/<species>.png.
python mutant_compose.py [species ...]"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); want=sys.argv[1:]; sys.argv=sys.argv[:1]
sys.path.insert(0,HERE+'/..')
import compose as C; from compose import *   # changes to reports/pda-hd; locations are upscaled once and cached there
MUT=HERE+'/../../../../reports/pda-items/mut/'; FINAL=MUT+'final/'; os.makedirs(FINAL,exist_ok=True)
C.cutout=lambda n:(lambda a:(a[...,:3],a[...,3:]/255))(cv2.imread(f'{MUT}cut/{n}.png',-1).astype(np.float32))
# species: the HD PDA Icons picture that shows it
REUSE={'bloodsucker':'ui_inGame2_Ohota_na_Krovososov','burer':'ui_icons_burer16',
'snork':'ui_icons_face_snork5','zombie':'ui_icons_zombied21'}
BROWN,GREY,DARK='ui_inGame2_Ohota_na_Krovososov','ui_icons_controller_face9','ui_icons_face_controller4'
# species: background (location, centre x, y, width, blur), picture whose colours it follows, how far, cut-out settings
NEW={
'chimera':(('red_forest',.4,.4,.6,4),BROWN,.45,dict(expo=1.05)),
'controller':(('cordon',.45,.5,.85,1.5),GREY,.1,dict(dx=25,dy=20,scale=1.22,expo=1.15)),   # a village road: the quests lead to villages
'boar':(('cordon',.5,.45,.7,3),BROWN,.6,{}),
'dog':(('garbage',.5,.45,.7,3),GREY,.6,dict(flip=True)),
'pseudodog':(('dark_valley',.5,.4,.7,3),BROWN,.6,dict(expo=1.4)),
'flesh':(('great_swamp',.4,.4,.7,3),BROWN,.75,dict(flip=True)),
'gigant':(('army_warehouses',.5,.4,.7,3),GREY,.6,{}),
'psysucker':(('agroprom_underground',.72,.5,.5,4,True),DARK,.6,dict(expo=1.1)),
'lurker':(('red_forest',.4,.4,.6,3.5),BROWN,.7,dict(flip=True,expo=1.1)),
'cat':(('limansk',.5,.45,.7,3),GREY,.5,{}),
'fracture':(('yantar',.5,.5,.8,3),BROWN,.5,dict(flip=True,expo=1.1)),
'tushkano':('tushkano_yard',BROWN,.3,dict(expo=1.5)),
'karlik':(('lab_x19',.5,.55,.8,3.5),DARK,.5,dict(expo=1.6,flip=True))}
for n,id_ in REUSE.items():
    if not want or n in want: cv2.imwrite(FINAL+n+'.png',cv2.imread(OUT+id_+'.png'))
import shutil; shutil.copyfile(R+'cut/controller_face.png',MUT+'cut/controller.png')   # HD PDA Icons' controller cut-out
for n,(bg,ref,k,a) in NEW.items():
    if want and n not in want: continue
    MASK[0]=None; b=like(blur(cv2.imread(f'{MUT}cut/{bg}.png')[...,:3],1.6) if isinstance(bg,str) else loc(*bg),ref,k)
    if n=='controller': b=tone(b,1.6,1.3,.9,1.15,35)   # dusk, or the houses and fences drown
    i=finish(over(b,n,**a)); cv2.imwrite(FINAL+n+'.png',art(i,ref,pal=.25))
if not want or 'poltergeist' in want:   # no body: it cannot be seen. poltergeist.py renders the room and the lightning
    a=cv2.imread(f'{MUT}cut/poltergeist_room.png')[...,:3].astype(np.float32)
    hi=np.clip((a-60)*1.3,0,255)
    for sig,k in ((3,.6),(14,.9),(55,1.3)):                                                  # glow round the bolts
        g=np.clip(cv2.GaussianBlur(hi,(0,0),sig)*k*np.array((1.2,.82,.9),np.float32),0,255); a=255-(255-a)*(255-g)/255
    a=cv2.resize(a.astype(np.uint8),(1008,572),interpolation=cv2.INTER_CUBIC)
    MASK[0]=None; cv2.imwrite(FINAL+'poltergeist.png',art(cv2.resize(a,(504,286),interpolation=cv2.INTER_AREA),DARK,brush=2,pal=0,pop=1.05,ink=.2,smooth=0))
names=[*REUSE,*NEW,'poltergeist']; t=[cv2.resize(cv2.imread(FINAL+n+'.png'),(504,286),interpolation=cv2.INTER_AREA) for n in names if os.path.exists(FINAL+n+'.png')]
t+=[t[0]*0]*(-len(t)%4); cv2.imwrite(MUT+'sheet.png',np.vstack([np.hstack([cv2.copyMakeBorder(q,3,3,3,3,cv2.BORDER_CONSTANT) for q in t[j:j+4]]) for j in range(0,len(t),4)]))
print(len(names),'species')
