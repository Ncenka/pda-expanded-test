"""Own models for items whose game model reads badly or looks broken (Expand, 2026-12-15). Shapes and colours follow what the
inventory icon shows (reference only, none of its pixels). exec'd by items.py (needs B, bpy, np, noise, math, random, Matrix,
Vector, mat, mesh, film, lathe, tube, image, textured, fbm). Built lying on z=0, longest side along X; units are free."""
import bmesh

def _pbr(name,col,rough=.45,metal=0.,bump=0.,scale=30):
    m=mat(name,col,rough); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    b.inputs['Metallic'].default_value=metal
    if bump:
        g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=4
        L.new(g.outputs['Position'],t.inputs['Vector']); k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.02
        L.new(t.outputs[0],k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal'])
    return m
def _link(name,me):
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def _rbox(w,d,h,r,m,at=(0,0,0),name='box',seg=5):
    """Box with rounded edges, its bottom at at.z."""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    bmesh.ops.scale(bm,vec=(w,d,h),verts=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,w/2.01,d/2.01,h/2.01),segments=seg,profile=.5,affect='EDGES')
    bmesh.ops.translate(bm,verts=bm.verts,vec=(at[0],at[1],at[2]+h/2))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    return _link(name,me)
def _turn(prof,m,n=128,name='turn',sx=1.,sy=1.,closed=False):
    """Surface of revolution about Z from (radius, height) points; sx/sy flatten it."""
    V=[]; F=[]; k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n; V+=[(r*math.cos(a)*sx,r*math.sin(a)*sy,z) for r,z in prof]
    for i in range(n):
        j=(i+1)%n
        for q in range(k if closed else k-1): p=(q+1)%k; F.append((i*k+q,j*k+q,j*k+p,i*k+p))
    o=mesh(name,V,F,m)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    o.data.set_sharp_from_angle(angle=math.radians(38)); return o
def _bake(objs):
    """Curves and object transforms into plain meshes, as the camera fitting reads vertices."""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); out=[]
    for o in objs:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); me.transform(o.matrix_world); n=_link(o.name,me); bpy.data.objects.remove(o); out.append(n)
    return out
def _move(o,m): o.data.transform(m); return o

