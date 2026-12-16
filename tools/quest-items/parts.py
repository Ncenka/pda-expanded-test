"""Mutant parts as 3D: limbs and tails cut from the creatures' own models, the eye and the steak modelled and textured here.
In a zip bag or a jar (layout idea from the inventory icons, none of their pixels). blender.exe --background --python parts.py -- [mask] <names>"""
import sys,os,math,random
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
exec(open(HERE+'/bagged.py').read().split('S={\'bag_boar_leg\'')[0])
import bmesh
from mathutils import Matrix,Vector,noise
import numpy as np
VAN=B.ROOT+'/external/unpacked/anomaly/'
def image(name,a):
    h,w=a.shape[:2]; i=bpy.data.images.new(name,w,h,alpha=True); i.pixels.foreach_set(np.dstack([a,np.ones((h,w))]).astype(np.float32).ravel()); i.pack(); return i
def fbm(h,w,cell,seed,oct=4):
    r=np.random.RandomState(seed); o=np.zeros((h,w)); amp=1; tot=0
    for k in range(oct):
        gh,gw=int(h/cell*2**k)+3,int(w/cell*2**k)+3; g=r.rand(gh,gw)
        y=np.linspace(0,gh-2.001,h); x=np.linspace(0,gw-2.001,w); Y=y.astype(int); X=x.astype(int); fy=(y-Y)[:,None]; fx=x-X
        a=g[Y][:,X]*(1-fx)+g[Y][:,X+1]*fx; b=g[Y+1][:,X]*(1-fx)+g[Y+1][:,X+1]*fx; o+=amp*(a*(1-fy)+b*fy); tot+=amp; amp*=.55
    return o/tot
