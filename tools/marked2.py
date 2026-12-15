"""Pictures Expand marked on 2026-12-16 (12 notes on the sheet of 1.0.0 of HD PDA Icons Overhaul): pictures he supplied, the Sakharov portrait, the faction
patches, redrawn compasses, a vault door, a Swiss knife... Same output as compose.py: <work>/render/comp/<id>.png (664x376).
python marked2.py [id part ...]. Supplied pictures live in <work>/given (kept as they are, only scaled)."""
import sys
from compose import *
GIVEN=WORK+'given/'; P2={}; ART2={}; TOP2={}
def pic2(id_,art=None):   # art: arguments of compose.art(), None = the picture is finished (painting done inside)
    def d(f): P2[id_]=f; ART2[id_]=art; return f
    return d
def top2(id_):
    def d(f): TOP2[id_]=f; return f
    return d
def cover(i,w=W,h=H):
    """Scale to fill w x h, the overflow is cut off equally on both sides."""
    k=max(w/i.shape[1],h/i.shape[0]); i=cv2.resize(i,(round(i.shape[1]*k),round(i.shape[0]*k)),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    y,x=(i.shape[0]-h)//2,(i.shape[1]-w)//2; return i[y:y+h,x:x+w]
def given(n): return cover(cv2.imread(GIVEN+n+'.png'))
# finished pictures from Expand, as they are
for k,n in((K+'Otryad_Skat','skat_emblem'),(K+'Evakuatsiya','evacuation'),(K+'PD_WishfulThinking','monolith_gap')): P2[k]=(lambda n=n: given(n)); ART2[k]=None
# faction patches: the 12 cells of Expand's sheet, the painted look only lightly
PATCH=('freedom','dolg','killer','stalker','bandit','csky','monolith','army','ecolog','renegade','greh','isg')
CX=(6,488,970); CY=(7,277,549,820); CW,CH=470,259
def patch(n):
    i=cv2.imread(GIVEN+'patches.png'); r,c=divmod(PATCH.index(n),3); x,y=CX[c]+3,CY[r]+3; return cover(i[y:y+CH-6,x:x+CW-6])
for n in PATCH: P2['ui_icon_news_trx_'+n]=(lambda n=n: patch(n)); ART2['ui_icon_news_trx_'+n]=dict(brush=2,ink=.12,pal=0,pop=1.,smooth=0)
# Sakharov: his own model (visual of yan_stalker_sakharov), like the other task portraits
P2['ui_iconsNpc_ucheniy_2']=lambda: finish(over(like(blur(tex('crete/crete_beton_dirt_01',.9),4),'ui_iconsNpc_ucheniy_2',.7),'sakharov_task',scale=1.15)); ART2['ui_iconsNpc_ucheniy_2']={}

# ---------- touch-ups on the old pictures (Expand, 2026-12-16: "fix what I marked, don't rebuild"): details are drawn over the old picture ----------
from sheet import rendered,TINT,paint
def base(k):
    """The picture as it was before: compose.py picture, item render or upscale, 664x376."""
    v=man[k]
    if k in P: MASK[0]=None; i=P[k](); return art(i,k,**ART.get(k,{}))
    f=rendered(k)
    if f:
        o=cv2.imread(f); src=cv2.imread(f"in/{v['n']}.png")[16:-16,16:-16]; mask=cv2.imread(f.replace('/items/','/masks/'),-1)[...,3]/255.
        return paint(o,src,mask,TINT.get(k,.45),1.45)
    return cv2.resize(cv2.imread(f"out/{v['n']}.png")[64:-64,64:-64],(W,H),interpolation=cv2.INTER_AREA)
def comp_(img,layer,alpha):
    a=alpha[...,None] if alpha.ndim==2 else alpha; return np.asarray(img,np.float32)*(1-a)+layer*a
def unit(p0,p1): d=np.array(p1,np.float32)-np.array(p0,np.float32); d/=np.hypot(*d); return d,np.array((-d[1],d[0]),np.float32)
def ball(img,c,r,col=(150,152,156)):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot(x-c[0],y-c[1])/r; a=np.clip((1-d)*r,0,1); h=np.hypot(x-c[0]+r*.35,y-c[1]+r*.4)/r
    v=np.clip(1.1-.75*d+.9*np.clip(1-h*2.2,0,1),0,1.25)[...,None]; lay=np.array(col,np.float32)*v*.8+40*np.clip(1-h*2.2,0,1)[...,None]
    sh=np.clip(1-np.hypot(x-c[0]-r*.5,y-c[1]-r*.6)/(r*1.4),0,1)*.35; img=np.asarray(img,np.float32)*(1-sh)[...,None]; return comp_(img,lay,a)
def steel_bar(img,p0,p1,w0=13,w1=9,collars=(.22,),S=3):
    """A round steel handle drawn from coordinates: shadow, body, bright edge on the lit side, dark edge on the other, collars."""
    h,w=img.shape[:2]; d,n=unit(p0,p1); p0=np.array(p0,np.float32); p1=np.array(p1,np.float32)
    if n[1]>0: n=-n   # n points to the lit (upper) side
    def poly(t0,t1,o0,o1,wk=1.):   # band between offsets o0..o1 (fractions of the half width) from t0 to t1
        pts=[]
        for t,o in((t0,o0),(t1,o0),(t1,o1),(t0,o1)):
            c=p0+(p1-p0)*t; hw=(w0+(w1-w0)*t)/2*wk; pts.append((c+n*o*hw)*S)
        return np.int32(pts)
    def layer(polys,col):
        m=np.zeros((h*S,w*S),np.uint8)
        for q in polys: cv2.fillPoly(m,[q],255,cv2.LINE_AA)
        return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    body=layer([poly(0,1,-1,1)],0); sh=cv2.GaussianBlur(np.roll(np.roll(body,5,0),4,1),(0,0),2.2)*.45
    out=np.asarray(img,np.float32)*(1-sh)[...,None]
    out=comp_(out,np.array((26,26,30),np.float32),layer([poly(0,1,-1.12,1.12)],0))   # dark outline
    out=comp_(out,np.array((120,122,128),np.float32),body)
    out=comp_(out,np.array((196,200,206),np.float32),layer([poly(0,1,.05,.62)],0))     # lit half
    out=comp_(out,np.array((238,240,244),np.float32),layer([poly(0,1,.35,.52)],0))     # highlight line
    out=comp_(out,np.array((62,62,68),np.float32),layer([poly(0,1,-.95,-.45)],0))      # shaded half
    for t in collars:
        a=p0+(p1-p0)*t; b=a+d*9; q=lambda o0,o1,wk: np.int32([c for c in ((a+n*o0*(w0*wk/2))*S,(b+n*o0*(w0*wk/2))*S,(b+n*o1*(w0*wk/2))*S,(a+n*o1*(w0*wk/2))*S)])
        out=comp_(out,np.array((24,24,28),np.float32),layer([q(-1.45,1.45,1)],0)); out=comp_(out,np.array((150,153,158),np.float32),layer([q(-1.3,1.3,1)],0)); out=comp_(out,np.array((230,232,236),np.float32),layer([q(.3,.9,1)],0))
    return out
@pic2(K+'Laboratoriya_X8')
def _():   # the vault door of the old picture; its four handle bars (thin smears, not in line) are painted out and drawn again as two straight steel bars crossing at the hub
    o=base(K+'Laboratoriya_X8'); c=np.float32((340,185)); m=np.zeros((H,W),np.uint8)
    for p0,p1 in(((312,128),(262,-5)),((402,163),(595,92)),((277,229),(84,302)),((366,246),(428,376))): cv2.line(m,p0,p1,255,19)   # the old bars
    hub=np.zeros((H,W),np.uint8); cv2.ellipse(hub,(340,185),(64,61),0,0,360,255,-1); m[hub>0]=0
    i=cv2.inpaint(o,m,6,cv2.INPAINT_TELEA).astype(np.float32)
    d1=np.float32((.925,-.377)); d1/=np.hypot(*d1); d2=np.float32((.400,.917)); d2-=d1*(d2@d1); d2/=np.hypot(*d2)   # the two bars are perpendicular through the hub centre
    for d,t0,t1 in((d1,50,272),(-d1,50,280),(-d2,50,240),(d2,50,240)): i=steel_bar(i,c+d*t0,c+d*t1,13,10,(.25,.6))
    for d,t in((d1,272),(-d1,280)): i=ball(i,tuple(c+d*t),11)
    hm=cv2.GaussianBlur(hub.astype(np.float32)/255,(0,0),1.5)[...,None]; i=i*(1-hm)+o*hm   # the old hub stays on top of the bars
    return np.clip(i,0,255).round().astype(np.uint8)
def strokes(img,mask,n,L=(9,20),ang=50,sigma=7.,dark=.5,light=.35,seed=1,width=1):
    """Short thin strokes (leaflets, blades) over the masked area, turned about `ang` degrees off the local structure direction of the picture;
    a dark line with a lighter one beside it. S=3 supersampling."""
    f=np.asarray(img,np.float32); S=3; h,w=mask.shape; g=cv2.GaussianBlur(f.mean(2),(0,0),1.5); gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)
    jxx,jxy,jyy=[cv2.GaussianBlur(q,(0,0),sigma) for q in(gx*gx,gx*gy,gy*gy)]; th=.5*np.arctan2(2*jxy,jxx-jyy)+np.pi/2   # structure direction
    rnd=np.random.default_rng(seed); ys,xs=np.nonzero(mask>.5); sel=rnd.choice(len(ys),min(n,len(ys)),replace=False)
    D=np.zeros((h*S,w*S),np.float32); Lt=np.zeros((h*S,w*S),np.float32)
    for j in sel:
        x,y=xs[j],ys[j]; a=th[y,x]+np.deg2rad(ang*rnd.choice((-1,1))+rnd.uniform(-14,14)); l=rnd.uniform(*L)*(.6+.4*mask[y,x]); c,sn=np.cos(a),np.sin(a)
        mid=np.array((x,y))+rnd.uniform(-.5,.5,2); p0=(mid-np.array((c,sn))*l/2)*S; p1=(mid+np.array((c,sn))*l/2)*S
        cv2.line(D,tuple(np.int32(p0)),tuple(np.int32(p1)),1.,max(1,round(width*S*.7)),cv2.LINE_AA); o=np.array((-sn,c))*1.1*S
        cv2.line(Lt,tuple(np.int32(p0-o)),tuple(np.int32(p1-o)),1.,max(1,round(width*S*.5)),cv2.LINE_AA)
    D=cv2.resize(D,(w,h),interpolation=cv2.INTER_AREA); Lt=cv2.resize(Lt,(w,h),interpolation=cv2.INTER_AREA)
    out=f*(1-dark*np.clip(D*1.6,0,1))[...,None]; return np.clip(out*(1+light*np.clip(Lt*1.6,0,1)[...,None]),0,255)