# --- medicine -----------------------------------------------------------------
def _clear(name,lo=.07,hi=.75,tintc=(.93,.96,.98),rough=.04):
    """Glossy clear plastic or glass: see-through face on, mirror-like towards the edges."""
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear()
    o=N.new('ShaderNodeOutputMaterial'); x=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); g=N.new('ShaderNodeBsdfGlossy'); w=N.new('ShaderNodeLayerWeight'); a=N.new('ShaderNodeMapRange')
    t.inputs[0].default_value=(*tintc,1); g.inputs['Roughness'].default_value=rough; w.inputs['Blend'].default_value=.5
    a.inputs['From Min'].default_value=.1; a.inputs['To Min'].default_value=lo; a.inputs['To Max'].default_value=hi; L.new(w.outputs['Facing'],a.inputs['Value'])
    L.new(a.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def _dome(x,y,z,R,H,h,m,rim=1.,name='dome'):
    """Blister pocket over one pill: half-width R, height H, straight part 2h along Y (0 = round)."""
    n,k=24,32; V=[]; F=[]
    Y=[-h-R*math.cos(a) for a in np.linspace(0,math.pi/2,n)]; Y+=[-v for v in Y[::-1]]
    for v in Y:
        d=max(0,abs(v)-h)/R; q=R*math.sqrt(max(0,1-d**4))**1.
        for j in range(k+1):
            a=math.pi*j/k; c,s=math.cos(a),math.sin(a)
            V.append((x+q*math.copysign(abs(c)**.75,c),y+v,z+H*(q/R)**.5*s**.75))
    for i in range(len(Y)-1):
        for j in range(k): b=i*(k+1)+j; F.append((b,b+1,b+k+2,b+k+1))
    return mesh(name,V,F,m)
def _blister(cols,rows,kind,colors,size,scale=1.):
    """Foil strip with capsules (two-colour) or round tablets, each under its own clear plastic pocket."""
    foil=_pbr('foil',(.42,.43,.45),.42,.85,.5,55); px,py=size
    dome=_clear('pocket'); flange=_clear('flange',.3,.8,(.86,.9,.93),.12)
    W,D=cols*px+.16,rows*py+.14
    out=[_rbox(W,D,.035,.016,foil)]
    for i in range(cols):
        for j in range(rows):
            x=(i-(cols-1)/2)*px; y=(j-(rows-1)/2)*py
            if kind=='capsule':
                r=py*.36 if py<px else px*.27; L=(py if py>px else px)*.74; h=L/2-r
                def half(sign,col):
                    prof=[(0,0)]+[(r,0),(r,h)]+[(r*math.cos(a),h+r*math.sin(a)) for a in np.linspace(0,math.pi/2,9)[1:]]
                    o=_turn(prof,_pbr('cap',col,.16),48)
                    R=Matrix.Rotation(math.radians(90)*sign,4,'X'); return _move(o,Matrix.Translation((x,y,.037+r))@R)
                out+=[half(1,colors[0]),half(-1,colors[1])]
                R,H=r*1.24,r*2.35; out.append(_dome(x,y,.035,R,H,h,dome))
                out.append(_move(_turn([(R*.98,0),(R*1.04,.02),(R*1.2,.012),(R*1.24,0)],flange,64,sy=(h+R*1.12)/(R*1.12)),Matrix.Translation((x,y,.034))))
            else:
                r=min(px,py)*.38*scale; t=r*.42
                prof=[(0,0),(r*.9,0),(r,t*.25),(r,t*.7),(r*.9,t),(r*.5,t*1.16),(0,t*1.2)]
                out.append(_move(_turn(prof,_pbr('tab',colors[0],.4,0,.35,26),56),Matrix.Translation((x,y,.04))))
                R=r*1.18; out.append(_dome(x,y,.035,R,t*1.85,0,dome))
                out.append(_move(_turn([(R*.98,0),(R*1.05,.016),(R*1.2,.01),(R*1.24,0)],flange,64),Matrix.Translation((x,y,.034))))
    return out
def antibio_sulfad(): return _blister(2,2,'capsule',((.015,.22,.03),(.01,.03,.22)),(.42,.66))
def drug_antidot(): return _blister(2,2,'capsule',((.3,.015,.14),(.01,.03,.22)),(.42,.66))
def antiemetic(): return _blister(5,2,'tablet',((.42,.12,.02),),(.3,.32))
def drug_psy_blockade(): return _blister(5,2,'tablet',((.17,.006,.016),),(.3,.32))
def drug_radioprotector(): return _blister(2,1,'tablet',((.4,.42,.46),),(.64,.66),.8)

def morphine():
    """Pen injector: needle, black collar, gold band, blue body with a label, black cap."""
    black=_pbr('black',(.012,.012,.014),.3); gold=_pbr('gold',(.6,.36,.08),.28,1.); blue=_pbr('blue',(.018,.02,.085),.3)
    steel=_pbr('steel',(.55,.56,.58),.22,1.); paper=_pbr('paper',(.55,.55,.56),.55,0,.3,60)
    r=.13
    parts=[_turn([(0,-.95),(.008,-.9),(.009,-.66)],steel,24),
        _turn([(0,-.68),(.035,-.67),(.04,-.56),(r*.62,-.54),(r*.66,-.44),(r*.95,-.4),(r,-.3),(r*.96,-.28)],black),
        _turn([(r*.96,-.29),(r*1.04,-.27),(r*1.04,-.22),(r*.96,-.2)],gold),
        _turn([(r,-.21),(r,.52)],blue),
        _turn([(r*.96,.51),(r*1.04,.53),(r*1.04,.58),(r*.96,.6)],gold),
        _turn([(r*1.02,.59),(r*1.12,.61),(r*1.12,.9),(r*1.02,.93),(0,.93)],black)]
    V=[]; F=[]
    for i,a in enumerate(np.linspace(-.75,.75,24)):
        for z in (.12,.44): V.append((math.sin(a)*r*1.008,math.cos(a)*r*1.008,z))
    for i in range(23): F.append((i*2,i*2+2,i*2+3,i*2+1))
    parts.append(mesh('label',V,F,paper))
    for i in range(20):                                                    # grip ridges on the cap
        a=2*math.pi*i/20; parts.append(_move(_rbox(.02,.02,.24,.008,black),Matrix.Translation((math.cos(a)*r*1.11,math.sin(a)*r*1.11,.63))))
    R=Matrix.Translation((0,0,r*1.15))@Matrix.Rotation(math.radians(90),4,'Y')
    parts=[_move(o,R@Matrix.Rotation(math.radians(-90),4,'Z')) for o in parts]
    return parts

# --- tools and junk -------------------------------------------------------------
def sewing_kit_h():
    """Open canvas pouch: thread spools, scissors, needles and buttons; the lid stands behind."""
    canvas=_pbr('canvas',(.085,.062,.036),.95,0,.9,45); inner=_pbr('inner',(.03,.028,.018),.95,0,.7,60)
    steel=_pbr('steel',(.5,.52,.55),.25,1.); black=_pbr('black',(.015,.015,.016),.35)
    out=[_rbox(1.7,.9,.13,.06,canvas),_move(_rbox(1.56,.76,.02,.008,inner),Matrix.Translation((0,0,.125)))]
    for x,y,w,d in ((0,.42,1.7,.09),(0,-.42,1.7,.09),(-.81,0,.09,.9),(.81,0,.09,.9)):
        out.append(_move(_rbox(w,d,.14,.04,canvas),Matrix.Translation((x,y,.1))))
    hinge=Matrix.Translation((0,.46,.18))@Matrix.Rotation(math.radians(70),4,'X')@Matrix.Translation((0,.42,-.05))
    out.append(_move(_rbox(1.7,.86,.1,.05,canvas),hinge)); out.append(_move(_rbox(1.5,.68,.02,.008,inner),hinge@Matrix.Translation((0,0,-.012))))
    out.append(_move(_rbox(1.4,.11,.03,.012,canvas),hinge@Matrix.Translation((0,-.08,-.04))))
    for i,col in enumerate(((.012,.012,.014),(.45,.2,.11),(.04,.09,.035),(.02,.03,.13))):
        x=-.6+i*.24; r=.095
        prof=[(.035,0),(r*1.12,0),(r*1.14,.035),(r*.88,.05)]+[(r*(.9+.035*(k%2)),.05+k*.019) for k in range(19)]+[(r*.88,.42),(r*1.14,.435),(r*1.12,.47),(.035,.47)]
        o=_turn(prof,_pbr('thread',col,.55,0,.5,90),48)
        out.append(_move(o,Matrix.Translation((x,.23,.145+r*1.1))@Matrix.Rotation(math.radians(90),4,'X')))
        for z in (0,.435):
            out.append(_move(_turn([(0,z),(r*1.16,z),(r*1.16,z+.036),(0,z+.037)],_pbr('wood',(.45,.27,.12),.6),48),Matrix.Translation((x,.23,.145+r*1.1))@Matrix.Rotation(math.radians(90),4,'X')))
    sc=[]
    for s in (1,-1):                                                        # scissors
        sc.append(tube([Vector((.74,-.07*s,.17)),Vector((.45,-.02*s,.175)),Vector((.27,0,.18))],.006,.026,steel))
        sc.append(tube([Vector((.28,0,.18)),Vector((.14,.045*s,.175)),Vector((.06,.09*s,.17))],.024,.022,black))
        bpy.ops.mesh.primitive_torus_add(major_radius=.085,minor_radius=.022,location=(-.015,.125*s,.17)); t=bpy.context.object; t.scale.x=1.2; t.data.materials.append(black); sc.append(t)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.028,location=(.28,0,.2)); t=bpy.context.object; t.data.materials.append(steel); sc.append(t)
    out+=[_move(o,Matrix.Translation((-.02,-.2,0))) for o in _bake(sc)]
    for k in range(3):
        y=-.04-k*.0; x=.5+k*.09
        out+=_bake([tube([Vector((x,.06,.17)),Vector((x+.04,.36,.17))],.008,.001,steel)])
    for x,y,c in ((-.62,-.24,(.6,.55,.45)),(-.42,-.2,(.03,.05,.1)),(-.52,-.34,(.6,.55,.45))):
        out.append(_move(_turn([(0,0),(.07,0),(.078,.012),(.07,.026),(.045,.02),(0,.02)],_pbr('button',c,.3),40),Matrix.Translation((x,y,.145))))
    return out

