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

# --- harmonica: the game's model with a texture of our own -----------------------------
def harmonica_skin(k):
    """The game model's UVs fall in an empty part of the guitar texture (black in game too), so it gets its own UVs and
    maps after Kos' GRIP icon (reference only): brushed steel covers, brass reed plates, a dark comb with ten square holes on
    the front (-y), screws on the end tabs. Sizes are read from the model, so the camera may scale it freely."""
    a,b=bounds(k); W,H=2048,1024
    col=np.zeros((H,W,3)); met=np.zeros((H,W)); rou=np.zeros((H,W)); hgt=np.zeros((H,W))
    def band(v0,v1): return slice(int(v0*H),int(v1*H))
    # covers (top half of the image): u = x, v = .5 + .5 y
    c=_brushed(H//2,W,3,.8); top=band(.5,1); col[top]=np.dstack([c*1.0,c*1.01,c*1.04]); met[top]=.75; rou[top]=.62+(fbm(H//2,W,80,5)-.5)*.12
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
        st=_brushed(h,W,7+front,.8); cs[:]=np.dstack([st,st*1.01,st*1.04]); m[:]=.75; r[:]=.62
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
def _worn(name,col,rough,wear=(.1,.1,.105),grain=900,grain_strength=.18):
    """Matte black finish: fine sand grain, rougher blotches, edges rubbed lighter and smoother (convex edges found with
    inside ambient occlusion)."""
    m=_pbr(name,col,rough); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeNewGeometry')
    t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=grain; t.inputs['Detail'].default_value=2; L.new(g.outputs['Position'],t.inputs['Vector'])
    k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=grain_strength; k.inputs['Distance'].default_value=.005; L.new(t.outputs[0],k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal'])
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inside=True; ao.samples=8; ao.inputs['Distance'].default_value=.025
    e=N.new('ShaderNodeMapRange'); e.inputs['From Min'].default_value=.55; e.inputs['From Max'].default_value=.95; e.inputs['To Min'].default_value=1; e.inputs['To Max'].default_value=0
    L.new(ao.outputs['AO'],e.inputs['Value'])
    v=N.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value=40; L.new(g.outputs['Position'],v.inputs['Vector'])
    s=N.new('ShaderNodeMath'); s.operation='MULTIPLY'; L.new(e.outputs[0],s.inputs[0]); L.new(v.outputs[0],s.inputs[1])
    c=N.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=(*col,1); c.inputs[7].default_value=(*wear,1)
    L.new(s.outputs[0],c.inputs[0]); L.new(c.outputs[2],b.inputs['Base Color'])
    r=N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough+.08; r.inputs['To Max'].default_value=rough-.2
    L.new(s.outputs[0],r.inputs['Value']); L.new(r.outputs[0],b.inputs['Roughness'])
    return m
def _nv_mats():
    return (_worn('nv_body',(.012,.012,.013),.6),_worn('nv_rubber',(.006,.006,.006),.85,(.03,.03,.03),500,.25),
        _worn('nv_metal',(.02,.02,.022),.42,(.16,.16,.17),1400,.08),_pbr('nv_seam',(.002,.002,.002),.9),_pbr('nv_paint',(.78,.78,.74),.6))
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
    out=[_rbox(1.0,.62,.5,.17,body,(0,.02,.2))]
    out.append(_rbox(.52,.56,.32,.13,body,(0,-.1,.04)))                         # the objective's housing under the body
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
    out.append(_rbox(.5,.44,.26,.09,body,(0,.02,.17)))                           # bridge with the hinge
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