@pic2(K+'Oazis')
def _():   # palms of the old picture, with leaflet lines on the fronds and ring lines on the trunks
    i=base(K+'Oazis').astype(np.float32); b,g,r=i[...,0],i[...,1],i[...,2]
    green=cv2.GaussianBlur(np.clip((g-np.maximum(r,b)-30)/30,0,1),(0,0),1.)*(g<215)
    i=strokes(i,green,2300,(10,22),34,7.,.62,.6,1,1.35)
    for pts,w_ in(([(172,150),(188,215),(208,285)],12),([(408,0),(426,75),(448,190)],10),([(528,90),(525,200),(516,330)],11),([(306,100),(322,150),(334,205)],9)):   # ring lines across the trunks
        P_=np.float32(pts); t=np.linspace(0,len(P_)-1,200); c=np.stack([np.interp(t,range(len(P_)),P_[:,k]) for k in(0,1)],1)
        for q in range(2,len(c)-2,6):
            d=c[q+1]-c[q-1]; d/=np.hypot(*d); nn=np.array((-d[1],d[0])); a_=c[q]-nn*w_*.5; b_=c[q]+nn*w_*.5+d*1.5
            ov=np.zeros((H,W),np.float32); cv2.line(ov,tuple(np.int32(a_)),tuple(np.int32(b_)),1.,1,cv2.LINE_AA); i=i*(1-.32*ov)[...,None]
    return np.clip(i,0,255).round().astype(np.uint8)
