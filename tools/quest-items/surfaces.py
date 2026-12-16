"""Surfaces a player would lay a weapon on, built as real 3D props: crates, table, workbench, steel cabinet, canvas.
exec'd by batch.py after ground.py (needs B, bpy, _stage, _image). Measures are metres, scaled to the weapon's real size.
Local frame: the top is z=0, the front edge y=0, +y away from the viewer. Every object is named 'Plane...' so the mask render drops it."""
import math,random,bmesh
from mathutils import noise,Matrix,Vector
from mathutils.kdtree import KDTree

def _skin(M,tex,tile=.6,turn=False,value=1.,sat=1.,rough=.75,metal=0.,bump=.5,wear=None,vary=.25,gloss=.0):
    """Texture over the UVs (metres); wear = colour of rubbed edges; vary = brightness spread between objects."""
    u=M.median_scale; _stage(tex)
    m=bpy.data.materials.new('s'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); b.inputs['Specular IOR Level'].default_value=.3; b.inputs['Metallic'].default_value=metal
    uv=N.new('ShaderNodeUVMap'); k=N.new('ShaderNodeMapping'); k.inputs['Scale'].default_value=(1/tile,1/tile,1); k.inputs['Rotation'].default_value=(0,0,math.pi/2 if turn else 0)
    t=N.new('ShaderNodeTexImage'); t.image=_image(tex); L.new(uv.outputs[0],k.inputs[0]); L.new(k.outputs[0],t.inputs[0])
    geo=N.new('ShaderNodeNewGeometry'); info=N.new('ShaderNodeObjectInfo')
    def math_(op,a,c):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,x in enumerate((a,c)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    def rng(x,a,c,lo,hi):
        n=N.new('ShaderNodeMapRange'); L.new(x,n.inputs['Value'])
        for s,v in (('From Min',a),('From Max',c),('To Min',lo),('To Max',hi)): n.inputs[s].default_value=v
        return n.outputs[0]
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5/u; nz.inputs['Detail'].default_value=7; L.new(geo.outputs['Position'],nz.inputs['Vector'])
    val=math_('MULTIPLY',math_('MULTIPLY',rng(info.outputs['Random'],0,1,1-vary,1+vary),rng(nz.outputs['Fac'],.35,.65,.72,1.1)),value)   # grime
    h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; L.new(t.outputs['Color'],h.inputs['Color']); L.new(val,h.inputs['Value']); out=h.outputs[0]
    if wear:
        bv=N.new('ShaderNodeBevel'); bv.samples=8; bv.inputs['Radius'].default_value=.006*u
        d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(bv.outputs[0],d.inputs[0]); L.new(geo.outputs['Normal'],d.inputs[1])
        f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=45/u; f.inputs['Detail'].default_value=5; L.new(geo.outputs['Position'],f.inputs['Vector'])
        e=math_('MULTIPLY',rng(d.outputs['Value'],.995,.9,0,1),rng(f.outputs['Fac'],.4,.58,0,.8))
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(e,x.inputs['Factor']); L.new(out,x.inputs[6]); x.inputs[7].default_value=(*wear,1); out=x.outputs[2]
    L.new(out,b.inputs['Base Color'])
    g=N.new('ShaderNodeRGBToBW'); L.new(t.outputs['Color'],g.inputs[0]); L.new(rng(g.outputs[0],.1,.6,rough+gloss,rough-gloss),b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.004*u; L.new(g.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def _plain(col,rough=.5,metal=0.):
    m=bpy.data.materials.new('p'); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; return m
def _add(M,bm,mat,r,smooth=False):
    """bmesh in metres -> object, with box-mapped UVs at a random spot of the texture."""
    uv=bm.loops.layers.uv.new('UVMap'); du,dv=r.random()*5,r.random()*5; bm.normal_update()
    for f in bm.faces:
        n=[abs(x) for x in f.normal]; f.smooth=smooth
        for l in f.loops:
            p=l.vert.co; l[uv].uv=((p.x,p.y) if n[2]>=max(n[:2]) else (p.x,p.z) if n[1]>=n[0] else (p.y,p.z)); l[uv].uv.x+=du; l[uv].uv.y+=dv
    me=bpy.data.meshes.new('part'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o=bpy.data.objects.new('Plane',me); bpy.context.collection.objects.link(o); o.matrix_world=M; return o
def _box(M,r,mat,lo,hi,bevel=.003,warp=.0,cuts=0):
    """Box from lo to hi; warp = how far its faces wander (never above the top)."""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); lo,hi=Vector(lo),Vector(hi)
    for v in bm.verts: v.co=Vector(((lo[i]+hi[i])/2+v.co[i]*(hi[i]-lo[i]) for i in range(3)))
    sharp=list(bm.edges); bmesh.ops.bevel(bm,geom=sharp,offset=bevel,segments=2,affect='EDGES',profile=.6)
    if cuts:
        ax=max(range(3),key=lambda i:hi[i]-lo[i]); n=Vector([i==ax for i in range(3)])
        for k in range(1,cuts): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=lo+n*(hi[ax]-lo[ax])*k/cuts,plane_no=n)
        s=r.random()*50
        for v in bm.verts:
            q=v.co*7+Vector((s,s,s)); d=noise.noise_vector(q)*warp; v.co+=Vector((d.x*.5,d.y,-abs(d.z)))
    return _add(M,bm,mat,r)
def _stud(M,r,mat,x,y,rad,h=.0012,z=0,seg=14):
    """Nail, rivet or bolt head on the top."""
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=rad,radius2=rad*.75,depth=h,matrix=Matrix.Translation((x,y,z+h/2))); _add(M,bm,mat,r)
def _boards(M,r,mat,depth,width,thick=.022,gap=.005,half=.9,nails=(),warp=.0015,bevel=.003):
    """Boards lying left to right, from the front edge (y=0) to depth; nails at the x positions given."""
    y=0; iron=_plain((.035,.028,.024),.6,.4)
    while y<depth:
        w=width*r.uniform(.85,1.15); dz=-r.uniform(0,.002); dx=r.uniform(-.012,.012)
        _box(M,r,mat,(-half+dx,y,-thick+dz),(half+dx,y+w,dz),bevel,warp,40)
        for x in nails:
            for f in (.25,.75): _stud(M,r,iron,x+r.uniform(-.006,.006),y+w*f,.0032,z=dz-.0008)
        y+=w+gap*r.uniform(.6,1.6)
def _floor(M,r,depth,h,tex='ston/ston_stena_pod_03',value=.35):
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=4,matrix=Matrix.Translation((0,0,-h))); _add(M,bm,_skin(M,tex,1.2,value=value,vary=0),r)

