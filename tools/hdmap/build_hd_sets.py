"""Build standalone map texture sets. Run with -B from the workspace root."""
from preview_hd import (root,base,redux,grey,archive,work,resize,blur,tone,Image,Path,
                        os,subprocess,np,cv)
import sys, shutil
Image.MAX_IMAGE_PIXELS=150_000_000
out=root/'reports/HD-Map-0.2.4'
cache=out/'work'
tex=root/'tools/texmerge/third_party/atak/bin/texconv.exe'
clouds=set('agroprom garbage jupiter k01_darkscape l07_military l09_deadcity l10_radar l11_pripyat marsh pripyat'.split())
clouds={'map_'+s for s in clouds}|{'ui_global_map'}
cv.setNumThreads(6)

def restore(src,level,roof,x0=0,y0=0,scale=1):
    if not level: return src
    y=tone(src[:,:,:3].astype('f'))
    # Filter weak block steps. Attenuate smoothing near high gradients.
    smooth=cv.bilateralFilter(y,5,10 if level==1 else 13,1.25)
    grad=cv.magnitude(cv.Sobel(y,cv.CV_32F,1,0,scale=.125),cv.Sobel(y,cv.CV_32F,0,1,scale=.125))
    weight=1/(1+(blur(grad,1.1)/9)**2)
    base=y+(smooth-y)*weight*(.64 if level==1 else .86)
    fine=blur(base,.95)
    mid=blur(base,3.2)
    broad=blur(base,10)
    # Limit edge overshoot and maintain the softest shadows.
    a,b,c=(.36,.19,.08) if level==1 else (.64,.36,.20)
    detail=(base-fine)*a*(1-.83*weight)+(fine-mid)*b+(mid-broad)*c
    limit=8 if level==1 else 14
    delta=base-y+limit*np.tanh(detail/limit)
    if roof:
        mask=np.zeros_like(y)
        top,bottom=max(0,980*scale-y0),max(0,1050*scale-y0)
        mask[top:bottom,1001*scale-x0:1086*scale-x0]=1
        delta*=1-blur(mask,2*scale)
    data=src.copy()
    data[:,:,:3]=np.rint(src[:,:,:3]+delta[:,:,None]).clip(0,255)
    return data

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

def render(name):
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
    layers=['Clear','Clouds'] if cloudy else ['Clear']

    imgs={l:np.empty((h*k,w*k,4),np.uint8) for l in layers}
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
        # Bound contrast enhancement and avoid generating new structures.
        y=tone(rgb)
        gain=5*np.tanh((y-blur(y,.85))/11)+3*np.tanh((y-blur(y,2.7))/17)
        if name=='map_l09_deadcity':
            gain[max(0,980-lo):max(0,1050-lo),1001:1086]=0
        clean=clean+gain[:,:,None]
        for layer in layers:
            f=clean
            if layer=='Clouds':
                veil=blur(r[lo:hi].astype('f')-rgb,1.4 if glob else 1)
                f=original+gain[:,:,None]+m*(veil-shift-gain[:,:,None]*.45)
            if name=='map_l09_deadcity' and lo<=980 and hi>=1050:
                # Both overlapping strips must see the same complete roof.
                f=f.copy()
                repair(f[980-lo:1050-lo,1001:1086])
            f=np.clip(f+.5,0,255).astype('uint8')
            if k==2:
                # Cap additional sharpening to limit ringing around edges.
                up=resize(f,w*2,len(f)*2)
                yy=cv.cvtColor(up,cv.COLOR_RGB2GRAY)
                mid=cv.GaussianBlur(yy,(5,5),1)
                diff=cv.subtract(yy,mid,dtype=cv.CV_16S)
                up=cv.add(up,cv.cvtColor((diff.clip(-8,8)*.42+128).astype('uint8'),cv.COLOR_GRAY2RGB),dtype=cv.CV_16S)
                f=np.clip(up-128,0,255).astype('uint8')
                aa=resize(alpha,w*2,len(alpha)*2,cv.INTER_LINEAR)
            else: aa=alpha
            sl=slice((start-lo)*k,(end-lo)*k)
            dest=imgs[layer][start*k:end*k]
            dest[:,:,:3]=f[sl]
            dest[:,:,3]=aa[sl]
    for layer,img in imgs.items():
        for size in ['Sharp','Light']:
            if size=='Light' and k==1: continue
            data=img if size=='Sharp' else resize(img,w,h,cv.INTER_AREA)
            # Apply B independently at delivery resolution, before the only BC7 pass.
            # Keep the unfiltered master intact for Light. Padding covers sigma 10.
            refined=np.empty_like(data)
            height=data.shape[0]
            for start in range(0,height,512):
                lo=max(0,start-48)
                end=min(height,start+512)
                strip=restore(data[lo:end+48],1,name=='map_l09_deadcity',y0=lo,scale=height//h)
                refined[start:end]=strip[start-lo:end-lo]
            data=refined
            tmp=cache/(name+'.png') if not alt else cache/'redux'/rel.with_suffix('.png').name
            tmp.parent.mkdir(exist_ok=True,parents=True)
            Image.fromarray(data).save(tmp,compress_level=0)
            target=cache/size/layer/name
            target.mkdir(parents=True,exist_ok=True)
            subprocess.run([str(tex),'-nologo','-y','-f','BC7_UNORM','-m','1','-sepalpha','-o',str(target),str(tmp)],check=True,stdout=subprocess.DEVNULL)
            file=target/rel.name
            assert file.stat().st_size==data.shape[0]*data.shape[1]+148
            for layout in (['Redux'] if alt else ['Default'] if key=='map_y04_pole' else ['Default','Redux']):
                for mode in ([layer] if cloudy else ['Clear','Clouds']):
                    for res in ([size] if k==2 else ['Light','Sharp']):
                        dst=out/f'{res} - {layout} - {mode}'/'gamedata/textures'/rel
                        dst.parent.mkdir(parents=True,exist_ok=True)
                        shutil.copyfile(file,dst)
    print(name,'OK',flush=True)

if __name__=='__main__':
    cache.mkdir(exist_ok=True,parents=True)
    if len(list((grey/'map').glob('*.dds')))!=25:
        subprocess.run([str(Path(os.environ['ProgramFiles'])/'7-Zip/7z.exe'),'x',str(archive),'-aoa','-o'+str(work/'il')],check=True)
    names=['map_l09_deadcity','ui_global_map','redux','map_y04_pole']
    names+=sorted(p.stem for p in (grey/'map').glob('*.dds') if p.stem not in names)
    for n in sys.argv[1:] or names: render(n)




