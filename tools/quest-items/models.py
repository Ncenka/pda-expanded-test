"""Own models for fetch-quest items whose game model does not render well (Expand, 2026-12-18): guitar, harmonica, hand watch and
the two night-vision headlamps. exec'd by items.py after review.py (uses its helpers: _pbr, _rbox, _turn, _bake, _move, _clear, mesh,
tube, image, textured). Built lying on z=0, longest side along X; one unit is about half a metre for the guitar, 10 cm for the
harmonica, 3.6 cm for the watch and 20 cm for the headlamps."""

def cull(objs):
    """Back faces see through, as the game draws them: models with a reversed copy of a face (the guitar's dark inner top)
    otherwise show both in stripes."""
    for m in {s.material for o in objs for s in o.material_slots}:
        N=m.node_tree.nodes; L=m.node_tree.links; out=next(n for n in N if n.type=='OUTPUT_MATERIAL')
        if not out.inputs['Surface'].links or m.get('culled'): continue
        m['culled']=1; src=out.inputs['Surface'].links[0].from_socket
        g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader')
        L.new(g.outputs['Backfacing'],x.inputs[0]); L.new(src,x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); L.new(x.outputs[0],out.inputs['Surface'])
GUITAR_LEAN,GUITAR_ROLL,GUITAR_YAW=16,-9,14     # degrees: back from upright, sideways, turn
def guitar_scene(n):
    """The game's guitar standing on old floor boards, leaning back against a wall (Expand, 2026-12-18)."""
    k=put(MODEL[n],(0,0,0),None)
    a,b=bounds(k); P=[v.co for o in k for v in o.data.vertices]
    wide=lambda s: max((abs(p.x) for p in P if (p.y-a.y if s<0 else b.y-p.y)<(b.y-a.y)*.25),default=0)
    neck=1 if wide(-1)>wide(1) else -1                          # the body is the wider end
    R=(Matrix.Rotation(math.radians(GUITAR_YAW),4,'Z')@Matrix.Rotation(math.radians(GUITAR_ROLL),4,'Y')
       @Matrix.Rotation(math.radians(90-GUITAR_LEAN),4,'X')@Matrix.Rotation(0 if neck>0 else math.pi,4,'Z'))   # neck up, top to the camera
    for o in k: o.data.transform(R@Matrix.Translation(-(a+b)/2)); o.data.update()
    a,b=bounds(k); s=1.5/(b.z-a.z)
    for o in k: o.data.transform(Matrix.Scale(s,4)@Matrix.Translation((-(a.x+b.x)/2,-(a.y+b.y)/2,-a.z))); o.data.update()
    sharpen(k); B.tint(k,(1,1,1),0,1.35); cull(k)
    a,b=bounds(k); mid=(a+b)/2; u=1.5/1.0; kind,i=place(n)
    el=math.radians(14); B.camera((0,mid.y-5*math.cos(el),mid.z+5*math.sin(el)),(0,mid.y,mid.z),60); fit(k,.9)
    r=random.Random('set'+n); M=Matrix.Translation((0,a.y-1.2,0))@Matrix.Diagonal((u*3,u,u,1))
    PROPS['oldwood'](M,r,(b.y-a.y+1.25)/u,[])
    _wall(r,b.y+.004,u,'ston/ston_beton_ch_01')
    sunlight(i); depth_of_field(mid,2.2)
    return k

def _spline(P,per=10,closed=True):
    """Catmull-Rom curve through the points (x, y)."""
    P=[np.array(p,float) for p in P]; n=len(P); out=[]
    for i in range(n if closed else n-1):
        a,b,c,d=P[(i-1)%n],P[i],P[(i+1)%n],P[(i+2)%n]
        for t in np.linspace(0,1,per,endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return out
def _subdivided(o,cuts):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True); bm.to_mesh(o.data); bm.free(); return o
def _arch(o,fn):
    for v in o.data.vertices: v.co.z+=fn(v.co.x,v.co.y)
    o.data.update(); return o
def _x(o,at=(0,0,0)):
    """A solid of revolution about Z, laid along X."""
    return _move(o,Matrix.Translation(at)@Matrix.Rotation(math.radians(90),4,'Y'))
def _outline(name,pts,z0,z1,m,m_top=None,round_=.012):
    """Flat outline (list of x, y) from z0 to z1 with softly rounded rims; the top face may have a material of its own."""
    c=np.mean(pts,axis=0); V=[]; F=[]; n=len(pts)
    rings=[(z0,1-round_),(z0+round_,1.),(z1-round_,1.),(z1,1-round_)]
    for z,s in rings: V+=[(c[0]+(p[0]-c[0])*s,c[1]+(p[1]-c[1])*s,z) for p in pts]
    for r in range(len(rings)-1):
        for i in range(n): j=(i+1)%n; F.append((r*n+i,r*n+j,(r+1)*n+j,(r+1)*n+i))
    F.append(tuple(range(n-1,-1,-1))); F.append(tuple(range(3*n,4*n)))
    o=mesh(name,V,F,m)
    if m_top: o.data.materials.append(m_top); o.data.polygons[len(o.data.polygons)-1].material_index=1
    o.data.set_sharp_from_angle(angle=math.radians(50)); return o