def duct_tape():
    """Black cloth tape on a cardboard core, lying flat."""
    cloth=_pbr('cloth',(.005,.005,.006),.5,0,.8,150); card=_pbr('card',(.33,.2,.09),.8,0,.4,70)
    R,r,h=.75,.43,.42
    prof=[(r+.04,0),(R-.06,0),(R-.015,.018),(R,.06),(R,h-.06),(R-.015,h-.018),(R-.06,h),(r+.04,h),(r+.03,h-.03),(r+.03,.03)]
    out=[_turn(prof,cloth,192,closed=True),_turn([(r-.045,.015),(r+.035,.015),(r+.035,h-.015),(r-.045,h-.015)],card,160,closed=True)]
    for k in range(9):                                                      # layer edges on the flat side
        q=r+.07+k*(R-r-.14)/8; out.append(_turn([(q-.004,h),(q,h+.0025),(q+.004,h)],cloth,192))
    V=[]; F=[]
    for i,a in enumerate(np.linspace(-.5,.18,30)):                          # the loose end
        lift=.004+.05*max(0,(i-22)/7)**2
        for z in (.012,h-.012): V.append(((R+lift)*math.cos(a),(R+lift)*math.sin(a),z))
    for i in range(29): F.append((i*2,i*2+2,i*2+3,i*2+1))
    out.append(mesh('end',V,F,cloth)); return out