def mix(a,col,f): f=np.clip(f,0,1)[...,None]; return a*(1-f)+np.array(col)*f
def textured(name,img,rough=.35,bump=.0):
    m=mat(name,(1,1,1),rough); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); t=N.new('ShaderNodeTexImage'); t.image=img; L.new(t.outputs[0],b.inputs['Base Color'])
    if bump: k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.05; L.new(t.outputs[0],k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal'])
    return m
def rawflesh():
    n=512; a=np.zeros((n,n,3))+(.33,.025,.02); a=mix(a,(.12,.004,.004),(fbm(n,n,90,1)-.45)*5); a=mix(a,(.6,.2,.16),(fbm(n,n,40,2)-.58)*8); a=mix(a,(.72,.6,.45),(fbm(n,n,70,5)-.68)*12)
    return textured('raw',image('raw',a),.18,.8)
def flesh_cap():
    """Cut face by object position: dark wet meat, pale skin fat flecks."""
    m=mat('cap',(.2,.01,.008),.22); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=26; n.inputs['Detail'].default_value=3; L.new(g.outputs['Position'],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); E_=r.color_ramp.elements; E_[0].position=.38; E_[0].color=(.05,.002,.002,1); E_[1].position=.55; E_[1].color=(.22,.012,.01,1)
    E_.new(.68).color=(.42,.2,.13,1); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=.8; k.inputs['Distance'].default_value=.04; L.new(n.outputs[0],k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal']); return m
def planar(o,m,scale=1.):
    """Append material m to o and give its faces a top-down UV; returns the slot."""
    o.data.materials.append(m); return len(o.data.materials)-1
def sever(model,bones,lay=(0,0,0),size=1.4,z=.02,bone=.0,fat=1.,bend=0.,bright=1.6,fur=0):
    """The vertices mainly weighted to these bones, cut ends closed with raw flesh, laid flat (longest axis along X)."""
    B.GD=VAN; new,ms=B.load(model); raw=rawflesh(); keep=[]; rest=[o for o in new if o not in ms]
    for o in ms:
        for s in o.material_slots: B.fix_material(s.material)
        g={v.index for v in o.vertex_groups if v.name in bones}
        bm=bmesh.new(); bm.from_mesh(o.data); d=bm.verts.layers.deform.active
        kill=[v for v in bm.verts if sum(w for i,w in v[d].items() if i in g)<.5]
        if len(kill)==len(bm.verts): bm.free(); bpy.data.objects.remove(o); continue
        bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.transform(o.matrix_world); o.parent=None; o.modifiers.clear(); o.matrix_world=Matrix(); keep.append(o)
    for o in rest: bpy.data.objects.remove(o)
    B.GD=WORK+'/gd/'
    if len(keep)>1:
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in keep]; bpy.context.view_layer.objects.active=keep[0]; bpy.ops.object.join(); keep=keep[:1]
    o=keep[0]; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    cut=[v.co.copy() for v in {v for e in bm.edges if e.is_boundary for v in e.verts}]
    caps=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)['faces']
    if fur:
        slot=planar(o,flesh_cap())
        for f_ in caps: f_.material_index=slot; f_.smooth=False
        caps=bmesh.ops.triangulate(bm,faces=caps)['faces']
    bm.to_mesh(o.data); bm.free(); B.tint(keep,(1,1,1),0,bright)
    P=np.array([v.co for v in o.data.vertices]); c=P.mean(0); w,V=np.linalg.eigh(np.cov((P-c).T)); x=V[:,2]
    C=np.array(cut).mean(0)
    if np.dot(C-c,x)>0: x=-x                                   # the cut end points to -X
    y=np.cross((0,0,1),x); y=y/np.linalg.norm(y); zz=np.cross(x,y)
    R=np.array((x,y,zz)); q=(P-c)@R.T; L=np.ptp(q[:,0]); k=size/L; q*=k; q[:,1:]*=fat
    t=q[:,0]/size; q[:,1]+=bend*((2*t)**2-.33)
    end=q[t<t.min()+.04]; e=end.mean(0); r=max(.07,np.linalg.norm(end[:,1:]-e[1:],axis=1).mean())
    E=Matrix.Rotation(math.radians(lay[2]),4,'Z')@Matrix.Rotation(math.radians(lay[0]),4,'X')
    for v,co in zip(o.data.vertices,q): v.co=E@Vector(co)
    o.data.update()
    if fur:
        xc=q[:,0].min()+.23*size; bm=bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=E@Vector((xc,0,0)),plane_no=E@Vector((1,0,0)),clear_inner=True)
        caps=bmesh.ops.holes_fill(bm,edges=[g_ for g_ in bm.edges if g_.is_boundary],sides=0)['faces']
        for f_ in caps: f_.material_index=slot; f_.smooth=False
        bmesh.ops.triangulate(bm,faces=caps); bm.to_mesh(o.data); bm.free(); o.data.update()
        band=q[(q[:,0]>xc-.02)&(q[:,0]<xc+.06)]; e=band.mean(0); e[0]=xc; r=max(.06,np.linalg.norm(band[:,1:]-e[1:],axis=1).mean())
    def blob(p,rad,m,sc,rough):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=rad,location=(0,0,0)); b_=bpy.context.object; bpy.ops.object.shade_smooth()
        for v in b_.data.vertices: v.co=Vector((v.co.x*sc,v.co.y,v.co.z))*(1+noise.noise(v.co*14)*rough); v.co=E@(v.co+Vector(p))
        b_.data.materials.append(m); keep.append(b_); return b_
    if not fur: blob(e+(.02,0,0),r*1.12,raw,.55,.3)
    if fur:
        keep.append(tube([E@Vector(e+(.05,0,0)),E@Vector(e+(-.045,0,.01))],r*.3,r*.27,mat('bone',(.42,.33,.2),.45)))
        keep.append(tube([E@Vector(e+(-.035,0,.01)),E@Vector(e+(-.052,0,.01))],r*.13,r*.12,mat('marrow',(.09,.008,.006),.25)))
    elif bone: blob(e+(-r*.5,0,r*.15),min(bone,r*.55),mat('bone',(.62,.52,.36),.35),1.5,.18)
    if fur:
        rnd=np.random.RandomState(3); F=[pl for pl in o.data.polygons if pl.material_index!=slot]; area=np.array([pl.area for pl in F]); area/=area.sum()
        cols=((.055,.033,.018),(.27,.13,.045),(.66,.45,.23)); V_=[[],[],[]]; T_=[[],[],[]]; ax=E.to_3x3()@Vector((1,0,0))
        for i in rnd.choice(len(F),fur,p=area):
            vs=[o.data.vertices[j].co for j in F[i].vertices]; wts=rnd.dirichlet(np.ones(len(vs))); s_=sum((v*float(a_) for v,a_ in zip(vs,wts)),Vector())
            d=(F[i].normal*.22+ax+Vector(rnd.uniform(-.22,.22,3))).normalized()*float(rnd.uniform(.05,.14))
            side=d.cross(F[i].normal).normalized()*.0013
            tone=F[i].normal.z*.8+noise.noise(s_*7)*1.6+float(rnd.uniform(-.3,.3)); c_=0 if tone>.55 else 1 if tone>-.25 else 2
            k_=len(V_[c_]); V_[c_]+=[s_-side,s_+side,s_+d]; T_[c_].append((k_,k_+1,k_+2))
        for c_ in range(3): keep.append(mesh('hair',V_[c_],T_[c_],mat('hair%d'%c_,cols[c_],.5),False))
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for i,q_ in enumerate(keep):
        if q_.type=='CURVE':
            o2=bpy.data.objects.new('stub',bpy.data.meshes.new_from_object(q_.evaluated_get(dg))); bpy.context.collection.objects.link(o2); bpy.data.objects.remove(q_); keep[i]=o2
    a=min(v.co.z for q_ in keep[:2] for v in q_.data.vertices)
    bpy.context.view_layer.update()
    for q_ in keep: q_.data.transform(q_.matrix_world); q_.matrix_world=Matrix(); q_.data.transform(Matrix.Translation((0,0,z-a)))
    return keep