def _maps(name,col,metal,rough,bump=None,bump_strength=.4):
    """A material from painted maps (numpy arrays, row 0 at the bottom): colour, metal, roughness and an optional height."""
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    def tex(a,key,data=True):
        t=N.new('ShaderNodeTexImage'); t.image=image(name+key,a if a.ndim==3 else np.dstack([a]*3)); t.interpolation='Cubic'
        if data: t.image.colorspace_settings.name='Non-Color'
        return t
    L.new(tex(col,'c',False).outputs[0],b.inputs['Base Color']); L.new(tex(metal,'m').outputs[0],b.inputs['Metallic']); L.new(tex(rough,'r').outputs[0],b.inputs['Roughness'])
    if bump is not None:
        k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump_strength; k.inputs['Distance'].default_value=.01
        L.new(tex(bump,'b').outputs[0],k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal'])
    return m
def _brushed(h,w,seed,base=.62,amount=.07):
    """Brushed steel: fine streaks along the width."""
    r=np.random.RandomState(seed); s=r.rand(h,1)*.7+r.rand(h,w//64+2).repeat(64,1)[:,:w]*.3
    s=np.cumsum(np.pad(s,((2,2),(0,0)),'edge'),0); s=(s[4:]-s[:-4])/4
    return base+amount*(s-s.mean())/(s.std()+1e-6)*.5+(fbm(h,w,300,seed+1)-.5)*.08

def _age_maps(col,met,rou,hgt,H,W,seed=21):
    """Years in a pocket: tarnish patches, light scratches (mostly along the length), grease and grime in the corners, and
    rust freckles on the steel. Works in place on the maps of harmonica_skin."""
    r=np.random.RandomState(seed); metal=met>.5
    p=np.clip((fbm(H,W,150,seed)-.5)*3,0,1); col[metal]=col[metal]*((1-.3*p[metal])[:,None]*np.array([.97,.97,.98]))
    rou[metal]=np.clip(rou[metal]+.2*p[metal],0,1)
    for i in range(520):
        x=r.randint(0,W); y=r.randint(0,H); a=r.normal(0,.25) if i%4 else r.uniform(0,math.pi); L=r.randint(15,150); t=np.arange(L)
        xs=(x+t*math.cos(a)).astype(int); ys=(y+t*math.sin(a)).astype(int); ok=(xs>=0)&(xs<W)&(ys>=0)&(ys<H); xs,ys=xs[ok],ys[ok]
        hit=metal[ys,xs]; xs,ys=xs[hit],ys[hit]; col[ys,xs]=np.minimum(col[ys,xs]*1.0+.28*(r.rand()*.6+.4),.95); hgt[ys,xs]=-.4
    g=np.clip((fbm(H,W,28,seed+2)-.55)*4,0,1)*.4; gy=np.arange(H)[:,None]%(H//4)/(H//4); g=np.maximum(g,np.clip(.15-np.minimum(gy,1-gy),0,1)*3.5)
    col*=(1-g*.55)[...,None]*np.array([1,.97,.93])
    rust=metal&(fbm(H,W,34,seed+3)>.7)&(fbm(H,W,8,seed+4)>.6)
    col[rust]=(.38,.17,.07); rou[rust]=.9; met[rust]=.25; hgt[rust]=.5
    for a in (col,): np.clip(a,0,1,out=a)

# --- harmonica: the game's model with a texture of our own -----------------------------
def harmonica_skin(k):
    """The game model's UVs fall in an empty part of the guitar texture (black in game too), so it gets its own UVs and
    maps after Kos' GRIP icon (reference only): brushed steel covers, brass reed plates, a dark comb with ten square holes on
    the front (-y), screws on the end tabs. Sizes are read from the model, so the camera may scale it freely."""
    a,b=bounds(k); W,H=2048,1024
    col=np.zeros((H,W,3)); met=np.zeros((H,W)); rou=np.zeros((H,W)); hgt=np.zeros((H,W))
    def band(v0,v1): return slice(int(v0*H),int(v1*H))
    # covers (top half of the image): u = x, v = .5 + .5 y
    c=_brushed(H//2,W,3,.6); top=band(.5,1); col[top]=np.dstack([c*1.0,c*1.01,c*1.04]); met[top]=.75; rou[top]=.62+(fbm(H//2,W,80,5)-.5)*.12
    y,x=np.mgrid[0:H//2,0:W]/np.array([H//2,W])[:,None,None]
    tab=(x<.088)|(x>.912); col[top][tab]*=.82
    for sx in (.045,.955):                                        # screw heads with a slot
        d=np.hypot((x-sx)*W,(y-.5)*H/2); s=d<22; col[top][s]=(.5,.5,.52); hgt[top][s]=np.sqrt(np.clip(1-(d[s]/22)**2,0,1))
        col[top][(d<22)&(abs((y-.5)*H/2-(x-sx)*W*.3)<3.5)]=(.08,.08,.08)
        col[top][(d>=22)&(d<26)]*=.45
    edge=np.minimum(y,1-y); col[top]*=np.clip(.6+edge*8,0,1)[...,None]**.5
    # sides: front v .25-.5, back v 0-.25; u = x, inside a band z runs 0..1
    for v0,front in ((.25,True),(0,False)):
        sl=band(v0,v0+.25); h=sl.stop-sl.start; zz,x=np.mgrid[0:h,0:W]/np.array([h,W])[:,None,None]
        cs=np.zeros((h,W,3)); m=np.zeros((h,W)); r=np.zeros((h,W)); g=np.zeros((h,W))
        st=_brushed(h,W,7+front,.6); cs[:]=np.dstack([st,st*1.01,st*1.04]); m[:]=.75; r[:]=.62
        brass=((zz>.27)&(zz<.34))|((zz>.66)&(zz<.73)); cs[brass]=(.72,.5,.2); r[brass]=.35
        comb=(zz>=.34)&(zz<=.66); wood=.13+(fbm(h,W,40,11)-.5)*.06
        cs[comb]=np.dstack([wood*1.6,wood*.9,wood*.5])[comb]; m[comb]=0; r[comb]=.5
        if front:
            for i in range(10):
                cx=.19+i*(.62/9); hole=(abs(x-cx)<.021)&(zz>.39)&(zz<.61)
                cs[hole]=(.012,.01,.009); r[hole]=.9; g[hole]=-1
                rim=(abs(x-cx)<.025)&(zz>.375)&(zz<.625)&~hole; cs[rim]*=.6
        else:
            slit=comb&(zz>.47)&(zz<.53)&(x>.16)&(x<.84); cs[slit]=(.02,.02,.02); r[slit]=.9
        cs[((x<.1)|(x>.9))&comb]=(.55,.4,.18)                 # brass ends of the comb
        col[sl]=cs; met[sl]=m; rou[sl]=r; hgt[sl]=g
    _age_maps(col,met,rou,hgt,H,W)
    mat_=_maps('harmonica',col,met,rou,hgt,.6)
    for o in k:
        me=o.data; me.materials.clear(); me.materials.append(mat_); uv=me.uv_layers.active or me.uv_layers.new()
        for p in me.polygons:
            n=p.normal
            for li in p.loop_indices:
                v=me.vertices[me.loops[li].vertex_index].co; X=(v.x-a.x)/(b.x-a.x); Y=(v.y-a.y)/(b.y-a.y); Z=(v.z-a.z)/(b.z-a.z)
                if abs(n.y)>.9: uv.data[li].uv=(X,(.25 if n.y<0 else 0)+.25*Z)
                elif abs(n.x)>.9: uv.data[li].uv=(.01+.04*Y,.55+.4*Z)
                else: uv.data[li].uv=(X,.5+.5*Y)
            p.use_smooth=False

# --- hand watch ------------------------------------------------------------------
def _disc(name,r,z,m,n=96):
    """Flat disc facing up with UVs 0..1 across, for a printed dial."""
    V=[(0,0,z)]+[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    F=[(0,1+i,1+(i+1)%n) for i in range(n)]; o=mesh(name,V,F,m); uv=o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: v=o.data.vertices[o.data.loops[li].vertex_index].co; uv.data[li].uv=(v.x/(2*r)+.5,v.y/(2*r)+.5)
    return o
def _dial_image():
    """Silver-white dial (12 towards -x): faint sunburst, minute track, short batons; the print is real text added as geometry."""
    h=w=2048; y,x=np.mgrid[0:h,0:w].astype(float); X=(x/w-.5); Y=(y/h-.5); rad=np.hypot(X,Y); ang=np.degrees(np.arctan2(Y,-X))%360
    a=np.zeros((h,w,3))+(.9,.9,.87); a*=(1+.025*np.cos(np.radians(ang*90)))[...,None]; a*=(1-.12*np.clip(rad*2,0,1)**4)[...,None]
    for k in range(60):
        d=abs((ang-k*6+180)%360-180)*rad*2*math.pi/360*w; five=k%5==0
        if five: continue
        a[(d<2.2)&(rad>.45)&(rad<.475)]=(.12,.12,.13)
    a[(abs(rad-.476)<.0015)]=(.2,.2,.2); a[(abs(rad-.449)<.001)]=(.35,.35,.35)
    return a
def _poly(name,pts,z,m,th=.006):
    """A flat shape (x, y points, convex or star-like around its first point) th thick."""
    n=len(pts); V=[(x,y,z) for x,y in pts]+[(x,y,z+th) for x,y in pts]
    F=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=mesh(name,V,F,m,False); return o
def _hand(name,length,w,tail,phi,z,m):
    """A tapered leaf hand from the centre, clock angle phi (clockwise from 12, 12 towards -x)."""
    o=_poly(name,[(-tail,0),(0,-w/2),(length*.75,-w*.38),(length,0),(length*.75,w*.38),(0,w/2)],z,m,.007)
    o.data.transform(Matrix.Rotation(math.radians(180-phi),4,'Z')); return o
def _text(body,size,at,m,z,bold=False):
    """Real lettering (Arial) flat on the dial, reading from 6 to 12 (12 towards -x)."""
    c=bpy.data.curves.new('t','FONT'); c.body=body; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.0015
    c.font=bpy.data.fonts.load('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),check_existing=True)
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); c.materials.append(m)
    o.matrix_world=Matrix.Translation((at[0],at[1],z))@Matrix.Rotation(math.radians(90),4,'Z')
    return _bake([o])[0]
def _strip(name,path,L,w0,w1,th,m,n=90):
    """A strap: cross-section with rounded edges swept along path(s) -> (x, z) for s in 0..L, width w0 -> w1; UV u = s/L, v across."""
    sec=[(-.5,.2),(-.47,0),(.47,0),(.5,.2),(.5,.8),(.47,1),(-.47,1),(-.5,.8)]; V=[]; F=[]; U=[]
    for i in range(n+1):
        s=L*i/n; x,z=path(s); x2,z2=path(min(L,s+1e-3)) if i<n else path(s); x1,z1=path(max(0,s-1e-3))
        tx,tz=x2-x1,z2-z1; l=math.hypot(tx,tz) or 1; nx,nz=-tz/l,tx/l
        wd=w0+(w1-w0)*(i/n)**2
        for u,v in sec: V.append((x+nx*th*v,u*wd,z+nz*th*v)); U.append((i/n,u+.5))
    k=len(sec)
    for i in range(n):
        for j in range(k): F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    F.append(tuple(range(k-1,-1,-1))); F.append(tuple(range(n*k,n*k+k)))
    o=mesh(name,V,F,m); uv=o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: uv.data[li].uv=U[o.data.loops[li].vertex_index]
    o.data.set_sharp_from_angle(angle=math.radians(60)); return o
def _leather(name,L,holes=()):
    """Dark brown calf leather after GRIP's watch: grain, darker painted edges, cream stitching along both edges, punched holes."""
    h,w=256,int(256*L*1.6); g=fbm(h,w,6,21,3); g2=fbm(h,w,30,22)
    y,x=np.mgrid[0:h,0:w]/np.array([h,w])[:,None,None]
    base=np.array((.16,.07,.035))*(.8+.45*g2[...,None])*(.9+.2*g[...,None]); edge=np.minimum(y,1-y)
    base*=np.clip(.55+edge*9,0,1)[...,None]
    rough=.55+.15*g; hgt=g*.5
    st=(np.abs(edge-.09)<.012)&(((x*w)//14)%2==0)&(x<.97); base[st]=(.55,.47,.33); hgt[st]=.9; rough[st]=.8
    for hx in holes:
        d=np.hypot((x-hx)*w,(y-.5)*h); base[d<9]=(.01,.006,.004); hgt[d<9]=-1; rough[d<9]=.95; base[(d>=9)&(d<12)]*=.6
    return _maps(name,base,np.zeros((h,w)),rough,hgt,.35)
def hand_watch():
    """A Soviet mechanical wristwatch lying face up (12 towards -x), after GRIP's icon: polished steel case under a domed
    crystal, silver dial with batons and lettering, tapered hands with a red seconds hand, dark leather straps that leave the
    lugs and fall to the table, a steel buckle and a keeper."""
    steel=_pbr('wsteel',(.8,.81,.84),.12,1.); brushed=_pbr('wbrushed',(.74,.75,.78),.3,1.,.05,400); dial=textured('dial',image('dial',_dial_image()),.35)
    ink=_pbr('ink',(.03,.03,.035),.4); hand=_pbr('hand',(.03,.03,.04),.2,.8); red=_pbr('red',(.55,.03,.02),.35)
    baton=_pbr('baton',(.82,.83,.86),.1,1.)
    R=.5; out=[_turn([(0,0),(R*.9,0),(R*.98,.02),(R*1.02,.06),(R*1.04,.12),(R*1.02,.16),(R*.98,.18),(R*.92,.2),(R*.9,.2),(R*.9,.16)],steel,160)]
    out.append(_turn([(R*.9,.2),(R*.95,.205),(R*.95,.215),(R*.9,.215)],brushed,160))
    out.append(_disc('dial',R*.9,.172,dial))
    for k_ in range(12):
        t=math.radians(180-k_*30); L_=.07 if k_%3 else .1; c,s=math.cos(t),math.sin(t); r0=R*.9*.83
        o=_rbox(L_,.022 if k_%3 else .03,.008,.003,baton,(0,0,.172)); o.data.transform(Matrix.Translation((c*(r0-L_/2),s*(r0-L_/2),0))@Matrix.Rotation(t,4,'Z')); out.append(o)
    out.append(_text('\u0420\u0410\u041a\u0415\u0422\u0410',.055,(-.17,0),ink,.173,True)); out.append(_text('\u0421\u0414\u0415\u041b\u0410\u041d\u041e \u0412 \u0421\u0421\u0421\u0420',.022,(.22,0),ink,.173))
    out.append(_text('2609',.026,(.15,0),ink,.173))
    out+=[_hand('hh',.24,.045,.05,305,.181,hand),_hand('mh',.36,.035,.06,60,.19,hand),_hand('sh',.4,.008,.1,200,.199,red)]
    out.append(_turn([(0,0),(.02,0),(.02,.012),(0,.012)],hand,32,'cap')); _move(out[-1],Matrix.Translation((0,0,.205)))
    out.append(_turn([(0,0),(R*.92,0),(R*.88,.03),(R*.7,.055),(0,.065)],_clear('crystal',.01,.3,(.98,.99,1),.02),96)); _move(out[-1],Matrix.Translation((0,0,.205)))
    for sx in (-1,1):
        for sy in (-1,1):
            o=_rbox(.2,.07,.06,.025,steel,(0,0,0)); o.data.transform(Matrix.Translation((sx*.56,sy*.23,.07))@Matrix.Rotation(math.radians(-sx*12),4,'Y')); out.append(o)
    crown=_turn([(0,0),(.05,0),(.055,.01),(.055,.06),(.05,.07),(0,.07)],brushed,18); out.append(_move(crown,Matrix.Translation((0,R*1.03,.1))@Matrix.Rotation(math.radians(-90),4,'X')))
    out.append(_move(_turn([(0,0),(.03,0),(.03,.03),(0,.03)],steel,24),Matrix.Translation((0,R*1.0,.1))@Matrix.Rotation(math.radians(-90),4,'X')))
    def fall(x0,sign,L,flat):
        """Leaves the lug at z .1 and reaches the table after .35."""
        def p(s):
            x=x0+sign*s; t=min(1,s/.4); return x,.1*(1-t*t*(3-2*t))+.0*t
        return p
    Ls,Ll=1.2,1.5; zt=.035
    out.append(_strip('strap6',fall(.6,1,Ls,0),Ls,.4,.36,zt,_leather('leather6',Ls,[.4+i*.1 for i in range(5)])))
    out.append(_strip('strap12',fall(-.6,-1,Ll,0),Ll,.4,.38,zt,_leather('leather12',Ll)))
    xe=-.6-Ll                                   # buckle at the end of the 12 o'clock strap
    out.append(_bake([tube([Vector((xe+.02,-.22,.02)),Vector((xe-.12,-.24,.025)),Vector((xe-.2,0,.03)),Vector((xe-.12,.24,.025)),Vector((xe+.02,.22,.02))],.022,.022,steel)])[0])
    out.append(_bake([tube([Vector((xe+.02,-.23,.02)),Vector((xe+.02,.23,.02))],.018,.018,steel)])[0])
    out.append(_bake([tube([Vector((xe+.02,0,.03)),Vector((xe-.19,0,.045))],.012,.012,steel)])[0])
    out.append(_rbox(.06,.44,.07,.02,_leather('keeper',.2),(xe+.18,0,0)))
    return out

# --- night-vision goggles --------------------------------------------------------
# After Kos' GRIP icons (reference only): matte black housings with worn edges, fine grain, seams, screws, white markings.
# Units: 1 = about 10 cm; optical axis along Y, the objectives towards -y (the camera), lying on z=0.
def _y(o,at=(0,0,0),back=False):
    """A solid of revolution about Z, pointing towards -y (front) or +y (back)."""
    return _move(o,Matrix.Translation(at)@Matrix.Rotation(math.radians(-90 if back else 90),4,'X'))
def _along_x(o,at=(0,0,0),sign=1):
    """A solid of revolution about Z, pointing towards +x (sign 1) or -x."""
    return _move(o,Matrix.Translation(at)@Matrix.Rotation(math.radians(90*sign),4,'Y'))
def _ribs(r,z0,z1,step,depth=.012):
    """Knurled ring profile: (radius, z) points from z0 to z1."""
    P=[]; z=z0
    while z<z1-1e-6: P+=[(r,z),(r,z+step*.15),(r+depth,z+step*.3),(r+depth,z+step*.7),(r,z+step*.85)]; z+=step
    return P+[(r,z1)]
def _gear(name,r,w,teeth,depth,m):
    """A knurled wheel: a toothed outline w thick, its axis along Z."""
    P=[]
    for i in range(teeth*2):
        a=math.pi*i/teeth; rr=r if i%2==0 else r-depth; P.append((rr*math.cos(a),rr*math.sin(a)))
    o=_poly(name,P,-w/2,m,w); o.data.set_sharp_from_angle(angle=math.radians(30)); return o
def _glass(name,tint):
    """Coated objective glass: almost black, with a coloured sheen and sharp reflections."""
    m=mat(name,(.004,.006,.006),.04); b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Coat Tint'].default_value=(*tint,1)
    b.inputs['Specular IOR Level'].default_value=.8; return m
def _worn(name,col,rough,wear=(.1,.1,.105),grain=900,grain_strength=.18,age=1.,scratch=.55):
    """Matte black finish: fine sand grain, rougher blotches, edges rubbed lighter and smoother (convex edges found with
    inside ambient occlusion)."""
    m=_pbr(name,col,rough); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeNewGeometry')
    t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=grain; t.inputs['Detail'].default_value=2; L.new(g.outputs['Position'],t.inputs['Vector'])
    k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=grain_strength; k.inputs['Distance'].default_value=.005; L.new(t.outputs[0],k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal'])
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inside=True; ao.samples=8; ao.inputs['Distance'].default_value=.025
    e=N.new('ShaderNodeMapRange'); e.inputs['From Min'].default_value=.7; e.inputs['From Max'].default_value=.97; e.inputs['To Min'].default_value=1; e.inputs['To Max'].default_value=0
    L.new(ao.outputs['AO'],e.inputs['Value'])
    v=N.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value=40; L.new(g.outputs['Position'],v.inputs['Vector'])
    s=N.new('ShaderNodeMath'); s.operation='MULTIPLY'; L.new(e.outputs[0],s.inputs[0]); L.new(v.outputs[0],s.inputs[1])
    def mix(f,a,b2):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; L.new(f,n.inputs[0])
        for i,x in ((6,a),(7,b2)):
            if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
            else: L.new(x,n.inputs[i])
        return n.outputs[2]
    # scratches: thin lines (noise stretched along one axis, thresholded) rub the finish off
    for sc_,seed in (((300,6,6),1),((6,300,6),2)):
        sm=N.new('ShaderNodeMapping'); sm.inputs['Scale'].default_value=sc_; L.new(g.outputs['Position'],sm.inputs['Vector'])
        sn=N.new('ShaderNodeTexNoise'); sn.inputs['Scale'].default_value=1.3+seed*.4; sn.inputs['Detail'].default_value=1; L.new(sm.outputs[0],sn.inputs['Vector'])
        sr=N.new('ShaderNodeMapRange'); sr.inputs['From Min'].default_value=.665; sr.inputs['From Max'].default_value=.675; sr.inputs['To Max'].default_value=scratch; L.new(sn.outputs[0],sr.inputs['Value'])
        ad=N.new('ShaderNodeMath'); ad.operation='ADD'; ad.use_clamp=True; L.new(s.outputs[0],ad.inputs[0]); L.new(sr.outputs[0],ad.inputs[1]); s=ad
    # dirt packed into crevices and dust settled on upward faces, both blotchy
    ao2=N.new('ShaderNodeAmbientOcclusion'); ao2.samples=8; ao2.inputs['Distance'].default_value=.05
    cv=N.new('ShaderNodeMapRange'); cv.inputs['From Min'].default_value=.3; cv.inputs['From Max'].default_value=.9; cv.inputs['To Min'].default_value=age; cv.inputs['To Max'].default_value=0
    L.new(ao2.outputs['AO'],cv.inputs['Value'])
    bl=N.new('ShaderNodeTexNoise'); bl.inputs['Scale'].default_value=9; bl.inputs['Detail'].default_value=4; L.new(g.outputs['Position'],bl.inputs['Vector'])
    bm_=N.new('ShaderNodeMath'); bm_.operation='MULTIPLY'; L.new(cv.outputs[0],bm_.inputs[0]); L.new(bl.outputs[0],bm_.inputs[1])
    nz=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'],nz.inputs[0])
    du=N.new('ShaderNodeMapRange'); du.inputs['From Min'].default_value=.55; du.inputs['From Max'].default_value=1; du.inputs['To Max'].default_value=.55*age; L.new(nz.outputs['Z'],du.inputs['Value'])
    dn=N.new('ShaderNodeMath'); dn.operation='MULTIPLY'; L.new(du.outputs[0],dn.inputs[0]); L.new(bl.outputs[0],dn.inputs[1])
    c1=mix(s.outputs[0],(*col,)[:3],(*wear,)[:3]); c2=mix(bm_.outputs[0],c1,(.07,.058,.042)); c3=mix(dn.outputs[0],c2,(.2,.18,.15))
    L.new(c3,b.inputs['Base Color'])
    r=N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough+.08; r.inputs['To Max'].default_value=rough-.2
    L.new(s.outputs[0],r.inputs['Value']); L.new(r.outputs[0],b.inputs['Roughness'])
    return m
def _nv_mats():
    return (_worn('nv_body',(.012,.012,.013),.6,(.22,.22,.23)),_worn('nv_rubber',(.006,.006,.006),.85,(.07,.07,.07),500,.25),
        _worn('nv_metal',(.02,.02,.022),.42,(.4,.4,.42),1400,.08),_pbr('nv_seam',(.002,.002,.002),.9),_pbr('nv_paint',(.78,.78,.74),.6))
def _screw(at,axis,m,slot,r=.022):
    """A cheese-head screw with a cross recess, its head facing axis ('z', '-y', 'x', '-x')."""
    out=[_turn([(0,0),(r,0),(r,.008),(r*.85,.014),(0,.016)],m,20,'screw')]
    for a in (0,90): o=_rbox(r*1.4,r*.28,.01,.002,slot,(0,0,.01)); o.data.transform(Matrix.Rotation(math.radians(a+20),4,'Z')); out.append(o)
    R={'z':Matrix(),'-y':Matrix.Rotation(math.radians(90),4,'X'),'y':Matrix.Rotation(math.radians(-90),4,'X'),
       'x':Matrix.Rotation(math.radians(90),4,'Y'),'-x':Matrix.Rotation(math.radians(-90),4,'Y')}[axis]
    for o in out: _move(o,Matrix.Translation(at)@R)
    return out
def _mark(body,size,at,m,turn=0,bold=False):
    """White lettering painted on a top face (z = at[2]), reading along +x turned by turn degrees."""
    o=_text(body,size,(at[0],at[1]),m,at[2],bold); o.data.transform(Matrix.Translation((at[0],at[1],0))@Matrix.Rotation(math.radians(turn-90),4,'Z')@Matrix.Translation((-at[0],-at[1],0)))
    return o
def _objective(r,ln,body,rub,alu,glass,seam,at):
    """Lens tube (towards -y): barrel with a seam, focus ring with fine knurling and a grip lug, front rim, a retaining ring
    and coated glass set deep inside."""
    T=lambda prof,m,n=72: _y(_turn(prof,m,n),at)
    out=[T([(r*.97,0),(r*.97,ln*.3)],body),T([(r*.99,ln*.14),(r*.99,ln*.16)],seam)]
    out.append(T([(r*.97,ln*.3),(r*1.01,ln*.32)]+_ribs(r*1.01,ln*.32,ln*.72,ln*.028,.007)+[(r*1.01,ln*.74),(r*.99,ln*.76)],rub,96))
    out.append(T([(r*.99,ln*.76),(r*1.03,ln*.78),(r*1.03,ln*.97),(r*1.0,ln),(r*.84,ln),(r*.82,ln*.97),(r*.82,ln*.88)],body))
    out.append(T([(r*.82,ln*.88),(r*.74,ln*.87),(r*.74,ln*.82)],alu,64))
    out.append(T([(0,ln*.8),(r*.74,ln*.8)],glass,64))
    lug=_rbox(.06,ln*.3,.05,.015,rub,(0,0,0)); out.append(_move(lug,Matrix.Translation((at[0]+r*.72,at[1]-ln*.52,at[2]+r*.72))@Matrix.Rotation(math.radians(-45),4,'Y')))
    return out
def _eyepiece(r,ln,cup,body,rub,seam,glass,at):
    """Eyepiece (towards +y): barrel, knurled dioptre ring with a white index, soft rubber eye cup with folds."""
    T=lambda prof,m,n=64: _y(_turn(prof,m,n),at,True)
    out=[T([(r,0),(r,ln*.35)],body),T([(r*1.01,ln*.33),(r*1.01,ln*.36)],seam)]
    out.append(T(_ribs(r*1.03,ln*.36,ln*.66,ln*.04,.006),rub,80))
    out.append(T([(r*1.03,ln*.66),(r*1.08,ln*.7),(r*1.12,ln*.78),(cup*.82,ln*.86),(cup*.86,ln*.92),(cup*.94,ln*1.02),(cup,ln*1.14),(cup*.97,ln*1.2),(cup*.88,ln*1.21),
        (cup*.84,ln*1.12),(r*.98,ln*.95),(r*.88,ln*.88)],rub,80))
    out.append(T([(0,ln*.8),(r*.88,ln*.8)],glass,48)); return out
def _cap(r,at,rub,turn=0):
    """A rubber lens cap lying open side down, a short tether loop on its rim."""
    o=_turn([(0,.1),(r*.9,.1),(r,.09),(r*1.04,.04),(r*1.04,0),(r*.96,0),(r*.95,.07),(0,.08)],rub,72,'cap')
    t=_rbox(.14,.07,.02,.008,rub,(r*1.05+.05,0,0))
    for x in (o,t): _move(x,Matrix.Translation(at)@Matrix.Rotation(math.radians(turn),4,'Z'))
    return [o,t]
def device_torch_nv_1():
    """1PN93-1 after GRIP's left NV icon: biocular goggles, one objective low in the middle, two eyepieces with eye cups,
    battery compartment and switch on the sides, mount shoe, IR lamp, screws, seams, markings, a tethered lens cap."""
    body,rub,alu,seam,paint=_nv_mats(); glass=_glass('nv_glass1',(.25,1,.5)); eye=_glass('nv_eye1',(.55,.6,1))
    out=[_rbox(1.0,.62,.5,.055,body,(0,.02,.2),seg=2)]                    # squared machined body, not a pill
    out.append(_rbox(.52,.56,.32,.05,body,(0,-.1,.04),seg=2))
    out.append(_rbox(1.008,.64,.012,.002,seam,(0,.02,.43)))                      # clamshell split line round the body
    for sx in (-1,1):                                                            # grip ridges on both sides
        for i in range(7): out.append(_rbox(.03,.03,.3,.006,body,(sx*.508,-.2+i*.075,.32)))
    out.append(_rbox(.34,.014,.17,.006,alu,(-.05,.338,.24)))                     # data plate on the back
    for x,z in ((-.2,.26),(.1,.26),(-.2,.38),(.1,.38)): out+=_screw((x,.347,z),'y',alu,seam,.016)                         # the objective's housing under the body
    out.append(_y(_turn([(0,0),(.27,0),(.27,.05),(.24,.08),(0,.08)],body,72),(0,-.36,.28)))
    out+=_objective(.21,.42,body,rub,alu,seam,glass,(0,-.42,.28))
    for sx in (-1,1):
        out.append(_y(_turn([(.155,-.02),(.155,.06),(.15,.07)],body,64),(sx*.29,.31,.48),True))
        out+=_eyepiece(.13,.3,.19,body,rub,seam,eye,(sx*.29,.38,.48))
        out.append(_rbox(.012,.03,.004,.002,paint,(sx*.29,.43,.48+.131)))
    out+=[_rbox(.3,.2,.05,.012,alu,(.04,.04,.7)),_rbox(.24,.2,.05,.01,alu,(.04,.04,.75)),_rbox(.3,.025,.035,.006,seam,(.04,-.04,.755)),
        _rbox(.3,.025,.035,.006,seam,(.04,.12,.755)),_rbox(.05,.12,.04,.01,alu,(.21,.04,.73))]
    out.append(_mark('1\u041f\u041d93-1',.05,(-.24,.01,.701),paint,90,True)); out.append(_mark('\u2116 7041',.03,(-.17,.01,.701),paint,90))
    for sx in (-1,1): out+=_screw((sx*.3,.13,.7),'z',alu,seam)
    out.append(_rbox(.012,.05,.004,.002,paint,(.585,-.06,.54)))
    for sx in (-1,1): out+=_screw((sx*.36,-.29,.32),'-y',alu,seam)
    out.append(_along_x(_turn([(0,0),(.15,0),(.15,.05),(.14,.06)],body,64),(-.49,.02,.45),-1))
    out.append(_along_x(_turn([(0,0),(.135,0)]+_ribs(.135,0,.12,.02,.008)+[(.12,.15),(.06,.16),(0,.16)],alu,72),(-.54,.02,.45),-1))
    out.append(_bake([tube([Vector((-.7,.02+.05*math.cos(a),.45+.05*math.sin(a))) for a in np.linspace(0,2*math.pi,9)],.012,.012,alu)])[0])
    out.append(_along_x(_turn([(0,0),(.05,0),(.05,.05),(0,.05)],body,32),(.49,-.06,.48)))
    sw=_gear('switch',.07,.06,14,.01,alu); out.append(_move(sw,Matrix.Translation((.56,-.06,.48))@Matrix.Rotation(math.radians(90),4,'Y')))
    out.append(_rbox(.1,.14,.14,.03,body,(.3,-.33,.46)))
    out.append(_y(_turn([(0,0),(.05,0),(.05,.04),(.045,.045)],alu,32),(.3,-.4,.53)))
    out.append(_y(_turn([(0,.04),(.045,.04)],_clear('ir1',.15,.8,(.9,.35,.35),.02),24),(.3,-.4,.53)))
    out+=_cap(.24,(.5,-.66,0),rub,-25)
    return out
def device_torch_nv_2():
    """PN21KL after GRIP's right NV icon: binocular goggles, two round housings on a bridge with a knurled focus wheel,
    ribbed objectives, large eye cups, a battery tube with a yellow label, mount shoe, IR lamp, screws, seams, markings."""
    body,rub,alu,seam,paint=_nv_mats(); glass=_glass('nv_glass2',(.5,.4,1)); eye=_glass('nv_eye2',(.3,1,.5)); label=_worn('label',(.62,.47,.06),.6,(.3,.27,.2),700,.1)
    out=[]
    for sx in (-1,1):
        X=sx*.42
        out.append(_y(_turn([(0,-.3),(.19,-.3),(.23,-.26),(.235,-.2),(.235,.2),(.22,.26),(.18,.3),(0,.3)],body,96),(X,0,.27)))
        out.append(_y(_turn([(.238,-.02),(.238,.02)],seam,96),(X,0,.27)))
        out+=_objective(.19,.34,body,rub,alu,seam,glass,(X,-.28,.27))
        out+=_eyepiece(.14,.26,.25,body,rub,seam,eye,(X,.28,.27))
        out+=_screw((X+sx*.236,-.1,.27),'x' if sx>0 else '-x',alu,seam)
    out.append(_rbox(.5,.44,.26,.04,body,(0,.02,.17),seg=2))                      # bridge with the hinge
    out.append(_rbox(.3,.012,.1,.004,alu,(.02,.245,.2)))                         # data plate
    for x in (-.12,.16): out+=_screw((x,.253,.23),'y',alu,seam,.014)

    for y in (-.17,.17): out.append(_y(_turn([(0,-.06),(.09,-.06),(.09,.06),(0,.06)],alu,40),(0,y,.45)))
    wheel=_gear('wheel',.09,.14,32,.01,rub); out.append(_move(wheel,Matrix.Translation((0,0,.45))@Matrix.Rotation(math.radians(90),4,'X')))
    out.append(_rbox(.12,.12,.1,.03,body,(0,-.2,.24)))
    out.append(_y(_turn([(0,0),(.045,0),(.045,.04)],alu,32),(0,-.26,.3)))
    out.append(_y(_turn([(0,.035),(.04,.035)],_clear('ir2',.15,.8,(.9,.35,.35),.02),24),(0,-.26,.3)))
    by,bz=-.05,.66                                                               # battery tube on top, towards +x
    out.append(_along_x(_turn([(0,0),(.1,0),(.1,.46)],body,64),(-.3,by,bz)))
    out.append(_along_x(_turn([(.1,.46),(.108,.47)]+_ribs(.108,.47,.6,.022,.006)+[(.1,.62),(.05,.63),(0,.63)],alu,72),(-.3,by,bz)))
    lab=_turn([(.1015,.14),(.1015,.3)],label,64,'label'); lab.data.transform(Matrix.Translation((-.3,by,bz))@Matrix.Rotation(math.radians(90),4,'Y'))
    bm=bmesh.new(); bm.from_mesh(lab.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().y>by+.02],context='FACES'); bm.to_mesh(lab.data); bm.free(); out.append(lab)
    for x in (-.24,.26): out.append(_rbox(.06,.1,.14,.02,body,(x,by,.43)))
    out+=[_rbox(.12,.14,.2,.02,alu,(0,.26,.43)),_rbox(.3,.2,.05,.012,alu,(0,.26,.63)),_rbox(.24,.2,.05,.01,alu,(0,.26,.68))]
    out.append(_mark('\u041f\u041d21\u041a\u041b',.045,(.3,.1,.431),paint,90,True))
    for sx in (-1,1): out+=_screw((sx*.16,.17,.43),'z',alu,seam)
    return out

# --- items the corpse quests put on a body (rioc_*) ------------------------------------------------------------------------
def _metal(m,v):
    next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=v; return m
def _rod(a,b,r,m):
    """A round bar between two points."""
    return _bake([tube([Vector(a),Vector((Vector(a)+Vector(b))/2),Vector(b)],r,r,m)])[0]
def _tilt(o,deg,at):
    """Turn a part about Z around a point of the picture plane."""
    return _move(o,Matrix.Translation((at[0],at[1],0))@Matrix.Rotation(math.radians(deg),4,'Z')@Matrix.Translation((-at[0],-at[1],0)))
def _fil(P,R,seg=6,sup=.006):
    """An open polyline (a, b) with corner i rounded by radius R[i]; extra points beside each corner keep flat parts flat."""
    P=[np.array(p,float) for p in P]; out=[P[0]]
    for i in range(1,len(P)-1):
        a,b,c=P[i-1],P[i],P[i+1]; u=(a-b)/np.linalg.norm(a-b); v=(c-b)/np.linalg.norm(c-b)
        half=math.acos(max(-1,min(1,float(u@v))))/2
        if R[i]<=0 or half>1.55: out.append(b); continue
        t=min(R[i]/math.tan(half),np.linalg.norm(a-b)*.48,np.linalg.norm(c-b)*.48); r=t*math.tan(half)
        m=b+(u+v)/np.linalg.norm(u+v)*(r/math.sin(half)); s,e=b+u*t,b+v*t
        a0=math.atan2(*(s-m)[::-1]); d=(math.atan2(*(e-m)[::-1])-a0+math.pi)%(2*math.pi)-math.pi
        if np.linalg.norm(s-out[-1])>sup*2: out.append(s+u*sup)
        out+=[m+r*np.array((math.cos(a0+d*k/seg),math.sin(a0+d*k/seg))) for k in range(seg+1)]
        if np.linalg.norm(c-e)>sup*4: out.append(e+v*sup)
    return out+[P[-1]]
def _rect(w,d,r,seg=8):
    """Rounded rectangle, counter-clockwise."""
    out=[]
    for cx,cy,a0 in ((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        arc=[(cx+r*math.cos(math.radians(a0+90*k/seg)),cy+r*math.sin(math.radians(a0+90*k/seg))) for k in range(seg+1)]
        s=math.radians(a0); e=math.radians(a0+90)
        out+=[(arc[0][0]+.006*math.sin(s),arc[0][1]-.006*math.cos(s))]+arc+[(arc[-1][0]-.006*math.sin(e),arc[-1][1]+.006*math.cos(e))]
    return out
def _loft(name,pts,prof,m,sharp=40):
    """A moulded shell: the outline pts (counter-clockwise) at each (inset, z) of prof, closed at both ends."""
    P=np.array(pts,float); n=len(P); T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[T[:,1],-T[:,0]]
    V=[]; F=[]
    for i,z in prof: V+=[(p[0],p[1],z) for p in P-N*i]
    for k in range(len(prof)-1):
        for i in range(n): j=(i+1)%n; F.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    F.append(tuple(range(n-1,-1,-1))); q=(len(prof)-1)*n; F.append(tuple(range(q,q+n)))
    o=mesh(name,V,F,m)
    for p in o.data.polygons: p.use_smooth=True
    o.data.set_sharp_from_angle(angle=math.radians(sharp)); return o
def _rib(path,x,w,t,m,run_out=0,c=None):
    """A moulded rib w wide and t high along a (y, z) path (the solid lies on its right-hand side); run_out tapers its first end."""
    P=np.array(path,float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; c=c or min(w,t)*.35; V=[]; F=[]
    for i in range(n):
        h=t*(min(1,s[i]/run_out+.05) if run_out else 1)
        for dx,k in ((-w/2,-.012),(-w/2,h-c),(-w/2+c*.3,h-c*.3),(-w/2+c,h),(w/2-c,h),(w/2-c*.3,h-c*.3),(w/2,h-c),(w/2,-.012)): q=P[i]+N[i]*k; V.append((x+dx,q[0],q[1]))
    for i in range(n-1):
        for j in range(8): a,b=i*8+j,i*8+(j+1)%8; F.append((a,a+8,b+8,b))
    F+=[tuple(range(8)),tuple(range(n*8-1,n*8-9,-1))]
    o=mesh('rib',V,F,m); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth=True
    o.data.set_sharp_from_angle(angle=math.radians(35)); return o
def _finish(name,col,rough,metal=0.,chip=(.3,.3,.31),chips=.5,dirt=.7,grain=.12,vary=.35,scratch=.35):
    """A used moulded or painted surface: uneven tone, worn-through patches on the edges only, dirt in the corners, a few
    scratches in patches (not an even hatching)."""
    m=_pbr(name,col,rough,metal); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    pos=N.new('ShaderNodeNewGeometry').outputs['Position']
    def noise(scale,detail=3,src=None,seed=0,dist=0):
        t=N.new('ShaderNodeTexNoise'); t.noise_dimensions='4D'; t.inputs['W'].default_value=seed; t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; t.inputs['Distortion'].default_value=dist
        L.new(src or pos,t.inputs['Vector']); return t.outputs[0]
    def ramp(v,a,c,lo=0.,hi=1.):
        r=N.new('ShaderNodeMapRange'); L.new(v,r.inputs['Value'])
        for k,x in (('From Min',a),('From Max',c),('To Min',lo),('To Max',hi)): r.inputs[k].default_value=x
        return r.outputs[0]
    def op(kind,a,c):
        n=N.new('ShaderNodeMath'); n.operation=kind; n.use_clamp=kind!='SUBTRACT'
        for i,x in enumerate((a,c)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    def mix(f,a,c):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; L.new(f,n.inputs[0])
        for i,x in ((6,a),(7,c)):
            if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
            else: L.new(x,n.inputs[i])
        return n.outputs[2]
    def ao(dist,inside):
        n=N.new('ShaderNodeAmbientOcclusion'); n.inside=n.only_local=inside; n.samples=16; n.inputs['Distance'].default_value=dist; return n.outputs['AO']
    tone=mix(ramp(noise(2.6,8,seed=1,dist=.6),.3,.7),tuple(c*(1-vary) for c in col),tuple(min(1,c*(1+vary)) for c in col))
    edge=ramp(ao(.016,True),.58,.96,1,0)   # short reach and own mesh only: thin parts would count as edges all over
    worn=ramp(op('MULTIPLY',edge,noise(16,8,seed=2)),.62-.42*chips,.7-.42*chips)
    spots=op('MULTIPLY',ramp(noise(38,4,seed=12),.67,.69),ramp(noise(4,3,seed=13),.5,.6)); worn=op('ADD',worn,op('MULTIPLY',spots,chips*1.2))   # chipped spots on flat parts
    S=None
    for k,(rot,st) in enumerate((((0,0,.5),(3,170,3)),((0,0,-.9),(3,150,3)),((.2,0,1.9),(2,190,4)))):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=rot; mp.inputs['Scale'].default_value=st; L.new(pos,mp.inputs['Vector'])
        s=op('MULTIPLY',ramp(noise(1,1,mp.outputs[0],k+3),.69,.71),ramp(noise(3.,2,seed=k+9),.5,.6)); S=s if S is None else op('ADD',S,s)
    wear=op('ADD',worn,op('MULTIPLY',S,scratch))
    grime=op('MULTIPLY',ramp(ao(.07,False),.35,.95,1,0),ramp(noise(8,5,seed=5),.3,.6,.35,1))
    c=mix(wear,tone,chip); c=mix(op('MULTIPLY',grime,dirt),c,(.022,.018,.013))
    c=mix(op('MULTIPLY',ramp(noise(4.5,10,seed=15,dist=1.2),.5,.72),.5*dirt),c,tuple(x*.3+.008 for x in col))   # greasy, sooty stains
    up=N.new('ShaderNodeSeparateXYZ'); L.new(N.new('ShaderNodeNewGeometry').outputs['Normal'],up.inputs[0])
    dust=op('MULTIPLY',ramp(up.outputs['Z'],.6,1),ramp(noise(5,8,seed=7),.45,.8)); c=mix(op('MULTIPLY',dust,.3*dirt),c,(.2,.175,.14))
    L.new(c,b.inputs['Base Color'])
    r=op('ADD',ramp(noise(11,6,seed=8),.3,.7,rough-.09,rough+.09),op('MULTIPLY',grime,.25*dirt)); L.new(r,b.inputs['Roughness'])
    h=op('SUBTRACT',op('MULTIPLY',noise(150,2),grain),op('MULTIPLY',wear,.25)); k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=.5; k.inputs['Distance'].default_value=.006
    L.new(h,k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal']); return m
def _hard_case(L,D,hb,H,R,tb,tl,top,lip,lh,m,foot=.03):
    """A moulded hard case: body drawn in towards the floor, two sealing lips with a gap, a lid with a round shoulder. Returns the
    shell and the (y, z) path up the front and over the lid that ribs follow."""
    g=.005
    P=[(tb+foot+.01,0),(tb,0),(.0,hb-lh),(-lip,hb-lh),(-lip,hb-g),(-lip+.02,hb-g),(-lip+.02,hb+g),(-lip,hb+g),(-lip,hb+lh),(.004,hb+lh),(tl,H),(tl+top+.01,H)]
    prof=_fil(P,[0,foot,.008,.008,.004,0,0,.004,.008,.008,top,0])
    side=_fil([(-(D/2-tb),.0),(-D/2,hb),(-(D/2-tl),H),(D/2-tl,H),(D/2,hb)],[0,.2,top,top,0],8,.01)
    return _loft('case',_rect(L,D,R),prof,m),side
def _cut(path,z0):
    """The front part of a path from height z0 on."""
    P=[np.array(p) for p in path]; k=next(i for i,p in enumerate(P) if p[1]>z0); a,b=P[k-1],P[k]; s=a+(b-a)*(z0-a[1])/(b[1]-a[1])
    seg=[s+(b-s)*t for t in np.linspace(0,1,8,endpoint=False)]; return seg+P[k:]
def _latch(x,y,z,w,h,m,dark):
    """A draw latch on the front (y = wall): back plate, side rails, a lever with a framed pocket, a kicked-out tongue, the hook
    and its pin. z = its top."""
    out=[_rbox(w,.03,h,.006,m,(x,y-.008,z-h))]
    for s in (-1,1): out.append(_rbox(w*.13,.045,h*.8,.005,m,(x+s*w*.43,y-.016,z-h*.84)))
    out.append(_rbox(w*.66,.03,h*.66,.006,m,(x,y-.024,z-h*.86)))
    out.append(_rbox(w*.46,.006,h*.34,.004,dark,(x,y-.038,z-h*.66))); out.append(_rbox(w*.34,.014,h*.24,.004,m,(x,y-.038,z-h*.62)))
    out.append(_rbox(w*.3,.004,h*.03,.001,dark,(x,y-.046,z-h*.47)))
    t=_rbox(w*.8,.014,h*.2,.005,m,(0,0,-h*.2)); out.append(_move(t,Matrix.Translation((x,y-.03,z-h*.82))@Matrix.Rotation(math.radians(-22),4,'X')))
    out.append(_rbox(w*.56,.034,h*.15,.006,m,(x,y-.02,z-h*.17))); out.append(_x(_turn([(0,-w*.47),(.008,-w*.47),(.008,w*.47),(0,w*.47)],dark,16),(x,y-.036,z-h*.19)))
    return out
def _bail(pts,r,m):
    """A bent bar through 3D points with rounded corners (points must lie in one plane)."""
    A=[Vector(p) for p in pts]; u=(A[-1]-A[0]).normalized(); w=(A[1]-A[0]); w=(w-u*w.dot(u)).normalized()
    q=_fil([((p-A[0]).dot(u),(p-A[0]).dot(w)) for p in A],[r*3]*len(A),6,.004)
    return _bake([tube([A[0]+u*float(a)+w*float(b) for a,b in q],r,r,m)])[0]
def rioc_sid_item_1():
    """Sidorovich's shipment, case model, after GRIP's grey case: a flat moulded equipment case, round-shouldered lid, double
    lip, two banded straps that run down the front through the latches, a bail handle on the end, vent slots."""
    m=_finish('sid_case',(.115,.12,.128),.42,.35,(.36,.36,.36),.44,.8); lat=_finish('sid_latch',(.15,.153,.16),.36,.6,(.5,.5,.5),.7,.9,.05); dark=_pbr('sid_dark',(.006,.006,.006),.8)
    L,D,hb,H=1.0,.66,.2,.335
    c,side=_hard_case(L,D,hb,H,.085,.025,.02,.05,.016,.016,m); out=[c]
    for x in (-.29,.29):
        p=_cut(side,.02); out.append(_rib(p,x,.105,.007,m))
        for s in (-1,1): out.append(_rib(p,x+s*.055,.013,.021,m,.02))
        out+=_latch(x,-D/2-.012,hb+.05,.088,.135,lat,dark)
    for i in range(6): out.append(_rbox(.008,.012,.032-.003*abs(i-2.5),.003,dark,(-.02+i*.026,-D/2+.011,.035)))
    for s in (-1,1):                                                                                # end handles
        X=s*(L/2-.003); out.append(_rbox(.012,.25,.1,.004,m,(X,0,.055)))
        for y in (-.1,.1): out.append(_rbox(.04,.034,.04,.007,lat,(X+s*.012,y,.125)))
        out.append(_bail([(X+s*.024,-.1,.142),(X+s*.052,-.1,.075),(X+s*.052,.1,.075),(X+s*.024,.1,.142)],.0115,lat))
    return out
def rioc_sid_item_2():
    """Sidorovich's shipment, container model, after GRIP's blue case: a deep moulded transit case, four ribs over the lid and down
    the front, wide lips, a hand notch in the middle, two big pale latches between the rib pairs, a name plate."""
    m=_finish('box_blue',(.035,.075,.18),.45,0.,(.27,.3,.34),.62,.9,.14,.4); lat=_finish('box_latch',(.2,.2,.17),.5,.5,(.42,.42,.4),.6,1.,.1); dark=_finish('box_plate',(.018,.017,.012),.45,.3,(.2,.2,.18),.5,.6)
    L,D,hb,H=1.0,.66,.29,.5
    c,side=_hard_case(L,D,hb,H,.12,.055,.035,.075,.032,.024,m,.035); out=[c]
    for x in (-.375,-.215,.215,.375): out.append(_rib(_cut(side,.06),x,.026,.041,m,.03))
    for x in (-.295,.295): out+=_latch(x,-D/2-.03,hb+.085,.108,.18,lat,dark)
    yl=-D/2-.03                                                                                     # hand notch: a thicker grip under the lid lip
    o=_outline('grip',[(-.16,0),(-.12,-.034),(.12,-.034),(.16,0),(.16,.03),(-.16,.03)],hb-.02,hb+.024,m); out.append(_move(o,Matrix.Translation((0,yl,0))))
    for x in (-.135,.135): out.append(_rib(_cut(side,.17)[:8],x,.02,.03,m,.02))
    out.append(_rib(_fil([(-D/2+.003,hb+.07),(-D/2+.01,hb+.085)],[0,0]),0,.38,.012,m))
    out.append(_rbox(.14,.014,.05,.004,dark,(0,-D/2+.004,hb+.098))); out.append(_rbox(.118,.006,.03,.002,_pbr('box_label',(.05,.048,.035),.5),(0,-D/2-.005,hb+.108)))
    for x in (-.062,.062): out+=_screw((x,-D/2-.003,hb+.123),'-y',lat,dark,.005)
    return out
def rioc_duty_item():
    """The fallen Duty soldier's PDA, after GRIP's: a long handheld, worn metal face on a dark shell, big dark screen, earpiece and
    sensors at the top, a trackball between small keys over a curved bottom row, side buttons."""
    face=_finish('pda_face',(.3,.3,.305),.36,.75,(.55,.55,.55),.55,.9,.05,.25); shell=_finish('pda_shell',(.016,.016,.017),.5,0.,(.12,.12,.12),.5,.5,.15)
    key=_finish('pda_key',(.055,.056,.06),.42,.2,(.25,.25,.25),.45,.5,.04); dark=_pbr('pda_dark',(.004,.004,.004),.7); ball=_metal(_pbr('pda_ball',(.6,.6,.62),.18),1); ink=_pbr('pda_ink',(.6,.6,.58),.6)
    glass=_finish('pda_glass',(.014,.019,.028),.2,0.,(.05,.055,.06),0,.5,0,.85,.35)
    half=_fil([(0,.5),(.2,.49),(.258,.43),(.252,.12),(.252,-.18),(.262,-.3),(.255,-.42),(.16,-.49),(0,-.505)],[0,.1,.06,.5,.4,.2,.09,.2,0],8,.004)
    pts=[(-x,y) for x,y in half][:-1]+[(x,y) for x,y in half[::-1]][:-1]                             # counter-clockwise from the top
    out=[_loft('shell',pts,_fil([(.05,0),(.012,0),(0,.03),(0,.07),(.012,.08)],[0,.015,.01,.006,0]),shell)]
    out.append(_loft('face',pts,_fil([(.008,.07),(.008,.094),(.03,.102),(.045,.102)],[0,.008,.008,0]),face))
    out.append(_loft('well',_rect(.425,.6,.018),_fil([(0,.07),(0,.108),(.008,.108),(.011,.104)],[0,.003,.002,0]),shell)); _move(out[-1],Matrix.Translation((0,.105,0)))
    out.append(_rbox(.392,.565,.006,.002,glass,(0,.105,.101)))
    out.append(_rbox(.2,.03,.006,.003,shell,(0,.447,.1)))                                           # earpiece, sensor, lamp
    for i in range(13): out.append(_rbox(.006,.018,.003,.001,dark,(-.084+i*.014,.447,.1045)))
    out.append(_turn([(0,.1),(.013,.1),(.013,.106),(.01,.107),(.009,.104),(0,.104)],shell,24)); _move(out[-1],Matrix.Translation((.16,.443,0)))
    out.append(_turn([(0,.1),(.006,.1),(.005,.105),(0,.106)],_pbr('pda_lamp',(.35,.02,.01),.25),16)); _move(out[-1],Matrix.Translation((-.15,.447,0)))
    bow=lambda x:.55*x*x
    def button(x,y,w,h,mark,turn):
        for o,mm in ((_rbox(w+.014,h+.014,.005,.002,dark,(0,0,.0995)),0),(_rbox(w,h,.016,.006,key,(0,0,.1)),0),(_mark(mark,h*.55,(0,0,.1165),ink,0,True),1)):
            out.append(_move(o,Matrix.Translation((x,y+bow(x),0))@Matrix.Rotation(math.radians(turn),4,'Z')))
    for r,y in enumerate((-.262,-.322)):
        for i,x in enumerate((-.195,-.118,.118,.195)): button(x,y,.058,.04,'1234567890'[r*4+i],x*50)
    for x,w,t in ((-.17,.085,'*'),(-.058,.088,'9'),(.058,.088,'0'),(.17,.085,'#')): button(x,-.4,w,.048,t,x*55)
    out.append(_move(_turn([(.0,.1),(.056,.1),(.056,.108),(.05,.113),(.041,.112),(.036,.104),(0,.104)],key,48),Matrix.Translation((0,-.285,0))))
    out.append(_move(_turn([(.029*math.sin(a),.104+.022*math.cos(a)) for a in np.linspace(0,math.pi/2,10)],ball,32),Matrix.Translation((0,-.285,0))))
    for s in (-1,1):                                                                                # side rails and buttons
        out.append(_rbox(.02,.16,.03,.007,key,(s*.25,-.06,.03))); out.append(_rbox(.018,.07,.026,.007,key,(s*.254,.22,.032)))
        out+=_screw((s*.222,.452 if 0 else -.2,.101),'z',key,dark,.0085)
    for s in (-1,1): out.append(_rbox(.006,.5,.004,.0015,dark,(s*.234,.1,.0995)))
    return out
def _screen_material(name,png,power):
    """A lit display under glass."""
    m=_pbr(name,(0,0,0),.08); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/art/'+png,check_existing=True); t.interpolation='Cubic'
    L.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=power; return m
def rioc_ecolog_item():
    """The scientists' detector prototype, after GRIP's: an open field case, a lit scan on the screen in the lid, keyboard and knobs
    in the base, a bail handle and ribbed latches in front, a small dish and two panels on a mast."""
    m=_finish('eco_shell',(.034,.035,.028),.5,0.,(.2,.195,.17),.55,1.,.16,.4); pan=_finish('eco_panel',(.02,.021,.02),.5,.2,(.2,.2,.19),.35,.6,.08); key=_finish('eco_key',(.042,.043,.042),.55,0.,(.14,.14,.13),.35,.5,.05)
    met=_finish('eco_metal',(.24,.24,.23),.42,.7,(.45,.45,.43),.25,.8,.05); dark=_pbr('eco_dark',(.004,.004,.004),.8); ink=_pbr('eco_ink',(.55,.55,.5),.6); red=_pbr('eco_red',(.5,.02,.012),.35); grn=_pbr('eco_green',(.05,.6,.15),.35)
    W,D,hb=1.1,.62,.31; y0=-D/2
    prof=_fil([(.07,0),(.035,0),(0,hb-.05),(-.026,hb-.05),(-.026,hb),(.018,hb),(.024,hb-.03),(.034,hb-.03)],[0,.03,.008,.01,.008,.006,0,0])
    out=[_loft('base',_rect(W,D,.075),prof,m),_loft('panel',_rect(W-.07,D-.07,.045),[(0,hb-.04),(0,hb-.024),(.006,hb-.019),(.012,hb-.019)],pan)]; z=hb-.019
    out.append(_rbox(.83,.275,.006,.003,dark,(0,.085,z-.002)))
    for r in range(5):                                                                              # keyboard
        n=14; x=-.4
        row=[1]*14 if r<4 else [1.4,1.2,1.2,5.4,1.2,1.2,1.2,1.2]; u=.8/sum(row)
        if r in(1,2,3): row=[1+.25*r]+[1]*12; row.append(14-sum(row)) if 14-sum(row)>.4 else None; u=.8/sum(row)
        for k in row: out.append(_rbox(k*u-.01,.042,.014,.004,key,(x+k*u/2,.19-r*.053,z))); x+=k*u
    for x,y,r,hh in ((-.42,-.185,.046,.04),(-.22,-.19,.03,.034),(.24,-.19,.03,.034),(.42,-.185,.046,.04)):              # knobs
        o=_turn([(0,0),(r*1.25,0),(r*1.25,.005),(r,.007)],met,40); out.append(_move(o,Matrix.Translation((x,y,z))))
        o=_gear('knob',r,hh,22,r*.08,key); out.append(_move(o,Matrix.Translation((x,y,z+hh/2+.004)))); out.append(_move(_turn([(0,0),(r*.86,0),(r*.8,.004),(0,.005)],key,36),Matrix.Translation((x,y,z+hh+.004))))
        o=_rbox(r*.16,r*.75,.003,.001,ink,(0,r*.4,0)); out.append(_move(o,Matrix.Translation((x,y,z+hh+.008))@Matrix.Rotation(x*4,4,'Z')))
        for k in range(9):
            a=math.radians(-135+k*33.75); o=_rbox(.003,.011,.001,.0004,ink,(0,r*1.42,0)); out.append(_move(o,Matrix.Translation((x,y,z+.0005))@Matrix.Rotation(a,4,'Z')))
    out.append(_rbox(.24,.075,.008,.004,dark,(.01,-.185,z))); out.append(_rbox(.215,.052,.004,.002,_glass('eco_lcd',(.2,.8,.5)),(.01,-.185,z+.006)))
    for i,c in enumerate((grn,grn,red)): out.append(_move(_turn([(0,0),(.008,0),(.006,.007),(0,.009)],c,16),Matrix.Translation((-.32+.0*i,-.165-i*.024,z))))
    for x in (-.41,-.27,.27,.41): out.append(_rbox(.032,.042,.17,.008,m,(x,y0-.016,hb-.2)))          # front: ribs, latches, knob, handle
    for x in (-.34,.34): out+=_latch(x,y0-.022,hb+.004,.09,.13,m,dark)
    for prof_,mm in (([(0,0),(.062,0),(.062,.018),(.054,.024)],m),([(.054,.02),(.054,.027),(.044,.027),(.044,.02)],red),([(.044,.0),(.044,.02)]+[(.034,.04),(0,.042)],key)): out.append(_y(_turn(prof_,mm,48),(0,y0+.004,hb-.1)))
    out.append(_rbox(.01,.006,.05,.002,ink,(0,y0-.04,hb-.125)))
    for x in (-.2,.2): out.append(_rbox(.05,.05,.055,.01,m,(x,y0-.012,hb-.165)))
    out.append(_bail([(-.2,y0-.03,hb-.14),(-.2,y0-.105,hb-.235),(.2,y0-.105,hb-.235),(.2,y0-.03,hb-.14)],.0155,m))
    for i in range(5): out.append(_x(_turn([(0,-.026),(.02,-.026),(.0235,-.022),(.0235,.022),(.02,.026),(0,.026)],key,24),(-.112+i*.056,y0-.105,hb-.235)))
    T=Matrix.Translation((0,D/2+.012,hb+.02))@Matrix.Rotation(math.radians(76),4,'X'); h=.56; lid=[]   # the lid, drawn lying, then raised
    prof=_fil([(.07,0),(.02,0),(0,.085),(-.022,.085),(-.022,.115),(.02,.115),(.026,.088),(.034,.088)],[0,.035,.006,.008,.008,.006,0,0])
    lid.append(_loft('lid',[(x,y+h/2+.02) for x,y in _rect(W,h,.07)],prof,m)); lid.append(_rbox(W-.085,h-.085,.036,.005,pan,(0,h/2+.02,.06)))
    sw,sh=.93,.425; o=mesh('scr',[(-sw/2,h/2+.02-sh/2,.0972),(sw/2,h/2+.02-sh/2,.0972),(sw/2,h/2+.02+sh/2,.0972),(-sw/2,h/2+.02+sh/2,.0972)],[(0,1,2,3)],_screen_material('eco_scan','detector_screen.png',.8),False)
    uv=o.data.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=q
    lid.append(o)
    for x in (-.49,.49):
        for y in (.06,h-.02): lid+=_screw((x,y,.096),'z',met,dark,.009)
    for x in (-.34,.34): lid.append(_rbox(.1,.035,.05,.008,m,(x,h+.045,.07))); lid.append(_rbox(.07,.06,.014,.004,met,(x,h+.062,.1)))   # catches
    for x in (-.36,.36): lid.append(_x(_turn([(0,-.09),(.018,-.09),(.018,.09),(0,.09)],met,20),(x,-.006,.05)))      # hinges
    for o in lid: _move(o,T)
    out+=lid; mx,my=.2,D/2+.16; zt=hb+.02+(h+.04)*math.sin(math.radians(76))                         # mast on the lid's top edge
    out.append(_rbox(.09,.07,.035,.008,m,(mx,my-.045,zt-.0))); out.append(_rod((mx,my-.045,zt),(mx,my-.045,zt+.15),.007,met))
    A=Vector((mx+.16,my-.06,zt+.13)); out.append(_rod((mx,my-.045,zt+.06),(A.x,A.y+.02,A.z),.006,met)); out.append(_rod((mx+.12,my-.045,zt+.01),(A.x,A.y+.02,A.z),.005,met))
    R=.118; f=lambda r:.34*r*r/R; dish=[(r,f(r)) for r in np.linspace(0,R,12)]; dish+=[(R+.003,f(R)+.002)]+[(r,f(r)-.005) for r in np.linspace(R,0,12)]
    Q=Matrix.Translation(A)@Matrix.Rotation(math.radians(22),4,'Z')@Matrix.Rotation(math.radians(62),4,'X')
    out.append(_move(_turn(dish,met,56),Q)); out.append(_move(_turn([(0,0),(.007,0),(.006,.085),(.015,.087),(.015,.1),(0,.102)],met,24),Q))
    for k in range(4): a=math.radians(45+90*k); out.append(_rod(Q@Vector((R*.6*math.cos(a),R*.6*math.sin(a),f(R*.6))),Q@Vector((0,0,.088)),.0022,dark))
    cell=_pbr('eco_cell',(.02,.03,.06),.25,.3)
    for dx,dz,w,hh,tw in ((-.095,.065,.12,.07,-14),(-.01,.15,.075,.11,8)):                          # the two small panels
        q=Matrix.Translation((mx+dx,my-.06,zt+dz))@Matrix.Rotation(math.radians(tw),4,'Y')@Matrix.Rotation(math.radians(80),4,'X')
        out.append(_move(_rbox(w,hh,.008,.002,met,(0,0,0)),q)); nx,ny=round(w/.02),round(hh/.02)
        for i in range(nx):
            for j in range(ny): out.append(_move(_rbox(w/nx-.005,hh/ny-.005,.003,.0005,cell,((i+.5)*w/nx-w/2,(j+.5)*hh/ny-hh/2,.0075)),q))
    out.append(_rod((mx,my-.045,zt+.065),(mx-.095,my-.055,zt+.065),.005,met))
    return out