def vodka_quality():
    """Black army canteen with a screwed metal cap, standing."""
    body=_pbr('body',(.012,.013,.012),.36,.35,.35,35); steel=_pbr('steel',(.25,.26,.26),.35,1.,.25,50)
    prof=[(0,0),(.42,0),(.5,.02),(.56,.09),(.58,.2),(.58,.98),(.55,1.1),(.46,1.2),(.3,1.27),(.18,1.3),(.16,1.33),(.16,1.42),(0,1.42)]
    out=[_turn(prof,body,128,sy=.55)]
    out.append(_turn([(.595,.62),(.61,.66),(.61,.7),(.595,.74)],body,128,sy=.56))
    out.append(_turn([(0,1.38),(.185,1.38),(.19,1.4),(.19,1.44),(.175,1.45),(.175,1.56),(.19,1.57),(.19,1.62),(.17,1.64),(0,1.65)],steel,64))
    for i in range(28):
        a=2*math.pi*i/28; out.append(_move(_rbox(.016,.016,.11,.006,steel),Matrix.Translation((math.cos(a)*.176,math.sin(a)*.176,1.45))))
    out.append(_move(_rbox(.07,.05,.3,.015,steel),Matrix.Translation((.21,0,1.3))))
    out+=_bake([tube([Vector((.21,0,1.58)),Vector((.16,0,1.66)),Vector((0,0,1.69))],.018,.018,steel)])
    return out