def dial_H(c,a,b,ang=0.,p=.12):
    """Homography from the dial plane (unit circle, y down, north = -y) to the picture: perspective along the minor axis (far side = -y),
    then the projected circle is fitted to the ellipse of the old picture (centre c, half axes a, b, major axis at ang degrees)."""
    M0=np.float64([[1,0,0],[0,1,0],[0,-p,1]]); t=np.linspace(0,2*np.pi,720); q=M0@np.stack([np.cos(t),np.sin(t),np.ones_like(t)]); q=q[:2]/q[2]
    x0,x1,y0,y1=q[0].min(),q[0].max(),q[1].min(),q[1].max(); T=np.float64([[1,0,-(x0+x1)/2],[0,1,-(y0+y1)/2],[0,0,1]]); S=np.diag([2*a/(x1-x0),2*b/(y1-y0),1.])
    r=np.deg2rad(ang); R=np.float64([[np.cos(r),-np.sin(r),c[0]],[np.sin(r),np.cos(r),c[1]],[0,0,1]]); return R@S@T@M0
def to_img(Hm,pts): p=Hm@np.vstack([np.float64(pts).T,np.ones(len(pts))]); return (p[:2]/p[2]).T
def to_plane(Hm,pts): return to_img(np.linalg.inv(Hm),pts)
def plane_layer(Hm,draw,PR=600):
    """Draws on the dial plane with PIL (canvas 2PR, radius 1 = PR px, origin in the middle) and warps it onto the picture: RGBA float, straight alpha."""
    pl=Image.new('RGBA',(2*PR,2*PR),(0,0,0,0)); draw(ImageDraw.Draw(pl),pl,PR)
    A=np.float64([[1/PR,0,-1],[0,1/PR,-1],[0,0,1]]); Hp=Hm@A; S=3; Hs=np.diag([S,S,1.])@Hp
    big_=cv2.warpPerspective(np.array(pl).astype(np.float32),Hs,(W*S,H*S),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR)
    pm=big_[...,:3]*big_[...,3:]/255; pm=cv2.resize(pm,(W,H),interpolation=cv2.INTER_AREA); al=cv2.resize(big_[...,3],(W,H),interpolation=cv2.INTER_AREA)/255
    col=pm/np.maximum(al[...,None],1e-4); return np.dstack([col[...,2],col[...,1],col[...,0]]),np.clip(al,0,1)   # BGR
