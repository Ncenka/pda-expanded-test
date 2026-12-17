"""Offline HD map proof sheets. Run from workspace root with Python, Pillow, OpenCV and 7-Zip."""
from pathlib import Path
import json, subprocess, os
import cv2 as cv, numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[4]
paths = json.loads((root/'workspace.paths.json').read_text(encoding='utf-8-sig'))
mods = Path(paths['mo2'])/'mods'
base = mods/'358- Global Map Rework - DeadEnvoy/gamedata/textures'
redux = mods/'S.T.A.L.K.E.R. Anomaly Redux X Meadow update 1.6 PBR2/gamedata/textures/map/map_y04_pole.dds.OLD'
work = root/'reports/map-proof-v1'
work.mkdir(exist_ok=True, parents=True)
grey = work/'il/gamedata/textures'
archive = Path(paths['archives'])/'Mods/IL_BetterMaps_Grey_1.0.7z'
keys = ['ui/ui_global_map.dds'] + ['map/map_'+n+'.dds' for n in ['l09_deadcity','red_forest','y04_pole']]
def inspect_sources():
    subprocess.run([str(Path(os.environ['ProgramFiles'])/'7-Zip/7z.exe'),'x',str(archive),'-aoa','-o'+str(work/'il')]+[str(Path('gamedata/textures')/k) for k in keys],check=True)
    for f in sorted((base/'map').glob('*.dds'))+[base/keys[0],redux]+[grey/k for k in keys]:
        with Image.open(f) as im:
            print(f.name,im.size,im.mode)
    sheet = Image.new('RGB',(1200,800),'#202520')
    for i,f in enumerate([base/keys[0],grey/keys[0],base/keys[1],base/keys[2],base/keys[3],redux]):
        im=Image.open(f).convert('RGBA')
        im.thumbnail((400,800))
        if i<2: sheet.paste(im,(i*400,0),im)
        if i>=2:
            im.thumbnail((200,200))
            sheet.paste(im,(800,(i-2)*200),im)
            ref=Image.open(grey/keys[min(i-1,3)]).convert('RGBA')
            ref.thumbnail((200,200))
            sheet.paste(ref,(1000,(i-2)*200),ref)
    sheet.save(work/'inspection.png')

def resize(a,w,h,mode=cv.INTER_CUBIC):
    return cv.resize(a,(w,h),interpolation=mode)

def blur(a,s):
    return cv.GaussianBlur(a,(0,0),s)

def tone(a):
    return cv.cvtColor(a,cv.COLOR_RGB2GRAY)

def crop(im,box,w,h):
    return np.asarray(im.crop(box).resize((w,h),Image.Resampling.LANCZOS),np.float32)

def detail(rgb,amount):
    y=tone(rgb)
    # Limit gain on compressed block edges and high contrast roof outlines.
    high=y-blur(y,1.35)
    mid=blur(y,1.35)-blur(y,5)
    fine=12*np.tanh(high/13)+6*np.tanh(mid/18)
    return rgb+(amount*fine)[:,:,None]

def palette(rgb):
    lab=cv.cvtColor(rgb/255,cv.COLOR_RGB2LAB)
    lab[:,:,0]=np.interp(lab[:,:,0],own,goal)
    lab[:,:,1:]=(lab[:,:,1:]-center)*gain+target
    return cv.cvtColor(lab,cv.COLOR_LAB2RGB)*255

def sample(idx,x,y,w,h):
    source=images[idx]
    box=(x,y,x+w,y+h)
    a=crop(source,box,w,h)
    alpha=a[:,:,3:]/255
    pm=resize(np.dstack((a[:,:,:3]*alpha,alpha)),2*w,2*h)
    mask=pm[:,:,3:].clip(0,1)
    rgb=(pm[:,:,:3]/np.maximum(mask,.005)).clip(0,255)
    if idx==4:
        graded=palette(rgb)
    else:
        ref=refs[idx]
        ratio=ref.width/source.width
        r=crop(ref,tuple(round(v*ratio) for v in box),2*w,2*h)[:,:,:3]
        # Registered low frequencies carry the reference grade and cloud shape.
        sigma=4 if idx==0 else 2.1
        delta=blur(r-rgb,sigma)
        cloud=np.clip((tone(delta)-15)/60,0,1)
        graded=rgb+delta+(r-rgb-delta)*(.19+.76*cloud[:,:,None])
        if idx==0 or idx==1:
            t=texture[:2*h,:2*w]
            graded+=((t-blur(t,12))*.42*cloud)[:,:,None]
    if idx in (3,4): graded += (1-mask)*22 + 6
    sharp=detail(graded,.64).clip(0,255)
    light=resize(sharp,w,h,cv.INTER_AREA)
    return [(a[:,:,:3],alpha),(light,alpha),(sharp,mask)]