def steel_wool():
    """A pad of thousands of thin crinkled wires."""
    core=_pbr('core',(.07,.073,.08),.5,.8)
    def shape(u,v):                                                         # rounded pad, u round, v top to bottom
        c,s=math.cos(u),math.sin(u); p=lambda x,e:math.copysign(abs(x)**e,x)
        return Vector((.85*p(math.cos(v),.5)*p(c,.7),.48*p(math.cos(v),.5)*p(s,.7),.26+.26*p(math.sin(v),.8)))
    V=[]; F=[]; n,k=72,36
    for j in range(k+1):
        v=-math.pi/2+math.pi*j/k
        for i in range(n):
            p=shape(2*math.pi*i/n,v); V.append(Vector((0,0,.26))+(p-Vector((0,0,.26)))*(.9+.1*noise.noise(p*6)))
    for j in range(k):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; F.append((a,b,b+n,a+n))
    out=[mesh('pad',V,F,core)]
    rnd=random.Random(5); G=[([],[]) for _ in range(3)]
    for w in range(11000):
        u=rnd.uniform(0,6.283); v=math.asin(rnd.uniform(-.55,1)); p=shape(u,v); g=G[w%3]
        nrm=Vector((p.x/.72,p.y/.23,(p.z-.26)/.07)).normalized()
        d=nrm.cross(Vector((rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-1,1)))).normalized()
        q=p*1.0+nrm*rnd.uniform(-.03,.012); P=[q.copy()]
        for s in range(6):
            d=(d+Vector((rnd.uniform(-.8,.8),rnd.uniform(-.8,.8),rnd.uniform(-.8,.8)))*.75); d=(d-nrm*d.dot(nrm)*.6).normalized(); q=q+d*.026
            q.z=max(.01,q.z); P.append(q.copy())
        for a,b in zip(P,P[1:]):
            side=(b-a).cross(nrm).normalized()*.0034; base=len(g[0]); g[0].extend((a-side,a+side,b+side,b-side)); g[1].append((base,base+1,base+2,base+3))
    for i,c in enumerate(((.05,.052,.058),(.11,.115,.125),(.22,.23,.25))):
        out.append(mesh('wire',G[i][0],G[i][1],_pbr('wire%d'%i,c,.32,.9),False))
    return out

def cooking():
    """Portable gas stove: blue-grey box, burner with a pan support, drip tray, control knob and the canister lid."""
    paint_=_pbr('paint',(.03,.075,.16),.38,.45,.25,45); black=_pbr('black',(.012,.012,.013),.42,.3)
    steel=_pbr('steel',(.32,.33,.35),.32,1.,.2,60); iron=_pbr('iron',(.025,.025,.027),.5,.8,.4,70)
    out=[_rbox(1.9,1.15,.34,.07,paint_,(0,0,.05))]
    for x in (-.82,.82):
        for y in (-.46,.46): out.append(_rbox(.12,.12,.06,.02,black,(x,y,0)))
    out.append(_rbox(1.2,.93,.025,.01,black,(-.29,.03,.38)))                                   # the tray
    out.append(_rbox(.5,.95,.07,.035,paint_,(.64,.03,.38)))                                    # canister lid
    for k in range(5): out.append(_rbox(.3,.035,.012,.005,black,(.64,-.22+k*.12,.448)))
    at=Matrix.Translation((-.29,.03,.4))
    for prof,m in (([(.36,0),(.39,.03),(.43,0)],steel),([(0,0),(.22,0),(.21,.07),(.16,.09),(0,.09)],steel),
            ([(0,.09),(.14,.09),(.135,.13),(.09,.145),(0,.15)],iron)):
        out.append(_move(_turn(prof,m,96),at))
    for i in range(30):
        a=2*math.pi*i/30; out.append(_move(_rbox(.022,.012,.02,.004,black),at@Matrix.Rotation(a,4,'Z')@Matrix.Translation((.213,0,.045))))
    for i in range(4):                                                                         # pan support
        R=at@Matrix.Rotation(math.radians(45+90*i),4,'Z')
        out.append(_move(_rbox(.4,.05,.05,.015,iron),R@Matrix.Translation((.36,0,.14))))
        out.append(_move(_rbox(.05,.05,.18,.015,iron),R@Matrix.Translation((.54,0,0))))
        out.append(_move(_rbox(.05,.05,.07,.012,iron),R@Matrix.Translation((.18,0,.17))))
    out.append(_rbox(.56,.03,.22,.01,black,(.55,-.578,.11)))                                   # front panel
    face=Matrix.Translation((.6,-.59,.22))@Matrix.Rotation(math.radians(90),4,'X')
    out.append(_move(_turn([(0,0),(.11,0),(.105,.07),(.085,.085),(0,.085)],steel,64),face))
    out.append(_move(_rbox(.04,.19,.035,.01,black),face@Matrix.Translation((0,0,.085))))
    out.append(_rbox(.34,.012,.07,.004,steel,(-.45,-.578,.19)))                                # maker's plate
    return out

