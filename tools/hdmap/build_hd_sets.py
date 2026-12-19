"""Build the HD map package (upscaled maps with clouds). Run with -B from the workspace root.

master() matches colours and clouds, polish() takes the grain out, write() makes the mip levels and the BC7 file.
This is the full strength, which Expand rejected: mix_hd_sets.py mixes it with the old maps into the package that ships.
Then tools/hdmap/import_maps.py copies the package into src/70 and src/71. No sharpening anywhere: the game draws the
maps much smaller than they are, so fine contrast turns into noise there."""
from preview_hd import (root,base,redux,grey,archive,work,resize,blur,tone,Image,Path,
                        os,subprocess,np,cv)
import sys, shutil
Image.MAX_IMAGE_PIXELS=150_000_000
out=root/'reports/HD-Map-0.3.0'
cache=out/'work'
tex=root/'tools/texmerge/third_party/atak/bin/texconv.exe'
clouds=set('agroprom garbage jupiter k01_darkscape l07_military l09_deadcity l10_radar l11_pripyat marsh pripyat'.split())
clouds={'map_'+s for s in clouds}|{'ui_global_map'}
cv.setNumThreads(6)
GRAIN=9          # strength of the grain removal (luminance steps)
GRAIN_GLOBAL=6   # the same for the global map, which gets no IL detail: higher looks painted
GRAIN_REDUX=3    # the Redux Meadow has hardly any grain
KEEP=.35         # share of the grain that stays, so surfaces do not look like plastic
FUSE=.8          # how much of the IL map's fine detail is used where both maps agree
CHROMA_BLUR=1.6  # colour specks smaller than this go away

def repair(a):
    # Inside the parapet only. Preserve the broad roof shading and recover the
    # source grain spectrum without its diagonal lattice or cloned vent marks.
    roof=a
    y=tone(roof)
    h,w=y.shape
    low=blur(y,4.2)
    grain=y-low
    # Radial median rejects the strong directional peaks of the repeating tile.
    radius=np.hypot(np.fft.fftfreq(h)[:,None],np.fft.fftfreq(w)[None,:])
    bins=np.rint(radius*55).astype(int)
    power=np.abs(np.fft.fft2(grain))
    envelope=np.array([np.median(power[bins==b]) for b in range(bins.max()+1)])
    phase=np.angle(np.fft.fft2(np.random.default_rng(358).normal(size=y.shape)))
    field=np.fft.ifft2(envelope[bins]*np.exp(1j*phase)).real
    field=field*(grain.std()*.608/field.std())
    yy,xx=np.indices(y.shape)
    edge=np.minimum.reduce([yy,xx,h-1-yy,w-1-xx])
    mix=np.clip((edge+1)/2,0,1)
    roof+=((field-.9*grain)*mix)[:,:,None]
def redux_grade(a,r):
    def measure(x):
        t=x[::5,::5]
        lab=cv.cvtColor(t[:,:,:3].astype('f')/255,cv.COLOR_RGB2LAB)[t[:,:,3]>245]
        return np.percentile(lab[:,0],[0,3,20,50,80,97,100]),lab[:,1:].mean(0),lab[:,1:].std(0)
    q,c,s=measure(a)
    g,t,u=measure(r)
    lab=cv.cvtColor(a[:,:,:3].astype('f')/255,cv.COLOR_RGB2LAB)
    lab[:,:,0]=np.interp(lab[:,:,0],q,g)
    lab[:,:,1:]=(lab[:,:,1:]-c)*np.minimum(u/s,1)+t
    return cv.cvtColor(lab,cv.COLOR_LAB2RGB)*255