def tube(pts,r0,r1,m):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=6; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for i,(p,v) in enumerate(zip(s.bezier_points,pts)): p.co=v; p.handle_left_type=p.handle_right_type='AUTO'; p.radius=r0+(r1-r0)*i/(len(pts)-1)
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def eyeball(at,r,look=(0,-1,.05)):
    n=1024; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; d=np.sqrt(x*x+y*y); an=np.arctan2(y,x)
    a=np.zeros((n,n,3))+(.62,.52,.42); a=mix(a,(.45,.16,.11),(d-.45)*1.3+(fbm(n,n,120,3)-.5)*1.5)
    vein=np.zeros((n,n)); rnd=random.Random(4)
    for _ in range(70):
        t=rnd.uniform(0,6.283); px,py=math.cos(t),math.sin(t); h=t+math.pi; wd=rnd.uniform(3,7)
        for s in range(rnd.randint(40,110)):
            h+=rnd.uniform(-.35,.35); px+=math.cos(h)*.008; py+=math.sin(h)*.008
            if px*px+py*py<.14: break
            X,Y=int((px+1)/2*(n-1)),int((py+1)/2*(n-1)); k=max(1,int(wd*(1-s/130)))
            if k<X<n-k and k<Y<n-k: vein[Y-k//2:Y+k//2+1,X-k//2:X+k//2+1]=1
    a=mix(a,(.35,.015,.01),vein*.85)
    iris=np.array((.36,.13,.02))+(fbm(64,720,6,7)[((d*120).astype(int))%64,((an+math.pi)/6.2832*719).astype(int)]-.5)[...,None]*np.array((1.1,.6,.1))
    a=np.where((d<.38)[...,None],np.clip(iris,0,1),a); a=mix(a,(.05,.01,0),1-np.abs(d-.38)/.035); a=mix(a,(.004,.003,.003),(.15-d)*40)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=r); o=bpy.context.object; bpy.ops.object.shade_smooth()
    me=o.data; uv=me.uv_layers.active.data
    for p in me.polygons:
        for li in p.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co/r; uv[li].uv=(.5+v.x*.5,.5+v.z*.5) if v.y<0 else (.5+v.x*.5+0,.02)
    me.materials.append(textured('eye',image('eye',a),.06,.05)); o.location=at
    o.rotation_euler=Vector(look).to_track_quat('-Y','Z').to_euler(); return o