# --- food -------------------------------------------------------------------------
def bread():
    """Half a sourdough loaf: scored crust with a floured band, the cut end shows the crumb."""
    def crumb():
        n=512; a=np.zeros((n,n,3))+(.62,.45,.24); a=a*(.82+.36*fbm(n,n,45,41))[...,None]
        hole=np.clip((fbm(n,n,13,42)-.6)*9,0,1); a=a*(1-.6*hole)[...,None]
        y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; rim=np.clip((np.sqrt(x*x+y*y)-.82)*9,0,1)
        return mix(a,(.2,.08,.015),rim)
    def crust(u,v):                                                          # u along the loaf 0..1, v round it 0..1
        n,m=u.shape; a=np.zeros((n,m,3))+(.33,.19,.072); a=a*(.55+.9*fbm(n,m,60,43))[...,None]; a=a*(.75+.5*fbm(n,m,9,51))[...,None]
        a=mix(a,(.11,.055,.02),(fbm(n,m,45,44)-.52)*4); a=mix(a,(.5,.34,.15),(fbm(n,m,55,49)-.55)*4)
        cut=np.full((n,m),9.)
        for k,at in enumerate((.17,.36,.55,.73)):                            # short slanted slashes over the top
            du=u-at-(v-.5)*.3-(fbm(n,m,30,45+k)-.5)*.05; cut=np.minimum(cut,np.hypot(du*22,(v-.5)*7.5))
        open_=np.clip((.95-cut)*2.5,0,1); a=mix(a,(.56,.4,.2),open_*(.6+.8*(fbm(n,m,9,50)-.5)))
        a=mix(a,(.12,.055,.015),np.clip(1-np.abs(cut-1.)*5,0,1))             # the dark lip of each slash
        flour=np.clip((fbm(n,m,7,47)-.5)*5,0,1)*np.clip((fbm(n,m,70,46)-.42)*4,0,1)
        return mix(a,(.74,.69,.58),flour*.85),(fbm(n,m,14,48)-.5)*.9+open_*.5
    nl,nr=220,128; uu,vv=np.meshgrid(np.linspace(0,1,nl),np.linspace(0,1,nr))
    col,_=crust(*np.meshgrid(np.linspace(0,1,880),np.linspace(0,1,512))); _,hgt=crust(uu,vv); V=[]; UV=[]; F=[]; end=[]
    for j in range(nr):
        t=j/(nr-1); a=2*math.pi*t-math.pi/2
        for i in range(nl):
            u=i/(nl-1); x=-.9+1.8*u
            r=1. if u<.6 else math.sqrt(max(0,1-((u-.6)/.4)**2.2))
            r*=1+.035*noise.noise(Vector((x*3,a,0)))
            c,s=math.cos(a),math.sin(a)
            y=.5*r*math.copysign(abs(c)**.85,c); z=.46*r*math.copysign(abs(s)**(.9 if s>0 else .45),s)
            d=.06*(hgt[j,i]-.2)*(s>0)
            V.append((x,y*(1+d),.34+max(-.33,z)*(1+d))); UV.append((u,t))
    for j in range(nr-1):
        for i in range(nl-1): a=j*nl+i; F.append((a,a+1,a+nl+1,a+nl))
    o=mesh('loaf',V,F,textured('crust',image('crust',np.clip(col,0,1)),.9,1.))
    lay=o.data.uv_layers.new(name='UVMap').data
    for p in o.data.polygons:
        for li in p.loop_indices: u,t=UV[o.data.loops[li].vertex_index]; lay[li].uv=(u,t)
    ring=[Vector(V[j*nl]) for j in range(nr-1)]; c=sum(ring,Vector())/len(ring)
    W=[c]+ring; T=[(0,1+(i+1)%len(ring),1+i) for i in range(len(ring))]
    cap=mesh('cut',W,T,textured('crumb',image('crumb',np.clip(crumb(),0,1)),.85,.9),False)
    lay=cap.data.uv_layers.new(name='UVMap').data
    for p in cap.data.polygons:
        for li in p.loop_indices:
            q=W[cap.data.loops[li].vertex_index]; lay[li].uv=(.5+(q.y-c.y),.5+(q.z-c.z)*1.1)
    return [o,cap]