def card(ink,red,ticks=((.86,1.,5,3,6),),ring=None,letters=(.6,.2),font='arialbd.ttf',north=0.,tri=None):
    """Compass card on the plane: ticks (r0, r1 of the short ticks, step deg, width, width of every 3rd), rings, N E S W lying flat on the dial."""
    def f(d,pl,PR):
        def pt(deg,r): t=np.deg2rad(deg); return (PR+np.sin(t)*r*PR,PR-np.cos(t)*r*PR)
        for r0,r1,step,w,wb in ticks:
            for k in range(int(360/step)):
                big_=k%(30//step)==0; rr=r0-(r1-r0)*.6 if big_ else r0
                d.line([pt(north+k*step,rr),pt(north+k*step,r1)],fill=ink+(255,),width=wb if big_ else w)
        for r_,w in (ring or ()): d.ellipse([PR-r_*PR,PR-r_*PR,PR+r_*PR,PR+r_*PR],outline=ink+(255,),width=w)
        if tri: d.polygon([pt(north,tri[0]),pt(north-tri[2],tri[1]),pt(north+tri[2],tri[1])],fill=red+(255,))
        F=ImageFont.truetype('C:/Windows/Fonts/'+font,int(letters[1]*PR))
        for k,t in enumerate('NESW'):
            T=Image.new('RGBA',(int(.5*PR),int(.5*PR)),(0,0,0,0)); ImageDraw.Draw(T).text((T.width/2,T.height/2),t,font=F,fill=(red if k==0 else ink)+(255,),anchor='mm')
            T=T.rotate(-(north+90*k),resample=Image.BICUBIC)   # letters read from the centre, as printed on a card
            x,y=pt(north+90*k,letters[0]); pl.alpha_composite(T,(int(x-T.width/2),int(y-T.height/2)))
    return f
def dial_mask(Hm,r0=0,r1=1.):
    yy,xx=np.mgrid[0:H,0:W]; q=to_plane(Hm,np.stack([xx.ravel(),yy.ravel()],1)); r=np.hypot(q[:,0],q[:,1]).reshape(H,W); return (r>=r0)&(r<=r1),r
@pic2(K+'Polucheni_koordinaty_taynika')
def _():   # compass: the smudged marks of the dark dial are painted over; ticks and N E S W are drawn on the dial plane in the perspective of the old tick ring; needle and luminous dots stay on top
    i=base(K+'Polucheni_koordinaty_taynika').astype(np.float32); b,g,r=i[...,0],i[...,1],i[...,2]; Hm=dial_H((340,173.5),172,111.5,0,.10)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.abs((xx-195)*(100-258)-(yy-258)*(482-195))/np.hypot(482-195,100-258)
    keep=(((np.minimum(np.minimum(b,g),r)>140)|((r>160)&(g<120)&(b<120)))&(d<46))   # needle and its red tip
    n_,lab,st,_=cv2.connectedComponentsWithStats(keep.astype(np.uint8)); keep=np.isin(lab,1+np.nonzero(st[1:,4]>150)[0])   # specks near the needle are not part of it
    keep=cv2.GaussianBlur(cv2.dilate(keep.astype(np.uint8),np.ones((5,5))).astype(np.float32),(0,0),1.)
    band,rr=dial_mask(Hm,.5,1.12); k=cv2.GaussianBlur(band.astype(np.float32),(0,0),2.5)*(1-keep)
    dark=cv2.GaussianBlur(np.minimum(i,40),(0,0),9); i=i*(1-k[...,None])+np.minimum(dark,24)*k[...,None]   # old marks painted over with the dial's black
    gm=cv2.GaussianBlur(cv2.dilate((((((g>r+6)&(g>b+2))|((g>b+25)&(r>b+25)&(i.mean(2)>45)))&dial_mask(Hm,0,1.1)[0])|((i.mean(2)>60)&dial_mask(Hm,.3,.98)[0])).astype(np.uint8),np.ones((11,11))).astype(np.float32),(0,0),2.)*(1-keep); dm=dial_mask(Hm,0,.9)[0]&(i.mean(2)<40); i=i*(1-gm[...,None])+np.median(i[dm],0)*gm[...,None]   # the green blobs of the old picture too
    Hn=dial_H((336,190),172,128,0,.07); print('card centre',to_img(Hn,[(0,0)]))   # card concentric with the case and the needle's pivot, tilt as the case rim
    col,al=plane_layer(Hn,card((214,220,212),(232,64,52),((.9,1.,5,7,12),),((.835,5),),(.68,.19)))
    shade=np.clip(.62+.38*(rr-(-1))/2,0,1) if False else 1.
    al=cv2.GaussianBlur(al,(0,0),.45)*.92*(1-keep); return np.clip(comp_(i,col,al),0,255).round().astype(np.uint8)
@pic2('ui_icon_news_trx_death_report')
def _():   # compass on the papers: the dial face (paper-like folds, smeared needle) is painted again from the old colours; card, ticks and a two-colour needle drawn on the dial plane
    i=base('ui_icon_news_trx_death_report').astype(np.float32); Hm=dial_H((520.4,251.),126.8,100.,25.4,.06)
    # the smeared fold of the notebook between the left page and the compass is painted again: a straight spine, the left page carried to it,
    # the right page as clean paper in shade, its edge straight down to the compass casing (the compass covers the rest)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); S0,S1=np.float32((222,0)),np.float32((384,340)); sd=(S1-S0)/np.hypot(*(S1-S0)); sn=np.float32((sd[1],-sd[0]))   # spine, normal pointing right
    ds=(xx-S0[0])*sn[0]+(yy-S0[1])*sn[1]   # signed distance from the spine (+ = right page)
    E=np.float32([(432,0),(412,90),(394,180),(374,280),(362,376)]); ex=np.interp(yy,E[:,1],E[:,0])
    page=np.clip(ex-xx+.5,0,1)*np.clip(ds+.5,0,1); left=np.clip((ds+75)/20,0,1)*np.clip(.5-ds,0,1)
    out_=~dial_mask(Hm,0,1.32)[0]; page*=out_; left*=out_
    pc=np.median(i[120:260,110:200].reshape(-1,3),0); gr=cv2.GaussianBlur(np.random.default_rng(4).standard_normal((H,W)).astype(np.float32),(0,0),.9)*2.5
    rp=pc[None,None]*(.80+.06*np.clip(ds/120,0,1)-.05*yy/H)[...,None]+gr[...,None]   # the right page leans away: a little darker
    sh_=lambda dx: cv2.warpAffine(i,np.float32([[1,0,dx],[0,1,-.3*dx]]),(W,H),borderMode=cv2.BORDER_REFLECT)   # copy of the page moved along its ruled lines
    i=comp_(i,sh_(110),left)   # the left page's own paper, from further left
    rt=sh_(190)*(.86+.06*np.clip(ds/120,0,1)-.05*yy/H)[...,None]; i=comp_(i,rt,page)   # the right page: the same paper, in shade
    sp=np.exp(-(ds/1.1)**2)*(yy<H)*out_; sh=np.clip(1-ds/14,0,1)*(ds>0)*out_*page   # spine line and the shade on the right page next to it
    i=i*(1-.28*sh)[...,None]; i=comp_(i,np.float32((70,74,80)),sp*.85)
    ed=np.exp(-((xx-ex)/1.)**2)*(ds>0)*out_; i=comp_(i,np.float32((60,62,66)),ed*.6)
    face,rr=dial_mask(Hm,0,.97); f=i.copy(); cr=(f[...,2]>170)&(f[...,1]>160)&(f[...,0]<f[...,2]-30)&face
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); A=np.stack([np.ones(cr.sum()),xx[cr],yy[cr]],1); flat=np.zeros_like(i)
    for ch in range(3): co=np.linalg.lstsq(A,f[...,ch][cr],rcond=None)[0]; flat[...,ch]=co[0]+co[1]*xx+co[2]*yy   # smooth light across the dial
    flat*=(1-.10*np.clip((rr-.85)/.12,0,1))[...,None]; grain=cv2.GaussianBlur(np.random.default_rng(3).standard_normal((H,W)).astype(np.float32),(0,0),.8)*3
    out_=dial_mask(Hm,.985,1.2)[0]&(f.mean(2)>140); out_=cv2.dilate(out_.astype(np.uint8),np.ones((5,5)))*dial_mask(Hm,.985,1.3)[0]   # ivory bulging past the dial's edge: filled from the bezel around it
    i=cv2.inpaint(np.clip(i,0,255).astype(np.uint8),out_.astype(np.uint8)*255,7,cv2.INPAINT_TELEA).astype(np.float32); face=dial_mask(Hm,0,1.)[0]
    fm=cv2.GaussianBlur(face.astype(np.float32),(0,0),1.); i=i*(1-fm[...,None])+(flat+grain[...,None])*fm[...,None]
    # the casing ring around the dial (rough paint and inpaint smears in the old picture) drawn again from the dial's geometry: lip shadow,
    # inner bevel, brushed gunmetal band lit from the upper left, outer bevel, dark edge; it fades into the old casing outside
    q=to_plane(Hm,np.stack([xx.ravel(),yy.ravel()],1)); R_=np.hypot(q[:,0],q[:,1]).reshape(H,W); th=np.arctan2(q[:,0],-q[:,1]).reshape(H,W)
    phi=np.arctan2(yy-251,xx-520.4); Lt=.5+.5*np.cos(phi+np.deg2rad(135)); px=1/100
    st_=lambda r0,r1: np.clip((R_-r0)/px+.5,0,1)*np.clip((r1-R_)/px+.5,0,1)
    brush=1+.06*np.sin(th*23+1)+.05*np.sin(th*57)+.04*np.sin(th*131+2)
    band=np.float32((62,64,68))[None,None]*((.5+.85*Lt)*brush)[...,None]
    ringc=band.copy(); ringc=comp_(ringc,np.float32((14,14,16)),st_(.99,1.035)); ringc=comp_(ringc,np.float32((150,154,160))*(.45+.6*(1-Lt))[...,None],st_(1.035,1.055))
    ringc=comp_(ringc,np.float32((190,194,200))*(.35+.75*Lt)[...,None],st_(1.2,1.222)); ringc=comp_(ringc,np.float32((22,22,25)),st_(1.222,1.25))
    ral=np.clip((R_-.985)/px+.5,0,1)*np.clip((1.285-R_)/.035,0,1); i=comp_(i,ringc,ral)
    ink=(40,40,44); red=(196,44,40)
    col,al=plane_layer(Hm,card(ink,red,((.88,.97,10,5,9),),((.8,4),(.97,3)),(.63,.2),tri=None)); i=comp_(i,col,cv2.GaussianBlur(al,(0,0),.4)*.9)
    # needle: red north half, dark blue south half, lit and shaded halves along its ridge, pivot cap; small shadow on the dial
    nb,nr=to_plane(Hm,[(427,275),(580,217)]); ang=np.degrees(np.arctan2(nr[0]-nb[0],-(nr[1]-nb[1])))
    def needle(sh=0):
        def f_(d,pl,PR):
            def pt(deg,r,off=0): t=np.deg2rad(deg); return (PR+np.sin(t)*r*PR+off,PR-np.cos(t)*r*PR+off)
            o=sh*PR
            if sh: d.polygon([pt(ang,.74,o),pt(ang+90,.085,o),pt(ang+180,.74,o),pt(ang-90,.085,o)],fill=(0,0,0,110)); return
            for half,cl,cd in ((0,(214,54,46),(150,30,28)),(180,(44,58,140),(26,34,90))):
                d.polygon([pt(ang+half,.74),pt(ang+half+90,.085),(PR,PR)],fill=cl+(255,)); d.polygon([pt(ang+half,.74),pt(ang+half-90,.085),(PR,PR)],fill=cd+(255,))
            d.ellipse([PR-.075*PR,PR-.075*PR,PR+.075*PR,PR+.075*PR],fill=(150,150,146,255),outline=(60,60,60,255),width=5); d.ellipse([PR-.035*PR,PR-.05*PR,PR+.01*PR,PR-.005*PR],fill=(225,225,220,255))
        return f_
    col,al=plane_layer(Hm,needle(.035)); i=comp_(i,np.zeros(3,np.float32),cv2.GaussianBlur(al,(0,0),2.))
    col,al=plane_layer(Hm,needle()); i=comp_(i,col,al)
    return np.clip(i,0,255).round().astype(np.uint8)