def jar_eye():
    B.surface('wood/wood_table_01',3,dark=.45); B.surface('ston/ston_stena_pod_03',3,wall=True,y=1.4,dark=.4); B.world((.55,.62,.75),.45)
    B.light('AREA',(-2,-1.6,2),80,.8,(1,.95,.87),(0,0,.6)); B.light('AREA',(1.8,.9,1.2),60,.5,(1,.85,.6),(0,0,.5)); B.light('AREA',(1.4,-2,1),18,1.4,(.75,.85,1),(0,0,.5))
    eyeball((-.02,-.05,.66),.33,(-.12,-1,.02)); meat=rawflesh()
    tube([(0,.2,.62),(.12,.32,.42),(.02,.26,.26),(.1,.15,.14)],.11,.025,meat)
    rnd=random.Random(2)
    for i in range(5):
        x_=-.2+i*.1; p=Vector((x_,.16,.45))
        tube([p,p+Vector((x_*.5+rnd.uniform(-.06,.06),.06,-.12)),p+Vector((x_*.3+rnd.uniform(-.1,.1),0,-.2)),p+Vector((x_*.6+rnd.uniform(-.1,.1),.03,-.3))],.014,.006,meat)
    lathe([(0,.012),(.5,.012),(.55,.06),(.56,1.0),(.53,1.1),(.42,1.18),(.42,1.26)],film(.03,.03))
    lathe([(0,.04),(.52,.05),(.537,1.0),(.48,1.04),(0,1.04)],film(.01,.1,(.98,.9,.62)),name='liquid')
    lid=mat('lid',(.13,.1,.07),.34); next(n for n in lid.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=1
    lathe([(.43,1.19),(.48,1.2),(.485,1.23),(.47,1.25),(.485,1.28),(.47,1.3),(.485,1.33),(.47,1.37),(.45,1.4),(0,1.42)],lid,name='lid')
    B.camera((0,-5.9,1.9),(0,0,.71),80)
def steak(size=1.5):
    n=1024; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]
    O=[(-.72,.55),(-.3,.72),(.3,.68),(.72,.45),(.8,.05),(.6,-.3),(.3,-.42),(.12,-.72),(-.18,-.7),(-.3,-.35),(-.66,-.2),(-.82,.2)]
    pts=[]
    for i,p in enumerate(O):
        p0,p1,p2,p3=[Vector(O[(i+k)%len(O)]) for k in(-1,0,1,2)]
        for t in np.linspace(0,1,14,endpoint=False): pts.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    q=np.stack([x,y],-1); d=np.full((n,n),9.)
    for i in range(len(pts)):
        a=np.array(pts[i-1]); b=np.array(pts[i]); e=b-a; t=np.clip(((q-a)@e)/(e@e+1e-12),0,1); d=np.minimum(d,np.linalg.norm(q-a-t[...,None]*e,axis=-1))
    a=np.zeros((n,n,3))+(.24,.011,.012); a=mix(a,(.11,.002,.005),(fbm(n,n,190,11)-.45)*4); a=mix(a,(.4,.04,.035),(fbm(n,n,60,12)-.52)*5)
    wx=(fbm(n,n,45,30)-.5)*.16; a=mix(a,(.07,.002,.003),(fbm(n,n,22,31)-.6)*5)
    for cell,seed,width in((110,13,30),(48,19,22)):
        w=fbm(n,n,cell,seed); a=mix(a,(.55,.3,.24),np.clip(1-np.abs(w-.5)*width,0,1)*np.clip((fbm(n,n,140,seed+1)-.46)*4,0,.8))
    a=mix(a,(.68,.45,.36),(fbm(n,n,11,21)-.69)*9)
    fat=np.zeros((n,n,3))+(.66,.5,.34); fat=mix(fat,(.72,.62,.48),(fbm(n,n,55,15)-.45)*5); fat=mix(fat,(.45,.2,.15),(fbm(n,n,38,22)-.52)*5); fat=mix(fat,(.5,.33,.14),(fbm(n,n,120,23)-.55)*4)
    side_=np.clip((-.55*x-y)*1.6+.25,0,1)                                  # picture top and left (image row -1 is the far edge)
    side_=np.clip((y+.35*-x)*1.7+.1,0,1)
    wid=.018+.12*side_*(.55+fbm(n,n,120,24))+(fbm(n,n,35,25)-.5)*.05
    gap=np.clip((fbm(n,n,150,26)-.3)*6+side_*3,0,1)
    a=a*(1-np.clip((wid-d+wx*.25)*28,0,1)*gap)[...,None]+fat*np.clip((wid-d+wx*.25)*28,0,1)[...,None]*gap[...,None]
    def stroke(P_):
        T_=np.full((n,n),9.)
        for (ax,ay,ar),(bx,by,br) in zip(P_,P_[1:]):
            e=np.array((bx-ax,by-ay)); t=np.clip(((q-(ax,ay))@e)/(e@e),0,1); T_=np.minimum(T_,np.linalg.norm(q-(ax,ay)-t[...,None]*e,axis=-1)-(ar+(br-ar)*t))
        return T_
    T=stroke([(-.08,.5,.055),(.02,.3,.025),(.12,.12,.012),(.1,-.12,.022),(.2,-.34,.008),(.18,-.62,.014)])+wx*.45
    a=a*(1-np.clip(-T*40,0,1))[...,None]+fat*np.clip(-T*40,0,1)[...,None]
    bx_,by_=x+.3+wx*.3,y-.16+(fbm(n,n,60,32)-.5)*.1; rb=np.sqrt((bx_*1.15)**2+(by_*.95)**2)
    a=mix(a,(.5,.3,.22),(.2-rb)*30); a=mix(a,(.52,.43,.27),(.165-rb)*40)
    marrow=mix(np.zeros((n,n,3))+(.2,.025,.015),(.5,.22,.1),(fbm(n,n,16,27)-.5)*6)
    k_=np.clip((.095-rb)*30,0,1)[...,None]; a=a*(1-k_)+marrow*k_
    top=textured('steak',image('steak',a),.3,1.); side=textured('side',image('side',mix(mix(np.zeros((n,n,3))+(.2,.008,.008),(.07,.002,.003),(fbm(n,n,80,28)-.5)*6),(.62,.45,.32),(fbm(n,n,100,18)-.55)*6)),.25,.7)
    bm=bmesh.new(); k=size/2; V=[bm.verts.new((p.x*k,p.y*k,0)) for p in pts]; f=bm.faces.new(V); uv=bm.loops.layers.uv.new()
    r=bmesh.ops.extrude_face_region(bm,geom=[f]); up=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]; bmesh.ops.translate(bm,verts=up,vec=(0,0,.17))
    bm.normal_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces:
        flat=abs(f.normal.z)>.5; f.material_index=0 if flat else 1
        for l in f.loops: c=l.vert.co/k; l[uv].uv=(c.x/2+.5,c.y/2+.5) if flat else (math.atan2(c.y,c.x),l.vert.co.z/.16)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if f.normal.z>.5])
    for _ in range(3): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if all(f.normal.z>.5 for f in e.link_faces)],cuts=1,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4 and f.normal.z>.5]); bm.normal_update()
    for v in bm.verts:
        if v.co.z>.1 and not v.is_boundary: v.co.z+=noise.noise(v.co*4.5)*.05+noise.noise(v.co*11)*.016
    me=bpy.data.meshes.new('steak'); bm.to_mesh(me); bm.free(); me.materials.append(top); me.materials.append(side)
    o=bpy.data.objects.new('steak',me); bpy.context.collection.objects.link(o); m=o.modifiers.new('b','BEVEL'); m.width=.045; m.segments=4; m.limit_method='ANGLE'; m.angle_limit=math.radians(50)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); o2=bpy.data.objects.new('steak2',bpy.data.meshes.new_from_object(o.evaluated_get(dg))); bpy.context.collection.objects.link(o2); bpy.data.objects.remove(o)
    o2.data.transform(Matrix.Translation((0,-.06,.02))); return [o2]