# --- cards ------------------------------------------------------------------------
def cards():
    """A deck with a fan of face-up cards in front of it (faces drawn by card_faces.py)."""
    edge=_pbr('edge',(.6,.57,.5),.6); shade=_pbr('shade',(.22,.2,.17),.6)
    def card(name,at,angle,z):
        w,h=.62,.9; o=_rbox(w,h,.006,.003,edge,seg=2)
        V=[]; r=.055
        for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
            for a in np.linspace(a0,a0+90,8): V.append((cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)),.0068))
        f=mesh('face',V,[tuple(range(len(V)))],textured('face_'+name,bpy.data.images.load(B.GD+'textures_hd/card_%s.png'%name,check_existing=True),.35),False)
        lay=f.data.uv_layers.new(name='UVMap').data
        for li,l in enumerate(f.data.loops): v=V[l.vertex_index]; lay[li].uv=(v[0]/w+.5,v[1]/h+.5)
        M=Matrix.Translation((at[0],at[1],z))@Matrix.Rotation(math.radians(angle),4,'Z')
        return [_move(o,M),_move(f,M)]
    out=[]
    for i in range(26):                                                     # the deck
        out.append(_move(_rbox(.62,.9,.0085,.004,edge if i%5 else shade,seg=2),Matrix.Translation((-.52+.004*noise.noise(Vector((i*.7,0,0))),.02,i*.0085))@Matrix.Rotation(math.radians(9+1.5*noise.noise(Vector((i*.9,1,0)))),4,'Z')))
    out+=card('back',(-.52,.02),9,26*.0085)
    pivot=Vector((.55,-.62,0))
    for i,name in enumerate(('AS','KH','QC','JD')):
        a=24-i*17; d=Matrix.Rotation(math.radians(a),3,'Z')@Vector((0,.62,0))
        out+=card(name,(pivot.x+d.x,pivot.y+d.y),a,.004+i*.008)
    return out