def crate(M,r,depth,pts,tex='wood/wood_jasik',turn=True,value=1.35,wear=(.3,.22,.13)):
    """Painted ammunition crate: nailed lid boards, a front wall with battens and a steel strap."""
    mat=_skin(M,tex,1.3,turn,value,wear=wear,rough=.7)
    _boards(M,r,mat,depth,.105,nails=(-.42,-.14,.14,.42),warp=.002)
    for k in range(3): _box(M,r,mat,(-.88,.014,-.03-.1*(k+1)),(.88,.034,-.034-.1*k),.003,.001,30)
    for x in (-.42,.42): _box(M,r,mat,(x-.035,-.004,-.33),(x+.035,.013,-.024),.003)
    _floor(M,r,depth,.34)
def pallet(M,r,depth,pts):
    """Unpainted crate: old grey-brown boards with wide gaps over cross beams."""
    mat=_skin(M,'wood/wood_board_01',.55,True,1.5,rough=.85,bump=.8,wear=(.34,.27,.19),vary=.3)
    _boards(M,r,mat,depth,.125,.02,.013,nails=(-.3,0,.3),warp=.003)
    for x in (-.3,0,.3): _box(M,r,mat,(x-.04,.01,-.1),(x+.04,depth,-.026),.004,.002,20)
    _floor(M,r,depth,.3,value=.25)
def table(M,r,depth,pts):
    """Kitchen table: four wide glued boards, worn varnish, an apron under the edge."""
    mat=_skin(M,'wood/wood_table_02',.9,False,1.25,.85,rough=.5,bump=.25,wear=(.36,.22,.1),vary=.1,gloss=.12)
    _boards(M,r,mat,depth,.19,.028,.0012,warp=.0006,bevel=.004)
    _box(M,r,mat,(-.85,.03,-.12),(.85,.052,-.03),.002); _floor(M,r,depth,.75,'wood/wood_old',.4)
def bench(M,r,depth,pts):
    """Workbench: heavy dark planks, an angle iron screwed along the front edge."""
    mat=_skin(M,'wood/wood_doski2',.6,False,1.7,.9,rough=.7,bump=.8,wear=(.3,.23,.15),vary=.2)
    _boards(M,r,mat,depth,.16,.05,.004,nails=(-.36,.36),warp=.0015,bevel=.005)
    iron=_skin(M,'mtl/mtl_rusted_01',.35,value=.7,rough=.5,metal=.5,wear=(.5,.47,.43),vary=0)
    _box(M,r,iron,(-.9,-.004,-.0025),(.9,.034,.0025),.001); _box(M,r,iron,(-.9,-.006,-.04),(.9,-.002,.0025),.001)
    for x in (-.44,-.22,0,.22,.44): _stud(M,r,_plain((.3,.28,.26),.4,.8),x,.017,.005,.0018,.0025)
    _floor(M,r,depth,.8)