def inside(objs,w,h):
    """Scales down (never up past 5 %) and centres the item inside the seams and below the zip, as the camera sees it:
    the camera leans, so height pushes a point up the picture by TILT per unit."""
    TILT=.8/2.9; P=[v.co for o in objs for v in o.data.vertices]; x0_=min(p.x for p in P); x1_=max(p.x for p in P); z0=min(p.z for p in P)
    lo=min(p.y+TILT*p.z for p in P); hi=max(p.y+TILT*p.z for p in P)
    x1=w/2-.17; y0,y1=-h/2+.14,h/2-h*.13-.1                  # y1: under the zip's lower bar
    k=min(2*x1/(x1_-x0_),(y1-y0)/(hi-lo),1.05); cx=(x0_+x1_)/2
    for o in objs:
        for v in o.data.vertices:
            c=v.co; z=z0+(c.z-z0)*k
            v.co=((c.x-cx)*k,(y0+y1)/2+(c.y+TILT*c.z-(lo+hi)/2)*k-TILT*z,z)
        o.data.update()
    print('INSIDE',round(k,3),'top',round(max(v.co.y+TILT*v.co.z for o in objs for v in o.data.vertices),3),'zip',round(h/2-h*.13,3))
def bagged_part(make,w=2.15,h=1.5,tex='wood/wood_table_01',dark=.45):
    def f():
        B.surface(tex,3,dark=dark); B.world((.55,.62,.75),.35)
        B.light('AREA',(-1.6,1.2,2.2),80,.5,(1,.95,.87)); B.light('AREA',(2.2,-1.2,2),30,1.2,(.75,.85,1)); B.light('AREA',(.9,1.8,1.4),35,.35); B.light('AREA',(-.5,-.8,2.6),30,2); B.camera((0,-.8,3),(0,0,.1),50)
        k=make(); jumble(n+'in',k); inside(k,w,h); bag(k,w,h); lay_bag(n)
    return f
B.GD=WORK+'/gd/'
LEG=('bip01_r_forearm','bip01_r_hand','bip01_r_finger0'); TAIL=('bip01_tail','bip01_tail1','bip01_tail2','bip01_tail3')
boar='monsters/mutant_boar/mutant_boar'
S={'leg':bagged_part(lambda:sever(boar,LEG,(0,0,200),1.55,bone=.09,fat=1.35,bright=2.7)),
'tail':bagged_part(lambda:sever('monsters/dog/dog_red',TAIL,(14,0,17),1.75,bone=.04,fat=2.1,bend=.45,bright=2.8,fur=26000),2.15,1.25,'wood/wood_old',.45),
'meat':bagged_part(steak,1.9,1.65),
'eye':jar_eye}
a=sys.argv[sys.argv.index('--')+1:]; mask=a[:1]==['mask']; names=a[mask:] or list(S)
for n in names:
    s=B.reset(); s.cycles.transparent_max_bounces=32; S[n]()
    if mask:
        s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
        for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Plane')]: bpy.data.objects.remove(o)
    B.render(f"{WORK}/out/p_{n}{'_mask' if mask else ''}.png",664,376)