def composite(idx,x,y,w,h,rect):
    left,top,right,bottom=rect
    bx=left*4+(right-left)*4*x/2048
    by=(top+(bottom-top)*y/2048)*8192/2634
    bw=(right-left)*4*w/2048
    bh=(bottom-top)*8192*h/(2634*2048)
    bg=sample(0,round(bx/2)*2,round(by/2)*2,round(bw/2)*2,round(bh/2)*2)
    return [rgb*alpha+resize(b[0],rgb.shape[1],rgb.shape[0])*(1-alpha)
            for (rgb,alpha),b in zip(sample(idx,x,y,w,h),bg)]

def proof(name,rows):
    W,H=512,384
    sheet=Image.new('RGB',(3*W+64,80+len(rows)*(H+58)),'#14191b')
    d=ImageDraw.Draw(sheet)
    def label(x,y,s,size,color,bold=False):
        font=ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf',size)
        d.text((x,y),s,font=font,fill=color)
    for i,s in enumerate(['SOURCE','LIGHT    /    Original size','SHARP    /    2× dimensions']):
        label(20+i*(W+12),18,s,24,'#eeeada',True)
    for j,(title,frames) in enumerate(rows):
        y=62+j*(H+58)
        label(20,y,title,20,'#b5c5ad')
        for i,frame in enumerate(frames):
            tile=Image.fromarray(np.rint(frame).clip(0,255).astype('uint8'))
            tile=tile.resize((W,H),Image.Resampling.LANCZOS if tile.width>W else Image.Resampling.BILINEAR)
            sheet.paste(tile,(20+i*(W+12),y+38))
    sheet.save(work/(name+'.png'))

def solid(*args):
    return [f for f,m in sample(*args)]

if __name__=='__main__':
    inspect_sources()
    images=[Image.open(base/k) for k in keys]+[Image.open(redux)]
    refs=[Image.open(grey/k) for k in keys]
    texture=np.array(Image.open(Path(__file__).with_name('cloud-proof.png')).convert('L').resize((2048,2048)),np.float32)
    def stats(im):
        a=np.asarray(im.resize((512,512)),np.float32)
        p=cv.cvtColor(a[:,:,:3]/255,cv.COLOR_RGB2LAB)[a[:,:,3]>245]
        return np.percentile(p[:,0],[0,3,20,50,80,97,100]),p[:,1:].mean(0),p[:,1:].std(0)
    own,center,sd=stats(images[4])
    goal,target,ts=stats(refs[3])
    gain=np.minimum(ts/sd,1)
    city=(-6,1220,248,1481)
    meadow=(457,1965,698.98,2205)
    proof('levels',[
        ('01    Dead City     /     Town centre',solid(1,948,932,256,192)),
        ('02    Red Forest     /     Tree canopy',solid(2,1040,752,256,192))])
    proof('meadow',[
        ('03    Default Meadow     /     Industrial grounds',composite(3,1050,534,256,192,meadow)),
        ('04    Redux X Meadow     /     Industrial grounds, from .dds.OLD',composite(4,1050,534,256,192,meadow))])
    proof('global',[
        ('05    Global terrain     /     Between Red Forest and Radar',solid(0,1624,3352,256,192)),
        ('06    Global cloud bank     /     Wider view at IL placement',solid(0,1580,2540,1024,768)),
        ('07    Dead City     /     Western edge over global terrain, simulated',composite(1,258,794,512,384,city))])
    proof('footprints',[
        ('08    Default Meadow     /     Level overlay on global terrain',composite(3,0,160,2048,1536,meadow)),
        ('09    Redux X Meadow     /     Same bounds, extended road network',composite(4,0,160,2048,1536,meadow))])