def master(name):
    '''The colour-matched map with clouds at delivery size, before any cleaning. Returns RGBA and the IL map.'''
    alt=name=='redux'
    glob=name=='ui_global_map'
    key='map_y04_pole' if alt else name
    rel=Path('ui' if glob else 'map')/(key+'.dds')
    a=np.array(Image.open(redux if alt else base/rel).convert('RGBA'))
    ref=np.array(Image.open(grey/rel).convert('RGBA'))
    h,w=a.shape[:2]
    k=2 if glob or (max(w,h)<4096 and not name.startswith('map_aes')) else 1

    if alt:
        a[:,:,3]=np.clip((a[:,:,3].astype('f')-6)*255/249,0,255)
        graded=redux_grade(a,ref)
    else:
        r=resize(ref[:,:,:3],w,h,cv.INTER_AREA if ref.shape[1]>w else cv.INTER_CUBIC)
    cloudy=name in clouds
    if cloudy:
        # Estimate clean palette from corresponding opaque pixels, rejecting cloud outliers.
        sub=a[::6,::6]
        valid=sub[:,:,3]>240
        x=sub[:,:,:3][valid].astype('f')
        x=np.column_stack([x,np.ones(len(x),'f')])
        y=r[::6,::6][valid].astype('f')
        ok=np.ones(len(x),bool)
        for threshold in (24,14,10):
            mat=np.linalg.lstsq(x[ok],y[ok],rcond=None)[0]
            ok=np.abs(x@mat-y).mean(1)<threshold
        d=cv.cvtColor(r,cv.COLOR_RGB2GRAY).astype('f')-cv.cvtColor(a,cv.COLOR_RGBA2GRAY)
        signal=blur(resize(d,w//4,h//4,cv.INTER_AREA),1.6)
        mask=blur(cv.dilate(np.clip((signal-1)/11,0,1),np.ones((9,9),'f')),3)
        # Shadows extend beyond the bright veil. Estimate the palette over that wider footprint.
        extent=65 if glob else 41
        broad=blur(cv.dilate(np.clip((signal-3)/9,0,1),np.ones((extent,extent),'f')),extent/6)
        clear_mask=resize(np.maximum(mask,broad),w,h,cv.INTER_LINEAR)
        mask=resize(mask,w,h,cv.INTER_LINEAR)
    img=np.empty((h*k,w*k,4),np.uint8)
    # Overlap exceeds the filter support. All resampling uses a fixed pixel grid.
    for start in range(0,h,256):
        end=min(start+256,h)
        lo,hi=max(0,start-64),min(h,end+64)
        src=a[lo:hi]
        rgb=src[:,:,:3].astype('f')
        alpha=src[:,:,3]
        if alt: clean=graded[lo:hi]
        else:
            shift=blur(r[lo:hi].astype('f')-rgb,2.6 if glob else 1.6)
            if name=='map_l09_deadcity' and lo<=972 and hi>=1058:
                shift[972-lo:1058-lo,994:1094]=blur(shift[972-lo:1058-lo,994:1094],6)
            clean=rgb+shift
            if cloudy:
                m=mask[lo:hi,:,None]
                fit=cv.transform(rgb,mat.T.copy())
                original=clean
                wide=clear_mask[lo:hi,:,None]
                clean=clean*(1-wide)+fit*wide
        if key=='map_y04_pole': clean=clean+6+22*(1-alpha[:,:,None]/255)
        f=clean
        if cloudy:
            veil=blur(r[lo:hi].astype('f')-rgb,1.4 if glob else 1)
            f=original+m*(veil-shift)
        if name=='map_l09_deadcity' and lo<=980 and hi>=1050:
            # Both overlapping strips must see the same complete roof.
            f=f.copy()
            repair(f[980-lo:1050-lo,1001:1086])
        f=np.clip(f+.5,0,255).astype('uint8')
        if k==2:
            f=np.clip(resize(f,w*2,len(f)*2),0,255).astype('uint8')
            aa=resize(alpha,w*2,len(alpha)*2,cv.INTER_LINEAR)
        else: aa=alpha
        sl=slice((start-lo)*k,(end-lo)*k)
        dest=img[start*k:end*k]
        dest[:,:,:3]=f[sl]
        dest[:,:,3]=aa[sl]
    return img,ref,rel,alt,k

def denoise(y,strength,t=5,s=15):
    return cv.fastNlMeansDenoising(np.clip(y+.5,0,255).astype('uint8'),None,strength,t,s).astype('f')

def polish(img,ref,fuse,k,grain):
    """Removes the grain. Where the cleaner IL map shows the same thing (cracks, patches, plants), its fine detail
    replaces ours; elsewhere our own detail stays, denoised. Colours and everything coarser do not change."""
    h,w=img.shape[:2]
    out_=img.copy()
    if fuse: ref=resize(ref[:,:,:3],w,h)
    for start in range(0,h,1024):
        lo,hi=max(0,start-64),min(h,start+1088)
        rgb=img[lo:hi,:,:3].astype('f')
        y=tone(rgb)
        colour=blur(rgb-y[:,:,None],CHROMA_BLUR)
        if fuse or k==1: d=denoise(y,grain)
        else: d=resize(denoise(resize(y,w//2,len(y)//2,cv.INTER_AREA),grain),w,len(y))
        fine=d+KEEP*(y-d)
        if fuse:
            z=tone(ref[lo:hi].astype('f'))
            own,il=fine-blur(fine,5),z-blur(z,5)
            a,b=blur(y-blur(y,5),1.2),blur(il,1.2)
            match=blur(a*b,7)/np.sqrt(blur(a*a,7)*blur(b*b,7)+4)
            fine+=fuse*blur(np.clip((match-.2)/.45,0,1),3)*(il-own)
        part=np.clip(fine[:,:,None]+colour+.5,0,255).astype('uint8')
        out_[start:start+1024,:,:3]=part[start-lo:start-lo+1024]
    return out_

def bleed(img):
    """Gives transparent pixels the colour of their surroundings, so the smaller levels get no light rim."""
    solid=(img[:,:,3]>200).astype('f')
    if solid.all(): return img
    h,w=solid.shape
    small=resize(np.dstack([img[:,:,:3].astype('f')*solid[:,:,None],solid]),w//8,h//8,cv.INTER_AREA)
    fill=np.zeros_like(small[:,:,:3]); left=np.ones(small.shape[:2],'f')
    for sigma in (1,3,9,30,100,300):
        g=blur(small,sigma)
        ok=left*(g[:,:,3]>.02)
        fill+=ok[:,:,None]*g[:,:,:3]/np.maximum(g[:,:,3:],1e-4)
        left-=ok
    fill=resize(np.clip(fill+.5,0,255).astype('uint8'),w,h,cv.INTER_LINEAR)
    return np.dstack([np.where(img[:,:,3:]>8,img[:,:,:3],fill),img[:,:,3]])

def averaged(img):
    """The picture and its mip levels. Without them the game skips pixels when it draws the map small, which is noise."""
    levels=[img]
    while min(levels[-1].shape[:2])>4:
        h,w=levels[-1].shape[:2]
        levels.append(resize(levels[-1],w//2,h//2,cv.INTER_AREA))
    return levels

def write(levels,file):
    """One BC7 file from ready levels (RGBA uint8, each half the size of the one before)."""
    blocks=[]
    for i,level in enumerate(levels):
        tmp=cache/(file.stem+'.png')
        Image.fromarray(level).save(tmp,compress_level=0)
        subprocess.run([str(tex),'-nologo','-y','-f','BC7_UNORM','-m','1','-sepalpha','-o',str(cache),str(tmp)],check=True,stdout=subprocess.DEVNULL)
        data=tmp.with_suffix('.dds').read_bytes()
        assert len(data)==148+level.shape[0]*level.shape[1]
        if not i: head=bytearray(data[:148])
        blocks.append(data[148:])
        tmp.unlink(); tmp.with_suffix('.dds').unlink()
    def flag(at,bits): head[at:at+4]=(int.from_bytes(head[at:at+4],'little')|bits).to_bytes(4,'little')
    flag(8,0x20000); flag(108,0x400008)
    head[28:32]=len(levels).to_bytes(4,'little')
    file.parent.mkdir(parents=True,exist_ok=True)
    with file.open('wb') as f: f.writelines([bytes(head)]+blocks)

def render(name):
    img,ref,rel,alt,k=master(name)
    # The IL map of the Redux Meadow shows another level; the IL global map is too small to add detail.
    fuse=0 if alt or name=='ui_global_map' else FUSE
    grain=GRAIN_REDUX if alt else GRAIN if fuse else GRAIN_GLOBAL
    img=bleed(polish(img,ref,fuse,k,grain))
    layouts=['Redux'] if alt else ['Default'] if name=='map_y04_pole' else ['Default','Redux']
    first=out/f'Sharp - {layouts[0]} - Clouds'/'gamedata/textures'/rel
    write(averaged(img),first)
    for layout in layouts[1:]:
        dst=out/f'Sharp - {layout} - Clouds'/'gamedata/textures'/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(first,dst)
    print(name,img.shape,'fused' if fuse else 'denoised',flush=True)

if __name__=='__main__':
    cache.mkdir(exist_ok=True,parents=True)
    if len(list((grey/'map').glob('*.dds')))!=25:
        subprocess.run([str(Path(os.environ['ProgramFiles'])/'7-Zip/7z.exe'),'x',str(archive),'-aoa','-o'+str(work/'il')],check=True)
    names=['map_l09_deadcity','ui_global_map','redux','map_y04_pole']
    names+=sorted(p.stem for p in (grey/'map').glob('*.dds') if p.stem not in names)
    for n in sys.argv[1:] or names: render(n)