def _sheet(M,r,mat,depth,half=.9,dent=.0025,round_=.008):
    """Thin steel top with shallow dents and a folded front edge."""
    bm=bmesh.new(); nx,ny=150,90; s=r.random()*40; prof=[(0,-.05),(0,-.03),(0,-round_)]+[(round_*(1-math.cos(a)),-round_*(1-math.sin(a))) for a in (.4,.8,1.2,math.pi/2)]
    prof+=[(round_+(depth-round_)*k/ny,0) for k in range(1,ny+1)]
    V=[[bm.verts.new((-half+2*half*i/nx,y,z-(dent*max(0,noise.fractal(Vector((i/nx*2*half*5+s,y*5,s)),1,2,3)) if y>round_ else 0))) for i in range(nx+1)] for y,z in prof]
    for a,b in zip(V,V[1:]):
        for i in range(nx): bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
    _add(M,bm,mat,r,True)
def cabinet(M,r,depth,pts):
    """Painted steel cabinet or locker lying on its back: chipped paint, a riveted seam."""
    mat=_skin(M,'mtl/mtl_pod_green',.8,value=.8,sat=.8,rough=.45,metal=.15,bump=.3,wear=(.2,.12,.07),vary=0,gloss=.1)
    _sheet(M,r,mat,depth)
    for k in range(-9,10): _stud(M,r,mat,k*.085,.028,.0048,.002)
    _floor(M,r,depth,.5)
def steel(M,r,depth,pts):
    """Bare steel bench top: two scratched plates, bolted."""
    mat=_skin(M,'mtl/mtl_plates',2.6,value=.75,sat=.5,rough=.42,metal=.55,bump=.12,wear=(.55,.53,.5),vary=.08,gloss=.1); x=r.choice((-.17,.17))
    _box(M,r,mat,(-.9,0,-.006),(x-.0012,depth,0),.0015); _box(M,r,mat,(x+.0012,0,-.006),(.9,depth,0),.0015)
    iron=_plain((.16,.15,.14),.45,.8)
    for d in (-.022,.022):
        for k in range(8): _stud(M,r,iron,x+d,.025+k*.11,.0055,.0022,seg=6)
    _box(M,r,_skin(M,'mtl/mtl_rusted_01',.4,value=.6),(-.9,.004,-.06),(.9,.02,-.007),.002); _floor(M,r,depth,.8)
def canvas(M,r,depth,pts):
    """Canvas sheet over a table: folds that flatten under the weapon, hanging over the front edge."""
    mat=_skin(M,'prop/prop_brezent',.5,value=1.5,rough=.95,bump=.5,vary=0)
    kd=KDTree(len(pts))
    for i,p in enumerate(pts): kd.insert((p.x,p.y,0),i)
    kd.balance(); bm=bmesh.new(); nx,ny=300,230; s=r.random()*40; V=[]; drop=.12
    for j in range(ny+1):
        t=-drop+(depth+drop)*j/ny; row=[]
        for i in range(nx+1):
            x=-.8+1.6*i/nx; y=max(t,0); w=min(1,max(0,(kd.find((x,y,0))[2]-.004)/.07)); w=w*w*(3-2*w)
            a=noise.noise(Vector((x*2.2+y*1.6+s,y*3.4-x*1.2,s))); f=(1-min(1,abs(a)*5))**2*.026+(1-min(1,abs(noise.noise(Vector((x*4-y*3,y*5+s,s*2))))*5))**2*.01
            z=f*w-.0006; yy=y
            if t<.02:   # round the edge, then hang
                q=min(1,(.02-t)/.04)*math.pi/2; yy=.02-.02*math.sin(q)+(.006*noise.noise(Vector((x*14,s,t*3))) if t<-.02 else 0); z=z*(1-q/1.571)-.02*(1-math.cos(q))+min(0,t+.02)
            row.append(bm.verts.new((x,yy,z)))
        V.append(row)
    for a,b in zip(V,V[1:]):
        for i in range(nx): bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
    _add(M,bm,mat,r,True); _floor(M,r,depth,.75)
SURFACES=(table,crate,steel,pallet,cabinet,bench,canvas)

def lay_on(name,kind,objs,u):
    """Puts SURFACES[kind] under the weapon objs (bottom at z=0); u = scene units per metre."""
    r=random.Random('surface'+name); yaw=math.radians(r.uniform(3,9)*r.choice((-1,1)))
    P=[o.matrix_world@v.co for o in objs for v in o.data.vertices]; R=Matrix.Rotation(-yaw,4,'Z'); Q=[R@p for p in P]
    x=(min(q.x for q in Q)+max(q.x for q in Q))/2; y=min(q.y for q in Q)-.1; top=max(q.y for q in Q)+.75   # front edge just below the weapon
    M=Matrix.Rotation(yaw,4,'Z')@Matrix.Translation((x,y,0))@Matrix.Scale(u,4); I=M.inverted()
    SURFACES[kind%len(SURFACES)](M,r,max(.3,(top-y)/u),[I@p for p in P[::7]])