def mutant_part_cat_thyroid():
    """The gland: a cluster of dark, wet lobes on a short stem."""
    meat=_pbr('gland',(.13,.012,.012),.2,0,.8,28); dark=_pbr('lobe',(.07,.004,.008),.18,0,.6,40); pale=_pbr('pale',(.33,.15,.11),.3,0,.6,35)
    rnd=random.Random(7); out=[]
    def ball(p,r,m):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=r,location=(0,0,0)); o=bpy.context.object; bpy.ops.object.shade_smooth()
        for v in o.data.vertices: v.co=v.co*(1+noise.noise(v.co*13+Vector(p))*.16)+Vector(p)
        o.data.materials.append(m); out.append(o)
    ball((0,0,.22),.27,meat); ball((.22,.02,.19),.2,meat)
    for i in range(70):
        a=rnd.uniform(0,6.283); v=rnd.uniform(-.2,1.25); x=.1+math.cos(a)*math.cos(v)*.42; y=math.sin(a)*math.cos(v)*.27; z=.22+math.sin(v)*.2
        ball((x,y,z),rnd.uniform(.045,.085),(meat,dark,dark,meat,dark,pale)[i%6])
    out+=_bake([tube([Vector((-.22,0,.2)),Vector((-.42,-.04,.14)),Vector((-.62,.02,.08))],.09,.03,pale)])
    return out

def itm_sleepbag():
    """A rolled camouflage sleeping bag with two straps; the spiral shows at the ends."""
    def camo():
        n=1024; a=np.zeros((n,n,3))+(.085,.1,.045)
        for col,seed,cut in (((.022,.035,.012),51,.52),((.2,.14,.065),52,.56),((.006,.008,.005),53,.58)):
            a=mix(a,col,(fbm(n,n,95,seed,3)-cut)*40)
        return a*(1.02+.26*fbm(n,n,160,54))[...,None]
    cloth=textured('camo',image('camo',np.clip(camo(),0,1)),.85,.7); strap=_pbr('strap',(.14,.1,.045),.8,0,.8,90); steel=_pbr('steel',(.2,.2,.19),.35,1.)
    R,L=.42,1.5; turns=3.2; ns,nx=260,60; V=[]; UV=[]; F=[]
    for i in range(ns):
        t=i/(ns-1); a=t*turns*2*math.pi-math.pi*.5-turns*2*math.pi; r=.07+(R-.07)*t
        for j in range(nx):
            u=j/(nx-1); x=-L/2+L*u
            pinch=1-.05*sum(math.exp(-((x-s)/.07)**2) for s in (-.42,.42))*(t>.7)
            q=r*pinch*(1+.02*noise.noise(Vector((x*5,a*1.3,t*9))))
            V.append((x+.012*noise.noise(Vector((t*40,0,0))),q*math.cos(a),R+q*math.sin(a))); UV.append((u*1.4,t*4))
    for i in range(ns-1):
        for j in range(nx-1): a=i*nx+j; F.append((a,a+1,a+nx+1,a+nx))
    o=mesh('roll',V,F,cloth)
    lay=o.data.uv_layers.new(name='UVMap').data
    for p in o.data.polygons:
        for li in p.loop_indices: lay[li].uv=UV[o.data.loops[li].vertex_index]
    m=o.modifiers.new('t','SOLIDIFY'); m.thickness=(R-.07)/turns*.82; m.offset=-1
    out=_bake([o])
    for x in (-.42,.42):
        out.append(_move(_turn([(R*1.03,-.065),(R*1.09,-.05),(R*1.09,.05),(R*1.03,.065)],strap,128),Matrix.Translation((x,0,R))@Matrix.Rotation(math.radians(90),4,'Y')))
        M=Matrix.Translation((x,0,R))@Matrix.Rotation(math.radians(38),4,'X')
        for w,d,dx,dy in ((.16,.02,0,.06),(.16,.02,0,-.06),(.022,.13,.07,0),(.022,.13,-.07,0)):
            out.append(_move(_rbox(w,d,.022,.008,steel),M@Matrix.Translation((dx,dy,R*1.09))))
    return out

REMADE={f.__name__:f for f in (antibio_sulfad,antiemetic,drug_antidot,drug_psy_blockade,drug_radioprotector,morphine,sewing_kit_h,duct_tape,
    vodka_quality,cooking,steel_wool,bread,cards,mutant_part_cat_thyroid,itm_sleepbag)}