def aaline(img,pts,col,al,width=1.,S=3):
    """Antialiased polyline composited over img (colour BGR, opacity al)."""
    m=np.zeros((H*S,W*S),np.uint8); cv2.polylines(m,[np.int32(np.float32(pts)*S)],False,255,max(1,round(width*S)),cv2.LINE_AA); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255*al
    return comp_(img,np.array(col,np.float32),m)
@pic2('ui_inGame3_swiss_knife')
def _():   # the old knife; the grey stack of tools on its far side gets the missing seams between the tools
    i=base('ui_inGame3_swiss_knife').astype(np.float32); m=cv2.imread(WORK+'render/masks/swiss_knife.png',-1)[...,3]>127; b,g,r=i[...,0],i[...,1],i[...,2]; red=(r>105)&(r>1.5*g)&(r>1.5*b)
    xs=np.arange(185,470); top=np.array([np.argmax(m[:,x]) for x in xs],np.float32); rd=np.array([np.argmax(red[:,x]) for x in xs],np.float32)
    ft=np.polyfit(xs,top,1); fr=np.polyfit(xs,rd,1); print('knife band',ft,fr)
    for f,x0,x1,dk in((.17,176,498,.95),(.34,168,510,.9),(.51,174,505,.95),(.68,166,508,.9),(.85,186,492,.8)):
        xx=np.array([x0,x1],np.float32); y=np.polyval(ft,xx)*(1-f)+np.polyval(fr,xx)*f
        i=aaline(i,np.stack([xx,y+2.2],1),(215,218,228),.6,1.4);   i=aaline(i,np.stack([xx,y],1),(20,18,24),dk,2.2)
    return np.clip(i,0,255).round().astype(np.uint8)
