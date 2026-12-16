"""Mutant parts as their icons show them: in a clear zip bag or a jar of liquid. blender.exe --background --python bagged.py -- [mask] <names>"""
import sys,os,math
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); exec(open(HERE+'/render.py').read().split('a=sys.argv')[0])
from mathutils import Vector,noise
import numpy as np
def mat(name,col,rough=.5,alpha=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Alpha'].default_value=alpha; return m
def film(clear=.025,rough=.2,tintc=(.92,.95,.97)):
    """Thin plastic or glass: see-through, with reflections that grow at grazing angles and on creases."""
    m=bpy.data.materials.new('film'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear()
    o=N.new('ShaderNodeOutputMaterial'); x=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); g=N.new('ShaderNodeBsdfGlossy'); w=N.new('ShaderNodeLayerWeight'); a=N.new('ShaderNodeMapRange')
    t.inputs[0].default_value=(*tintc,1); g.inputs['Roughness'].default_value=rough*.6; w.inputs['Blend'].default_value=.35
    a.inputs['To Min'].default_value=clear; a.inputs['To Max'].default_value=.2; L.new(w.outputs['Facing'],a.inputs['Value'])
    cr=N.new('ShaderNodeTexNoise'); cr.inputs['Scale'].default_value=2.3; cr.inputs['Detail'].default_value=1; cr.inputs['Distortion'].default_value=1.6; tc=N.new('ShaderNodeNewGeometry'); L.new(tc.outputs['Position'],cr.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.09; L.new(cr.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],g.inputs['Normal']); L.new(a.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def plastic():
    """Bag front: see-through with a faint milky veil; crease lines catch the light and whiten."""
    m=bpy.data.materials.new('plastic'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear()
    def math_(op,a,b=None):
        k=N.new('ShaderNodeMath'); k.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): k.inputs[i].default_value=v
            else: L.new(v,k.inputs[i])
        return k.outputs[0]
    geo=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,.5); mp.inputs['Scale'].default_value=(1,3.2,1); L.new(geo.outputs['Position'],mp.inputs[0])
    def ridge(scale,width):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=0; n.inputs['Distortion'].default_value=.35; L.new(mp.outputs[0],n.inputs['Vector'])
        return math_('POWER',math_('MAXIMUM',math_('SUBTRACT',1,math_('MULTIPLY',math_('ABSOLUTE',math_('SUBTRACT',n.outputs[0],.5)),1/width)),0),2)
    cr=math_('MAXIMUM',ridge(.9,.028),math_('MULTIPLY',ridge(1.9,.02),.45))
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.05; L.new(cr,bp.inputs['Height'])
    t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.93,.95,.96,1)
    d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.8,.84,.88,1); L.new(bp.outputs[0],d.inputs['Normal'])
    g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.13; L.new(bp.outputs[0],g.inputs['Normal'])
    w=N.new('ShaderNodeLayerWeight'); w.inputs['Blend'].default_value=.4; L.new(bp.outputs[0],w.inputs['Normal'])
    a=N.new('ShaderNodeMixShader'); L.new(math_('ADD',.03,math_('MULTIPLY',cr,.07)),a.inputs[0]); L.new(t.outputs[0],a.inputs[1]); L.new(d.outputs[0],a.inputs[2])
    x=N.new('ShaderNodeMixShader'); L.new(math_('ADD',.02,math_('MULTIPLY',w.outputs['Facing'],.15)),x.inputs[0]); L.new(a.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2])
    o=N.new('ShaderNodeOutputMaterial'); L.new(x.outputs[0],o.inputs[0]); return m
