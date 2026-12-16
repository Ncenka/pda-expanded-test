"""Mutant hides as thick folded pelts, built from scratch: outline, bulk and colour follow what the inventory icon of each
hide shows (reference only, none of its pixels; Expand, 2026-12-15), the skin is a piece of the creature's own texture
tinted to that colour, with fur strands where it is furry. exec'd by items.py (needs B, bpy, np, noise, Matrix, Vector,
mat, mesh)."""
ACT=B.ROOT+'/external/unpacked/anomaly/textures/act/'
ESR=B.ROOT+'/external/realesrgan/'
# skin texture, rectangle (0..1: x0 y0 x1 y1), colour (sRGB), contrast, fur strands, strand length, fold height, roughness, outline
HIDE={
    'hide_boar':       ('act_mutant_boar',(.50,.57,.76,.83),(112,100,88),.8,42000,.085,.07,.6,
        (30,300,60,230,120,130,180,70,260,40,320,15,335,60,300,130,350,170,380,240,370,330,300,340,220,385,130,345,40,325)),
    'hide_bloodsucker':('act_krovosos_2',(.74,.10,.93,.66),(74,64,56),.8,24000,.06,.07,.55,
        (40,150,100,70,190,20,280,8,375,40,370,110,320,200,260,270,180,340,110,385,65,370,70,250,40,190)),
    'hide_burer':      ('act_burer',(.12,.54,.45,.86),(96,56,42),.7,0,0,.13,.4,
        (15,135,70,60,160,15,260,30,360,25,385,100,340,170,360,240,300,300,230,380,150,320,90,300,70,230)),
    'hide_chimera':    ('act_himera',(.44,.64,.72,.93),(122,112,102),.8,30000,.055,.09,.65,
        (10,230,40,170,130,130,150,40,230,10,290,60,380,90,390,160,310,190,340,260,300,300,190,330,110,390,80,320,20,300)),
    'hide_controller': ('act_controller',(.55,.75,.92,.97),(152,126,116),.3,0,0,.035,.5,
        (30,300,60,180,130,80,230,20,340,15,378,40,355,130,300,240,220,330,130,385,50,370)),
    'hide_flesh':      ('act_plot',(.09,.29,.33,.90),(142,104,92),.4,0,0,.06,.42,
        (10,210,40,110,110,45,250,60,370,120,395,170,390,230,300,270,210,350,110,350,30,300)),
    'hide_lurker':     ('act_himer2',(.44,.64,.72,.93),(92,95,100),.8,16000,.03,.11,.55,
        (10,320,60,230,130,160,210,110,270,20,340,15,390,120,385,180,300,260,220,340,110,380,40,385)),
    'hide_pseudogiant':('act_psevdogigant',(.03,.36,.38,.56),(52,56,60),.9,0,0,.09,.34,
        (30,250,80,180,170,110,250,40,320,12,375,45,360,110,290,200,210,310,130,375,70,345,40,300)),
    'hide_psysucker':  ('act_krovosos_1',(.66,.10,.92,.64),(48,50,56),.9,0,0,.1,.33,
        (20,280,40,210,110,120,180,40,250,8,330,25,370,60,360,120,290,190,200,260,150,330,95,390,50,350)),
}
def skin_image(n,tex,rect,colour,contrast):
    """The rectangle of the texture, long side across, 4x by Real-ESRGAN, pulled to the hide's colour: numpy RGB 0..1 and a
    Blender image."""
    import subprocess,os
    d=B.GD+'textures_hd/'; os.makedirs(d,exist_ok=True); big=d+n+'_skin.png'
    img=bpy.data.images.load(ACT+tex+'.dds',check_existing=True); w,h=img.size
    a=np.array(img.pixels[:],np.float32).reshape(h,w,4)[::-1,:,:3]
    x0,y0,x1,y1=rect; a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    if a.shape[0]>a.shape[1]: a=np.rot90(a)
    def as_image(name,c):
        i=bpy.data.images.new(name,c.shape[1],c.shape[0],alpha=True)
        i.pixels.foreach_set(np.dstack([c[::-1],np.ones(c.shape[:2])]).astype(np.float32).ravel()); return i
    if not os.path.exists(big):
        src=d+n+'_crop.png'; i=as_image('crop',a); i.filepath_raw=src; i.file_format='PNG'; i.save()
        subprocess.run([ESR+'realesrgan-ncnn-vulkan.exe','-i',src,'-o',big,'-n','realesrgan-x4plus','-s','4','-m',ESR+'models'],check=True,capture_output=True)
        os.remove(src)
    i=bpy.data.images.load(big,check_existing=True); w,h=i.size
    c=np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1,:,:3]
    lum=c.mean(2); k=max(8,min(lum.shape)//14)
    def box(v,axis):
        q=np.cumsum(np.pad(v,[(k+1,k) if i==axis else (0,0) for i in range(2)],mode='reflect'),axis=axis,dtype=np.float64)
        return (q.take(range(2*k+1,q.shape[axis]),axis=axis)-q.take(range(0,q.shape[axis]-2*k-1),axis=axis))/(2*k+1)
    low=box(box(lum,0),1); grain=np.clip((lum-low)/np.maximum(low,.04),-.55,.55)
    y_,x_=np.mgrid[0:h:12,0:w:12]; soft=np.array([[noise.noise(Vector((a_/w*5,b_/h*3,len(n)*.7))) for a_ in x_[0]] for b_ in y_[:,0]])
    soft=np.kron(soft,np.ones((12,12)))[:h,:w]
    c=np.clip((np.array(colour,np.float32)/255)*(1+grain*contrast+soft*.45)[...,None],0,1).astype(np.float32)
    out=as_image(n+'_tint',c); out.pack(); return c,out
def outline(pts):
    """Smooth closed curve through the hand-set points (400 px square, y down), slightly ragged; spans about 2 units."""
    O=[((x-200)/190,(200-y)/190) for x,y in zip(pts[::2],pts[1::2])]; P=[]
    for i in range(len(O)):
        p0,p1,p2,p3=[Vector(O[(i+k)%len(O)]) for k in (-1,0,1,2)]
        for t in np.linspace(0,1,8,endpoint=False):
            q=.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
            P.append((q.x+noise.noise(Vector((q.x*13,q.y*13,.3)))*.022,q.y+noise.noise(Vector((q.x*13,q.y*13,4.1)))*.022))
    return np.array(P)
def pelt(n,index):
    if n in SKIN: return pelt2(n,index)
    r=random.Random(n); tex,rect,colour,contrast,strands,length,fold_h,rough,pts=HIDE[n]
    crop,img=skin_image(n,tex,rect,colour,contrast); P=outline(pts)
    # the icons' hides run corner to corner: lay the long side across the picture
    c=P-P.mean(0); w_,V_=np.linalg.eigh(np.cov(c.T)); x=V_[:,1]; x=x if x[0]>0 else -x; turn=-math.atan2(x[1],x[0])*.75
    P=c@np.array(((math.cos(turn),math.sin(turn)),(-math.sin(turn),math.cos(turn))))
    nx,ny=300,200; X=np.linspace(P[:,0].min()-.01,P[:,0].max()+.01,nx); Y=np.linspace(P[:,1].min()-.01,P[:,1].max()+.01,ny)
    gx,gy=np.meshgrid(X,Y); inside_=np.zeros(gx.shape,bool); dist=np.full(gx.shape,9.)
    for a,b in zip(P,np.roll(P,-1,0)):
        if a[1]!=b[1]: inside_^=((a[1]>gy)!=(b[1]>gy))&(gx<(b[0]-a[0])*(gy-a[1])/(b[1]-a[1])+a[0])
        e=b-a; t=np.clip(((gx-a[0])*e[0]+(gy-a[1])*e[1])/(e@e+1e-12),0,1); dist=np.minimum(dist,np.hypot(gx-a[0]-t*e[0],gy-a[1]-t*e[1]))
    s=r.random()*40; V=[]; index_={}; F=[]; UV=[]; rim_=[]
    u0,u1,v0,v1=X[0],X[-1],Y[0],Y[-1]
    for j in range(ny):
        for i in range(nx):
            if not inside_[j,i]: continue
            x,y,d=X[i],Y[j],dist[j,i]
            thick=.05+.2*min(1,d/.3)**.5                                    # a slab with a rounded edge
            lump=noise.fractal(Vector((x*1.9+s,y*1.9,s)),1,2,3)*fold_h*1.1
            warp=noise.noise(Vector((x*1.3+s,y*1.3,7)))*1.4
            ridge=(1-min(1,abs(noise.noise(Vector((x*1.6-y*1.1+warp+s,y*3.6+x*1.2,s))))*3.))**2
            valley=(1-min(1,abs(noise.noise(Vector((x*2.8+s,y*5.5+warp,s+9))))*3.5))**2
            z=thick+(lump+(ridge-.55*valley)*fold_h)*min(1,d/.12)
            index_[j,i]=len(V); V.append((x,y,max(.015,z))); UV.append(((x-u0)/(u1-u0),(y-v0)/(v1-v0)))
            rim_.append((.5+.5*min(1,d/.1))*(1-.45*valley*min(1,fold_h*9)))
    for (j,i),k in index_.items():
        if (j+1,i) in index_ and (j,i+1) in index_ and (j+1,i+1) in index_:
            F.append((k,index_[j,i+1],index_[j+1,i+1],index_[j+1,i]))
    top=bpy.data.materials.new('pelt'); top.use_nodes=True; N=top.node_tree.nodes; L=top.node_tree.links
    b=next(q for q in N if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=rough
    t=N.new('ShaderNodeTexImage'); t.image=img; t.extension='MIRROR'
    att=N.new('ShaderNodeAttribute'); att.attribute_name='rim'; mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'
    L.new(t.outputs['Color'],mx.inputs[0]); L.new(att.outputs['Fac'],mx.inputs['Scale']); L.new(mx.outputs[0],b.inputs['Base Color'])
    g=N.new('ShaderNodeRGBToBW'); L.new(t.outputs['Color'],g.inputs[0]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=.07
    L.new(g.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    o=mesh('hide',V,F,top); me=o.data
    lay=me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        for li in p.loop_indices: lay[li].uv=UV[me.loops[li].vertex_index]
    rim=me.attributes.new('rim','FLOAT','POINT').data
    for k_,v in enumerate(rim_): rim[k_].value=v
    keep=[o]
    # the cut edge: a skirt down to the floor in the flesh colour
    under=mat('under',(.045,.022,.015),.7)
    count={}
    for f_ in F:
        for a_,b_ in zip(f_,f_[1:]+f_[:1]): count[frozenset((a_,b_))]=(count.get(frozenset((a_,b_)),(0,))[0]+1,a_,b_)
    W=[]; G=[]
    for c_,a_,b_ in count.values():
        if c_!=1: continue
        k_=len(W); A,Bv=Vector(V[a_]),Vector(V[b_]); W+=[A,Bv,Vector((Bv.x,Bv.y,.004)),Vector((A.x,A.y,.004))]; G.append((k_,k_+1,k_+2,k_+3))
    keep.append(mesh('skirt',W,G,under))
    if strands:
        rnd=np.random.RandomState(index+5); h,w=crop.shape[:2]; groups=[([],[]) for _ in range(5)]
        picks=rnd.randint(0,len(F),strands)
        lum=crop.mean(2); levels=np.quantile(lum,[.2,.4,.6,.8])
        base=[]
        for q in range(5):
            lo=levels[q-1] if q else 0; hi=levels[q] if q<4 else 2
            sel=crop[(lum>=lo)&(lum<=hi)]; base.append(np.clip(sel.mean(0)*(.8+.12*q),0,1))
        for f_ in picks:
            vs=[Vector(V[i]) for i in F[f_]]; wt=rnd.dirichlet(np.ones(4)); p=sum((v*float(a) for v,a in zip(vs,wt)),Vector())
            uu=(p.x-u0)/(u1-u0); vv=(p.y-v0)/(v1-v0)
            col=crop[min(h-1,int((1-vv)*h)),min(w-1,int(uu*w))]; grp=int(np.clip(np.searchsorted(levels,col.mean()+noise.noise(Vector((p.x*4,p.y*4,s)))*.12),0,4))
            flow=Vector((-1,noise.noise(Vector((p.x*2.5,p.y*2.5,s)))*1.6,.16+rnd.uniform(-.1,.2))).normalized()
            d=(flow+Vector(rnd.uniform(-.2,.2,3))).normalized()*float(length*rnd.uniform(.5,1.4))
            side=d.cross(Vector((0,0,1))).normalized()*.0024
            Vg,Tg=groups[grp]; k_=len(Vg); Vg+=[p-side,p+side,p+d]; Tg.append((k_,k_+1,k_+2))
        for grp,(Vg,Tg) in enumerate(groups):
            if Vg: keep.append(mesh('hair',Vg,Tg,mat('hair%d'%grp,tuple(float(x)**2.2 for x in base[grp]),.45),False))
    return keep

# Expand, 2026-12-15: the hides other than boar and chimera must look like a real piece of that mutant's skin or fur, after the
# GRIP hide icons. So: the creature's own texture with its own colours and marks, a flat soft pelt (a few broad folds), fine fur
# lying one way. Silhouettes traced by eye on the icons' 400 px square.
# texture, rectangle, colour (sRGB), how far to that colour, gain of the texture's detail, hairs, hair length, fold height,
# roughness, outline
SKIN={
    'hide_bloodsucker':('act_krovosos_2',(.72,.08,.89,.70),(76,68,60),.5,.6,70000,.055,.05,.6,
        (30,180,60,110,130,40,230,8,290,30,370,30,378,90,340,140,300,200,260,260,210,330,190,370,90,390,60,350,70,290,35,240)),
    'hide_burer':('act_burer',(.645,.30,.80,.575),(112,66,50),.45,1.4,45000,.06,.09,.5,
        (15,130,60,90,70,30,140,15,200,30,300,20,340,60,385,90,370,150,385,230,340,280,300,330,240,380,170,360,110,300,90,240,40,200)),
    'hide_controller':('act_controller',(.47,.82,.63,.96),(146,116,108),.5,1.0,30000,.016,.035,.55,
        (30,300,30,230,70,160,140,90,220,40,330,12,378,40,365,110,320,200,270,290,200,360,120,385,60,370)),
    'hide_flesh':('act_plot',(.40,.81,.78,.95),(138,100,88),.45,.8,5000,.018,.05,.45,
        (10,190,30,100,80,30,180,40,300,80,370,140,395,190,340,250,270,330,170,355,80,310,20,270)),
    'hide_lurker':('act_himer2',(.66,.42,.90,.62),(78,80,86),.8,.9,75000,.04,.05,.6,
        (10,320,50,240,130,150,220,90,280,10,340,30,390,130,370,200,300,250,220,330,120,375,40,370)),
    'hide_pseudogiant':('act_psevdogigant',(.64,.38,.76,.72),(104,94,84),.45,1.1,40000,.04,.085,.6,
        (30,380,30,280,80,190,110,90,180,20,290,30,370,80,380,110,340,130,370,180,300,250,200,300,110,370)),
    'hide_psysucker':('act_krovosos_1',(.72,.08,.89,.70),(56,62,66),.7,1.1,14000,.028,.05,.42,
        (25,290,60,200,130,120,230,20,290,10,375,45,370,100,300,170,220,270,130,380,90,360,40,340)),
}
def skin2(n,tex,rect,colour,far,gain):
    """The rectangle of the creature's texture 4x by Real-ESRGAN: its mean moved towards the hide's colour, its own marks kept."""
    import subprocess,os
    d=B.GD+'textures_hd/'; os.makedirs(d,exist_ok=True); big=d+n+'_%s_%d_%d_%d_%d.png'%((tex,)+tuple(int(v*1000) for v in rect))
    def as_image(name,c):
        i=bpy.data.images.new(name,c.shape[1],c.shape[0],alpha=True)
        i.pixels.foreach_set(np.dstack([c[::-1],np.ones(c.shape[:2])]).astype(np.float32).ravel()); return i
    if not os.path.exists(big):
        img=bpy.data.images.load(ACT+tex+'.dds',check_existing=True); w,h=img.size
        a=np.array(img.pixels[:],np.float32).reshape(h,w,4)[::-1,:,:3]
        x0,y0,x1,y1=rect; a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
        if a.shape[0]>a.shape[1]: a=np.rot90(a)
        src=d+n+'_crop.png'; i=as_image('crop',a); i.filepath_raw=src; i.file_format='PNG'; i.save()
        subprocess.run([ESR+'realesrgan-ncnn-vulkan.exe','-i',src,'-o',big,'-n','realesrgan-x4plus','-s','4','-m',ESR+'models'],check=True,capture_output=True)
        os.remove(src)
    i=bpy.data.images.load(big,check_existing=True); w,h=i.size
    c=np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1,:,:3]
    mean=c.reshape(-1,3).mean(0); want=np.array(colour,np.float32)/255
    base=mean*(want.mean()/max(mean.mean(),.02))*(1-far)+want*far
    c=np.clip(base+(c-mean)*gain*(want.mean()/max(mean.mean(),.02))**.6,0,1).astype(np.float32)
    out=as_image(n+'_tint',c); out.pack(); return c,out
def pelt2(n,index):
    r=random.Random(n); tex,rect,colour,far,gain,hairs,length,fold_h,rough,pts=SKIN[n]
    crop,img=skin2(n,tex,rect,colour,far,gain); P=outline(pts)
    c=P-P.mean(0); w_,V_=np.linalg.eigh(np.cov(c.T)); x=V_[:,1]; x=x if x[0]>0 else -x; turn=-math.atan2(x[1],x[0])*.75
    P=c@np.array(((math.cos(turn),math.sin(turn)),(-math.sin(turn),math.cos(turn))))
    nx,ny=300,200; X=np.linspace(P[:,0].min()-.01,P[:,0].max()+.01,nx); Y=np.linspace(P[:,1].min()-.01,P[:,1].max()+.01,ny)
    gx,gy=np.meshgrid(X,Y); inside_=np.zeros(gx.shape,bool); dist=np.full(gx.shape,9.)
    for a,b in zip(P,np.roll(P,-1,0)):
        if a[1]!=b[1]: inside_^=((a[1]>gy)!=(b[1]>gy))&(gx<(b[0]-a[0])*(gy-a[1])/(b[1]-a[1])+a[0])
        e=b-a; t=np.clip(((gx-a[0])*e[0]+(gy-a[1])*e[1])/(e@e+1e-12),0,1); dist=np.minimum(dist,np.hypot(gx-a[0]-t*e[0],gy-a[1]-t*e[1]))
    s=r.random()*40; V=[]; index_={}; F=[]; UV=[]; shade=[]
    u0,u1,v0,v1=X[0],X[-1],Y[0],Y[-1]
    for j in range(ny):
        for i in range(nx):
            if not inside_[j,i]: continue
            x,y,d=X[i],Y[j],dist[j,i]
            edge=min(1,d/.16)**.5
            big=noise.noise(Vector((x*1.5+s,y*1.5,s)))                              # the slow swell of a soft skin
            crease=(1-min(1,abs(noise.noise(Vector((x*.9-y*.7+s,(y+x*.45)*2.6,s+3))))*2.6))**2   # a few folds one way
            fine=noise.fractal(Vector((x*7,y*7,s)),1,2,3)*.012
            z=.02+.11*edge+(big*1.3+crease*.9)*fold_h*edge+fine*edge
            index_[j,i]=len(V); V.append((x,y,max(.012,z))); UV.append(((x-u0)/(u1-u0),(y-v0)/(v1-v0)))
            patch=noise.fractal(Vector((x*2.2+s,y*2.2,s+5)),1,2,3)                   # lighter and darker patches
            shade.append(float(np.clip(1+patch*.3-(1-min(1,d/.2))*.22,.55,1.45)))
    for (j,i),k in index_.items():
        if (j+1,i) in index_ and (j,i+1) in index_ and (j+1,i+1) in index_: F.append((k,index_[j,i+1],index_[j+1,i+1],index_[j+1,i]))
    top=bpy.data.materials.new('pelt'); top.use_nodes=True; N=top.node_tree.nodes; L=top.node_tree.links
    b=next(q for q in N if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=rough
    t=N.new('ShaderNodeTexImage'); t.image=img; t.extension='MIRROR'
    att=N.new('ShaderNodeAttribute'); att.attribute_name='rim'; mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'
    L.new(t.outputs['Color'],mx.inputs[0]); L.new(att.outputs['Fac'],mx.inputs['Scale']); L.new(mx.outputs[0],b.inputs['Base Color'])
    g=N.new('ShaderNodeRGBToBW'); L.new(t.outputs['Color'],g.inputs[0]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.05
    L.new(g.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    o=mesh('hide',V,F,top); me=o.data
    lay=me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        for li in p.loop_indices: lay[li].uv=UV[me.loops[li].vertex_index]
    rim=me.attributes.new('rim','FLOAT','POINT').data
    for k_,v in enumerate(shade): rim[k_].value=v
    keep=[o]
    count={}
    for f_ in F:
        for a_,b_ in zip(f_,f_[1:]+f_[:1]): count[frozenset((a_,b_))]=(count.get(frozenset((a_,b_)),(0,))[0]+1,a_,b_)
    W=[]; G=[]; border=[]
    for c_,a_,b_ in count.values():
        if c_!=1: continue
        k_=len(W); A,Bv=Vector(V[a_]),Vector(V[b_]); W+=[A,Bv,Vector((Bv.x,Bv.y,.004)),Vector((A.x,A.y,.004))]; G.append((k_,k_+1,k_+2,k_+3)); border.append(a_)
    dark=tuple(float(v)**2.2 for v in np.clip(np.array(colour)/255*.6,0,1))
    keep.append(mesh('skirt',W,G,mat('under',dark,.7)))
    rnd=np.random.RandomState(index+5); h,w=crop.shape[:2]
    lum=crop.mean(2); levels=np.quantile(lum,[i/8 for i in range(1,8)])
    colours=[]
    for q in range(8):
        lo=levels[q-1] if q else 0; hi=levels[q] if q<7 else 2
        sel=crop[(lum>=lo)&(lum<=hi)]; colours.append(np.clip((sel.mean(0) if len(sel) else crop.reshape(-1,3).mean(0))*(.85+.06*q),0,1))
    groups=[([],[]) for _ in range(8)]
    at=dict((k,ji) for ji,k in index_.items())
    def hair(p,d,q,width):
        side=d.cross(Vector((0,0,1))).normalized()*width; Vg,Tg=groups[q]; k_=len(Vg); Vg+=[p-side,p+side,p+d]; Tg.append((k_,k_+1,k_+2))
    def tone(p,k):
        uu=(p.x-u0)/(u1-u0); vv=(p.y-v0)/(v1-v0); col=crop[min(h-1,max(0,int((1-vv)*h))),min(w-1,max(0,int(uu*w)))]
        return int(np.clip(np.searchsorted(levels,col.mean()*shade[k])+rnd.randint(-1,2),0,7))
    # clumps: a few hairs round one root lean together
    for f_ in rnd.randint(0,len(F),hairs//5):
        vs=[Vector(V[i]) for i in F[f_]]; p=sum((v*float(a) for v,a in zip(vs,rnd.dirichlet(np.ones(4)))),Vector())
        flow=Vector((-1,-.45+noise.noise(Vector((p.x*2,p.y*2,s)))*2.2,.1)).normalized(); long=length*rnd.uniform(.6,1.5); q=tone(p,F[f_][0])
        lift=rnd.uniform(0,.35)
        for _ in range(5):
            d=(flow+Vector((rnd.uniform(-.18,.18),rnd.uniform(-.18,.18),lift))).normalized()*float(long*rnd.uniform(.7,1.2))
            hair(p+Vector((rnd.uniform(-.012,.012),rnd.uniform(-.012,.012),0)),d,q,.0017)
    # fur over the cut edge, pointing out, so the outline is ragged and soft
    mid=Vector((float(P[:,0].mean()),float(P[:,1].mean()),0))
    for k in [border[i] for i in rnd.randint(0,len(border),min(9000,hairs//6))]:
        p=Vector(V[k]); out=p-mid; out.z=0
        d=(out.normalized()+Vector((rnd.uniform(-.7,.7),rnd.uniform(-.7,.7),rnd.uniform(-.1,.3)))).normalized()*float(length*rnd.uniform(.3,.9))
        hair(p,d,tone(p,k),.0016)
    for q,(Vg,Tg) in enumerate(groups):
        if Vg: keep.append(mesh('hair',Vg,Tg,mat('hair%d'%q,tuple(float(x)**2.2 for x in colours[q]),.45),False))
    return keep