@pic2(K+'Put_na_plato')
def _():   # the old hill with little bushes and grass drawn on it
    i=base(K+'Put_na_plato').astype(np.float32); f,a=cutout('Put_na_plato'); hill=a[...,0]>.6; rnd=np.random.default_rng(11); S=3
    ys,xs=np.nonzero(hill); 
    def ok(x,y,m=0): return hill[int(y),int(x)] and (y>268 or x<300 or x>600) and y>hill_top[int(x)]+m
    hill_top=np.array([np.argmax(hill[:,x]) if hill[:,x].any() else 999 for x in range(W)])
    layer=np.zeros((H*S,W*S,3),np.float32); al=np.zeros((H*S,W*S),np.float32); sh=np.zeros((H*S,W*S),np.float32)
    def blob(x,y,rx,ry,col,w=1.):
        x0,x1,y0,y1=max(0,int((x-rx-2)*S)),min(W*S,int((x+rx+2)*S)),max(0,int((y-ry-2)*S)),min(H*S,int((y+ry+2)*S))
        if x1<=x0 or y1<=y0: return
        c=np.zeros((y1-y0,x1-x0),np.uint8); cv2.ellipse(c,(int(x*S)-x0,int(y*S)-y0),(max(1,int(rx*S)),max(1,int(ry*S))),0,0,360,255,-1,cv2.LINE_AA); m=c.astype(np.float32)/255*w
        layer[y0:y1,x0:x1]=layer[y0:y1,x0:x1]*(1-m[...,None])+np.array(col,np.float32)*m[...,None]; al[y0:y1,x0:x1]=np.maximum(al[y0:y1,x0:x1],m)
    items=[]
    for _ in range(900):
        x,y=rnd.uniform(0,W),rnd.uniform(150,H-6)
        if ok(x,y,10): items.append((y,x))
    bushes=[];  
    for y,x in items:
        sc=.35+y/H*1.1
        if len(bushes)<24 and all(np.hypot(x-p,(y-q)*2)>45*sc for p,q,_ in bushes): bushes.append((x,y,sc))
    bushes.sort(key=lambda t:t[1])
    for x,y,sc in bushes:   # bush: shadow on the ground, then dark, mid and lit clumps
        r=rnd.uniform(9,15)*sc; cv2.ellipse(sh,(int((x+r*.25)*S),int((y+r*.1)*S)),(int(r*1.5*S),int(r*.45*S)),0,0,360,1.,-1,cv2.LINE_AA)
        for lvl,col,(dx,dy),n_ in((0,(30,52,40),(0.15,.1),12),(1,(42,76,56),(0,-.12),10),(2,(62,104,78),(-.2,-.3),7)):
            for _ in range(n_): blob(x+rnd.uniform(-1,1)*r*(1-.25*lvl)+dx*r,y-r*.45+rnd.uniform(-.6,.6)*r*(1-.2*lvl)+dy*r,r*rnd.uniform(.25,.5),r*rnd.uniform(.2,.4),col)
    L=cv2.resize(layer,(W,H),interpolation=cv2.INTER_AREA); A=cv2.resize(al,(W,H),interpolation=cv2.INTER_AREA); Sh=cv2.GaussianBlur(cv2.resize(sh,(W,H),interpolation=cv2.INTER_AREA),(0,0),1.5)
    i=i*(1-.5*Sh)[...,None]; i=comp_(i,L/np.maximum(A[...,None],1e-3),np.clip(A,0,1))
    # grass: curved blades in small tufts, taller towards the viewer
    g_=np.zeros((H*S,W*S,3),np.float32); ga=np.zeros((H*S,W*S),np.float32)
    for _ in range(520):
        x,y=rnd.uniform(0,W),rnd.uniform(170,H-3)
        if not ok(x,y,6): continue
        sc=.3+y/H*1.1; 
        for _ in range(rnd.integers(5,9)):
            hh=rnd.uniform(7,15)*sc; lean=rnd.uniform(-.5,.5); bx=x+rnd.uniform(-3,3)*sc; col=[(60,104,112),(46,86,84),(78,122,128),(38,66,54)][rnd.integers(0,4)]
            t=np.linspace(0,1,6); pts=np.stack([bx+lean*hh*t*t*1.3,y-hh*t],1)*S; x0,x1,y0,y1=max(0,int(pts[:,0].min())-4),min(W*S,int(pts[:,0].max())+4),max(0,int(pts[:,1].min())-4),min(H*S,int(pts[:,1].max())+4)
            if x1<=x0 or y1<=y0: continue
            c=np.zeros((y1-y0,x1-x0),np.uint8); cv2.polylines(c,[np.int32(pts-(x0,y0))],False,255,max(1,round(1.1*S)),cv2.LINE_AA); m=c.astype(np.float32)/255
            g_[y0:y1,x0:x1]=g_[y0:y1,x0:x1]*(1-m[...,None])+np.array(col,np.float32)*m[...,None]; ga[y0:y1,x0:x1]=np.maximum(ga[y0:y1,x0:x1],m)
    G_=cv2.resize(g_,(W,H),interpolation=cv2.INTER_AREA); GA=cv2.resize(ga,(W,H),interpolation=cv2.INTER_AREA); i=comp_(i,G_/np.maximum(GA[...,None],1e-3),np.clip(GA*1.2,0,1))
    return np.clip(i,0,255).round().astype(np.uint8)