def mesh(name,V,F,m,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    return o
def bag(items,w,h,cx=0,cy=0,blood=True):
    """A zip bag lying over the items: the front film is draped on their height field and creased with noise."""
    bpy.context.view_layer.update(); n,k=150,int(150*h/w)+1
    X=np.linspace(cx-w/2,cx+w/2,n); Y=np.linspace(cy-h/2,cy+h/2,k); Z=np.zeros((k,n)); dg=bpy.context.evaluated_depsgraph_get()
    for o in items:
        for j,y in enumerate(Y):
            for i,x in enumerate(X):
                hit,loc,_,_=o.ray_cast((x,y,9),(0,0,-1))
                if hit: Z[j,i]=max(Z[j,i],loc.z)
    def box(a,r,f):
        p=np.pad(a,r,mode='edge'); v=np.lib.stride_tricks.sliding_window_view(p,(2*r+1,2*r+1)); return f(v,axis=(2,3))
    D=box(box(box(Z,7,np.max),10,np.mean),9,np.mean); D=np.maximum(D,box(Z,2,np.max))
    V=[]
    for j,y in enumerate(Y):
        for i,x in enumerate(X):
            u,v=i/(n-1),j/(k-1); edge=min(1,min(u,1-u,v,1-v)/.07)
            c=noise.noise(Vector((x*2.2,y*2.2,.7)))*.025+abs(noise.noise(Vector((x*4,y*3,2.3))))*.028
            c+=(1-abs(noise.noise(Vector((x*2.6+y*1.4,y*5.2-x*2,5.1)))))**6*.035
            V.append((x+noise.noise(Vector((y*4,.3,1)))*.015*(1-edge),y+noise.noise(Vector((x*4,1.7,0)))*.015*(1-edge),(D[j,i]*edge+.014+c*edge)))
    F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(k-1) for i in range(n-1)]
    mesh('front',V,F,plastic()).visible_shadow=False
    mesh('back',[(cx-w/2,cy-h/2,.004),(cx+w/2,cy-h/2,.004),(cx+w/2,cy+h/2,.004),(cx-w/2,cy+h/2,.004)],[(0,1,2,3)],mat('back',(.75,.8,.85),.2,.1),False)
    def bar(y,t,m,z=.03,x0=-w/2,x1=w/2): mesh('bar',[(cx+x0,y-t/2,z),(cx+x1,y-t/2,z),(cx+x1,y+t/2,z),(cx+x0,y+t/2,z)],[(0,1,2,3)],m,False)
    top=cy+h/2
    bar(top-h*.085,.022,mat('zip',(.8,.85,.9),.25,.75)); bar(top-h*.125,.012,mat('zip2',(.8,.85,.9),.25,.55)); bar(top-h*.105,.006,mat('line',(.5,.03,.02),.4))
    for x in(-w/2+.008,w/2-.008): mesh('seam',[(cx+x-.006,cy-h/2,.02),(cx+x+.006,cy-h/2,.02),(cx+x+.006,top,.02),(cx+x-.006,top,.02)],[(0,1,2,3)],mat('seam',(.85,.88,.9),.2,.5),False)
    bar(cy-h/2+.008,.016,mat('seam2',(.85,.88,.9),.2,.5),.02)
    if not blood: return
    blood=mat('blood',(.085,.004,.003),.07)
    P=[(cx+x,cy-h/2+.03+max(0,.05+.07*noise.noise(Vector((x*5,.4,0))))*s,.008) for s in(0,1) for x in np.linspace(-w/2+.05,w/2-.05,40)]
    mesh('pool',P,[(i,i+1,41+i,40+i) for i in range(39)],blood,False)
def lay_bag(seed):
    """The bag with its contents lies askew and off-centre."""
    k=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Plane')]
    jumble(seed,k); fit([o for o in k if o.name.startswith(('front','bar','back'))],.89)
def bag_scene(path,rot,size,w,h,tex='wood/wood_table_01',dark=.55,loc=(0,0,.02)):
    def f():
        B.surface(tex,3,dark=dark); B.world((.55,.62,.75),.4)
        B.light('AREA',(-1.6,1.4,2.4),90,.7,(1,.95,.87)); B.light('AREA',(2.2,-1.4,2),35,1.6,(.75,.85,1)); B.light('AREA',(.9,1.9,1.4),30,.5); B.camera((0,-.8,3),(0,0,.1),50)
        k=put(path,rot,size,loc); B.light('AREA',(0,-.3,2.5),25,2.5); bag(k,w,h); lay_bag(n)
    return f
def lathe(prof,m,n=72,z=0,name='rev'):
    V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),h+z) for r,h in prof for i in range(n)]
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    return mesh(name,V,F,m)
def jar_scene(path,rot,size,tex='wood/wood_table_01'):
    def f():
        B.surface(tex,3,dark=.5); B.surface('ston/ston_stena_pod_03',3,wall=True,y=1.4,dark=.5); B.world((.55,.62,.75),.45)
        B.light('AREA',(-2,-.6,2.2),70,.6,(1,.95,.87),(0,0,.6)); B.light('AREA',(1.8,.9,1.2),60,.5,(1,.85,.6),(0,0,.5)); B.light('AREA',(1.4,-2,1),18,1.4,(.75,.85,1),(0,0,.5))
        put(path,rot,size,(0,0,.62-size/2))
        lathe([(0,.012),(.5,.012),(.55,.06),(.56,1.0),(.53,1.1),(.42,1.18),(.42,1.26)],film(.035,.04))
        lathe([(0,.04),(.52,.05),(.537,1.0),(.48,1.04),(0,1.04)],film(.015,.1,(.97,.86,.55)),name='liquid')
        lid=mat('lid',(.16,.13,.09),.38); b=next(n for n in lid.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value=1
        lathe([(.43,1.2),(.47,1.21),(.475,1.37),(.45,1.4),(0,1.41)],lid,name='lid')
        B.camera((0,-5,1.9),(0,0,.71),80)
    return f
S={'bag_boar_leg':bag_scene(D+'zpf/item_boar_leg',(0,0,40),1.35,1.75,1.65)}
a=sys.argv[sys.argv.index('--')+1:]; mask=a[:1]==['mask']; names=a[mask:] or list(S)
for n in names:
    s=B.reset(); s.cycles.transparent_max_bounces=32; S[n]()
    if mask:
        s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
        for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Plane')]: bpy.data.objects.remove(o)
    B.render(f"{WORK}/out/{n}{'_mask' if mask else ''}.png",664,376)
