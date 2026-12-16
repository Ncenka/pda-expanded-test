"""Natural 3D grounds under a held artefact: uneven soil of two textures with stones, grass, leaves or puddles.
exec'd by batch.py (needs B, bpy, Vector). Every object is named 'Plane...' so the mask render drops it."""
import math,random,bmesh
from mathutils import noise,Matrix,Vector,Euler

def _obj(me,loc=(0,0,0),rot=(0,0,0),scale=1,name='Plane'):
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=rot; o.scale=(scale,)*3; return o
def _image(n):
    return bpy.data.images.load(B.GD+'textures/'+n+'.dds',check_existing=True)
def _stage(n):
    import shutil,os
    src=B.ROOT+'/external/unpacked/anomaly/textures/'+n+'.dds'; dst=B.GD+'textures/'+n+'.dds'
    if not os.path.exists(dst): os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copyfile(src,dst)
def _mat(col=None,texs=(),tile=.7,rough=.85,value=1.,mix=2.5,bump=.6,box=False):
    """One colour, or two textures mixed by large noise patches."""
    m=bpy.data.materials.new('g'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.2
    if not texs: b.inputs['Base Color'].default_value=(*col,1); return m
    geo=N.new('ShaderNodeNewGeometry'); k=N.new('ShaderNodeMapping'); k.inputs['Scale'].default_value=(1/tile,)*3; L.new(geo.outputs['Position'],k.inputs[0])
    t=[]
    for n in texs:
        _stage(n); i=N.new('ShaderNodeTexImage'); i.image=_image(n); L.new(k.outputs[0],i.inputs[0]); t.append(i)
        if box: i.projection='BOX'; i.projection_blend=.3
    out=t[0].outputs['Color']
    if len(t)>1:
        nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=mix; nz.inputs['Detail'].default_value=8; L.new(geo.outputs['Position'],nz.inputs['Vector'])
        r=N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.44; r.inputs['From Max'].default_value=.58; L.new(nz.outputs['Fac'],r.inputs['Value'])
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(r.outputs[0],x.inputs['Factor']); L.new(out,x.inputs[6]); L.new(t[1].outputs['Color'],x.inputs[7]); out=x.outputs[2]
    h=N.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=value; L.new(out,h.inputs['Color']); L.new(h.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.03
    g=N.new('ShaderNodeRGBToBW'); L.new(out,g.inputs[0]); L.new(g.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def _height(x,y,z0,amp,seed):
    p=Vector((x*2.2+seed,y*2.2-seed,seed*.37))
    return z0+amp*(noise.fractal(p,1,2,4)+.25*noise.noise(p*6))
def _soil(c,z0,amp,seed,mat):
    n=240; size=6; y0=c.y-.6
    V=[(x,y,_height(x,y,z0,amp,seed)) for j in range(n+1) for x,y in ((c.x+(i/n-.5)*size,y0+j/n*size) for i in range(n+1))]
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    me=bpy.data.meshes.new('soil'); me.from_pydata(V,[],F); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    _obj(me)
def _stone(r,mat):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    off=Vector((r.random()*9,r.random()*9,r.random()*9))
    for v in bm.verts: v.co*=1+.45*noise.fractal(v.co*1.3+off,1,2,3); v.co.z*=.6
    me=bpy.data.meshes.new('stone'); bm.to_mesh(me); bm.free(); me.materials.append(mat); return me
def _tuft(r,mats,blades,length,spread):
    V=[]; F=[]; M=[]
    for _ in range(blades):
        a=r.uniform(0,6.283); h=length*r.uniform(.5,1.2); lean=r.uniform(.2,.9)*spread; w=r.uniform(.0025,.0045)
        base=Vector((r.uniform(-.02,.02),r.uniform(-.02,.02),0)); d=Vector((math.cos(a),math.sin(a),0)); side=Vector((-d.y,d.x,0))
        n=len(V)
        for k in range(5):
            t=k/4; p=base+d*(h*lean*t*t)+Vector((0,0,h*(t-.35*lean*t*t)))
            V+=[p-side*w*(1-t*.9),p+side*w*(1-t*.9)]
        m=r.randrange(len(mats))
        for k in range(4): F.append((n+2*k,n+2*k+1,n+2*k+3,n+2*k+2)); M.append(m)
    me=bpy.data.meshes.new('tuft'); me.from_pydata(V,[],F)
    for m in mats: me.materials.append(m)
    for p,m in zip(me.polygons,M): p.material_index=m
    return me
def _leaf(r,mat):
    pts=[(-.5,0),(-.25,.24),(.1,.28),(.5,0),(.1,-.28),(-.25,-.24)]
    V=[(x,y,.22*abs(y)+r.uniform(-.05,.05)) for x,y in pts]+[(0,0,0)]
    me=bpy.data.meshes.new('leaf'); me.from_pydata(V,[],[(i,(i+1)%6,6) for i in range(6)]); me.materials.append(mat); return me
def _scatter(r,meshes,count,c,z0,amp,seed,size,lift=0,tilt=.25,clump=0):
    k=0
    while k<count:
        x=c.x+r.uniform(-1.6,1.6); y=c.y+r.uniform(.3,3.4)
        if clump and noise.noise(Vector((x*2.5+seed,y*2.5,1.7)))<r.uniform(-.1,.3): continue
        s=r.uniform(*size)
        _obj(r.choice(meshes),(x,y,_height(x,y,z0,amp,seed)+lift*s),(r.uniform(-tilt,tilt),r.uniform(-tilt,tilt),r.uniform(0,6.283)),s); k+=1

def meadow(r,c,z0,seed):
    amp=.04; _soil(c,z0,amp,seed,_mat(texs=('grnd/grnd_zemlya','grnd/grnd_rostok_grass2'),value=.8))
    greens=[_mat(col) for col in ((.06,.11,.02),(.11,.16,.03),(.2,.18,.06),(.3,.23,.09))]
    _scatter(r,[_tuft(r,greens,45,.11,.8) for _ in range(6)],650,c,z0,amp,seed,(.6,1.3),tilt=.1,clump=1)
    st=_mat(texs=('grnd/grnd_rocks_01',),tile=.3,box=True); _scatter(r,[_stone(r,st) for _ in range(4)],40,c,z0,amp,seed,(.008,.03),.2)
def forest(r,c,z0,seed):
    amp=.05; _soil(c,z0,amp,seed,_mat(texs=('grnd/grnd_land_01','grnd/grnd_dirt_dark2'),value=.9))
    leaves=[_leaf(r,_mat(col,rough=.6)) for col in ((.28,.1,.015),(.4,.2,.02),(.14,.06,.02),(.23,.15,.04),(.08,.04,.015))]
    _scatter(r,leaves,1400,c,z0,amp,seed,(.035,.085),.12,tilt=.5,clump=1)
    _scatter(r,[_tuft(r,[_mat((.07,.1,.025)),_mat((.15,.12,.04))],25,.1,.9) for _ in range(3)],90,c,z0,amp,seed,(.5,1.2))
    twig=bpy.data.meshes.new('twig'); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=6,radius1=.022,radius2=.01,depth=1,matrix=Matrix.Rotation(math.pi/2,4,'Y'))
    bm.to_mesh(twig); bm.free(); twig.materials.append(_mat((.07,.045,.025)))
    _scatter(r,[twig],60,c,z0,amp,seed,(.1,.3),.04,tilt=.15)
def gravel(r,c,z0,seed):
    amp=.05; _soil(c,z0,amp,seed,_mat(texs=('grnd/grnd_shlak_03','grnd/grnd_dirt_dust_02'),value=.75))
    st=[_mat(texs=(t,),tile=.25,box=True,value=v) for t,v in (('grnd/grnd_rocks_01',1.2),('grnd/grnd_concrete_01',.7),('grnd/grnd_rocks_02',1.3))]
    S=[_stone(r,m) for m in st for _ in range(3)]
    _scatter(r,S,1300,c,z0,amp,seed,(.008,.03),.25,tilt=.6); _scatter(r,S,45,c,z0,amp,seed,(.05,.11),.2,tilt=.4)
    _scatter(r,[_tuft(r,[_mat((.3,.23,.09)),_mat((.18,.15,.07))],30,.11,.7) for _ in range(3)],25,c,z0,amp,seed,(.6,1.2))
def cracked(r,c,z0,seed):
    amp=.025; _soil(c,z0,amp,seed,_mat(texs=('grnd/grnd_mudwalls_iov',),tile=.9,value=.6,bump=1.))
    st=_mat(texs=('grnd/grnd_concrete_01',),tile=.25,box=True,value=.7); S=[_stone(r,st) for _ in range(5)]
    _scatter(r,S,160,c,z0,amp,seed,(.006,.025),.2,tilt=.5); _scatter(r,S,10,c,z0,amp,seed,(.05,.1),.15)
    dry=[_mat((.42,.3,.12)),_mat((.28,.2,.08))]; _scatter(r,[_tuft(r,dry,60,.15,.7) for _ in range(4)],75,c,z0,amp,seed,(.6,1.2),clump=1)
def swamp(r,c,z0,seed):
    amp=.07; _soil(c,z0,amp,seed,_mat(texs=('grnd/grnd_dirt_dark_01','grnd/grnd_mp_01'),rough=.5,value=1.))
    water=_mat((.012,.016,.01),rough=.04)
    me=bpy.data.meshes.new('water'); z=z0-amp*.12; me.from_pydata([(c.x-3,c.y-.6,z),(c.x+3,c.y-.6,z),(c.x+3,c.y+5,z),(c.x-3,c.y+5,z)],[],[(0,1,2,3)]); me.materials.append(water); _obj(me)
    reeds=[_mat((.09,.11,.03)),_mat((.24,.2,.08)),_mat((.05,.07,.02))]
    _scatter(r,[_tuft(r,reeds,28,.2,.6) for _ in range(5)],170,c,z0,amp,seed,(.5,1.2),tilt=.1,clump=1)
    st=_mat(texs=('grnd/grnd_rocks_01',),tile=.3,box=True); _scatter(r,[_stone(r,st) for _ in range(3)],30,c,z0,amp,seed,(.02,.06),.2)
GROUNDS=(meadow,forest,gravel,cracked,swamp)

def ground(name,kind,c):
    """Ground GROUNDS[kind] below the hand at c, lit by a low sun and blurred with distance."""
    seed=sum(map(ord,name))%997; r=random.Random(name)
    GROUNDS[kind%len(GROUNDS)](r,c,c.z-.42,seed*.13)
    sun=bpy.data.lights.new('sun','SUN'); sun.energy=2.2; sun.color=(1,.87,.68); sun.angle=.06
    _obj(sun,rot=(math.radians(35),math.radians(-55),0),name='sun')
def focus(c):
    cam=bpy.context.scene.camera; d=cam.data.dof; d.use_dof=True; d.focus_distance=(Vector(c)+Vector((0,0,.05))-cam.location).length; d.aperture_fstop=6.5