@pic2(KS:=T+'kill_stalker')
def _():   # the iconic silhouette and reticle stay; the old housing block keeps its whole right part as it was. Its melted, lace-like left part is
    # replaced by the same facade carried on by whole window bays (old pixels), ending in a broken edge per floor with bare floor slabs
    o=base(KS); i=o.astype(np.float32); X0,Y0,FH=430,128,41.5; S=3; rnd=np.random.default_rng(5)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    fac=i.copy()
    for y in range(254,Y0-5,-1): fac[y]=fac[y+83]   # the lower floors of the old block (straight windows) carried up by whole floors (2 x 41.5 px)
    for x in range(539,X0-30,-1): fac[:,x]=fac[:,x+75]   # and to the left by whole window bays (2 x 37.5 px)
    edge=[530,508,494,476,462,452]   # where each floor (from the top) breaks off
    face=np.zeros((H*S,W*S),np.uint8); slab=np.zeros_like(face); shd=np.zeros_like(face); reb=np.zeros_like(face); P=lambda x,y:(int(round(x*S)),int(round(y*S)))
    for f,e in enumerate(edge):
        y0,y1=Y0+f*FH,Y0+(f+1)*FH; jag=[(e+rnd.uniform(-6,6),y0+t*FH/5) for t in range(6)]
        cv2.fillPoly(face,[np.int32(np.float32([(W,y0-(3 if f==0 else 0)),(W,y1)]+list(reversed(jag)))*S)],255)
        if y1<H-2:
            se=e-rnd.uniform(16,36); pts=np.float32([(se,y1-2),(e+3,y1-2),(e+3,y1+4),(se+rnd.uniform(4,10),y1+4)])
            cv2.fillPoly(slab,[np.int32(pts*S)],255); cv2.fillPoly(shd,[np.int32((pts+(1,6))*S)],255)
            for _ in range(2): x=rnd.uniform(se+3,e-2); cv2.line(reb,P(x,y1+4),P(x+rnd.uniform(-3,3),y1+4+rnd.uniform(5,12)),255,S)
    q=lambda m: cv2.resize(m.astype(np.float32)/255,(W,H),interpolation=cv2.INTER_AREA); face,slab,shd,reb=q(face),q(slab),q(shd),q(reb)
    void=np.float32((16,15,17))*(1+.25*np.clip((yy-Y0)/(H-Y0),0,1))[...,None]*np.ones((1,1,3),np.float32)
    cut=np.clip((xx-(X0-24))/24,0,1)*np.clip((yy-(Y0-14))/14,0,1)   # region that becomes dark first (the old ruin and its debris)
    ruin=cv2.GaussianBlur(i,(0,0),.8)*np.float32((.58,.6,.64))
    void=comp_(void,ruin,np.clip((xx-(X0-8))/20,0,1)*np.clip((yy-Y0)/10,0,1)*.9)   # the old collapsed inside of the block, dimmed: it is behind the broken facade
    b=comp_(i,void,cut); b=comp_(b,np.float32((6,6,8)),cv2.GaussianBlur(shd,(0,0),2.)*.6); b=comp_(b,fac,face*(xx>=X0-30)*(yy>=Y0-4)); b=comp_(b,fac*.95,slab); b=comp_(b,np.float32((52,50,52)),reb*.9)
    return np.clip(b,0,255).round().astype(np.uint8)
@pic2('ui_icon_news_trx_greh')
def _():   # the sin patch: the ribbon was empty, the word is drawn with a font like on the other patches
    i=patch('greh').astype(np.float32); i=art(i,'ui_icon_news_trx_greh',brush=2,ink=.12,pal=0,pop=1.,smooth=0).astype(np.float32)
    S=4; im=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(im); f=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',int(46*S)); t='ГРЕХ'; sp=int(6*S); ws=[d.textlength(c,font=f) for c in t]; x=(W*S-sum(ws)-sp*3)/2
    for c,cw in zip(t,ws): d.text((x,212*S),c,font=f,fill=255,anchor='lm'); x+=cw+sp
    m=np.array(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255; ys,xs=np.nonzero(m>.3)
    m=cv2.warpAffine(m,np.float32([[1,0,333.5-(xs.min()+xs.max())/2],[0,1,223.5-(ys.min()+ys.max())/2]]),(W,H),flags=cv2.INTER_CUBIC)   # letters centred on the ribbon's panel (x 207-460, y 191-256)
    ed=np.clip(cv2.dilate(m,np.ones((3,3)))-m,0,1)
    sh=np.roll(np.roll(m,2,0),2,1); i=i*(1-.55*cv2.GaussianBlur(sh,(0,0),1.1)[...,None])
    i=comp_(i,np.array((125,205,250),np.float32),m); i=comp_(i,np.array((18,40,70),np.float32),ed*.9)   # warm yellow thread, dark edge
    return np.clip(i,0,255).round().astype(np.uint8)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for k in P2:
        if len(sys.argv)<2 or any(a in k for a in sys.argv[1:]):
            MASK[0]=None; i=P2[k](); a=ART2[k]; i=i if a is None else art(i,k,**a); cv2.imwrite(OUT+k+'.png',TOP2[k](i) if k in TOP2 else i)
    print(len(P2),'pictures')
