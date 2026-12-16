"""Live mutants for hunt quests in their habitat, all at one world scale (big ones run out of the frame).
Run mutant_stage.py first. blender.exe --background --python mutants.py -- [mask] <names>"""
import sys,os,math,random
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); exec(open(HERE+'/render.py').read().split('S={')[0])
from mathutils import Matrix,Vector
FRAME=3.2   # metres across the picture at the mutant; the same for every species
LFO='lfo/lfo_trees/'
def mat(tex=None,color=(.1,.1,.1),val=1.,alpha=False,rough=.9):
    m=bpy.data.materials.new('v'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.15; b.inputs['Base Color'].default_value=(*color,1)
    if tex:
        t=N.new('ShaderNodeTexImage'); t.extension='CLIP' if alpha else 'REPEAT'; t.image=bpy.data.images.load(B.GD+'textures/'+tex+'.dds',check_existing=True)
        h=N.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; L.new(t.outputs['Color'],h.inputs['Color']); L.new(h.outputs[0],b.inputs['Base Color'])
        if alpha: L.new(t.outputs['Alpha'],b.inputs['Alpha'])
    return m
def mesh(verts,faces,m,uv=None):
    me=bpy.data.meshes.new('h'); me.from_pydata(verts,[],faces); me.materials.append(m)
    if uv:
        l=me.uv_layers.new()
        for i,d in enumerate(l.data): d.uv=uv[i%len(uv)]
    o=bpy.data.objects.new('h',me); bpy.context.collection.objects.link(o); return o
QUAD=[(0,0),(1,0),(1,1),(0,1)]
def card(m,loc,size,turn=0,flat=False):
    x,y,z=loc; a=math.radians(turn); dx,dy=math.cos(a)*size/2,math.sin(a)*size/2
    if flat:
        e,f=Vector((dx,dy,0)),Vector((-dy,dx,0)); c=Vector(loc)
        return mesh([c-e-f,c+e-f,c+e+f,c-e+f],[(0,1,2,3)],m,QUAD)
    return mesh([(x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx,y+dy,z+size),(x-dx,y-dy,z+size)],[(0,1,2,3)],m,QUAD)
def pool(m,loc,r,seed):
    """Irregular water patch."""
    q=random.Random(seed); n=28; x,y,z=loc
    k=[r*q.uniform(.75,1.15) for _ in range(n)]
    mesh([(x+k[i]*math.cos(2*math.pi*i/n),y+.7*k[i]*math.sin(2*math.pi*i/n),z) for i in range(n)],[tuple(range(n))],m)
def plant(tex,loc,size,val=1.7,n=3):
    """Crossed foliage cards, so the plant has volume."""
    m=mat(LFO+tex,val=val,alpha=True); r=random.Random(str(loc))
    for i in range(n): card(m,loc,size*r.uniform(.85,1.1),i*180/n+r.uniform(-25,25))
def trunk(tex,x,y,r=.14,h=7,val=1.6):
    n=14; v=[(x+r*(1-.3*j)*math.cos(2*math.pi*i/n),y+r*(1-.3*j)*math.sin(2*math.pi*i/n),h*j) for j in (0,1) for i in range(n+1)]
    f=[(i,i+1,n+2+i,n+1+i) for i in range(n)]
    o=mesh(v,f,mat(LFO+tex,val=val))
    l=o.data.uv_layers.new()
    for p in o.data.polygons:
        for k in p.loop_indices:
            vi=o.data.loops[k].vertex_index; l.data[k].uv=(vi%(n+1)/n*2,vi//(n+1)*h/1.5)
def grass(seed,count,area,height,color,keep=.55):
    """Own blade tufts: area = (x0,x1,y0,y1); within keep metres of the middle they stay very low."""
    r=random.Random(seed); ms=[mat(color=tuple(c*f for c in color),rough=1) for f in (.7,1,1.35)]; V=[[],[],[]]; F=[[],[],[]]
    for _ in range(count):
        x,y=r.uniform(*area[:2]),r.uniform(*area[2:]); i=r.randrange(3); near=math.hypot(x,y)<keep
        for _ in range(9):
            h=height*r.uniform(.35,1)*(.3 if near else 1); a=r.uniform(0,6.28); w=.008; bx,by=x+r.uniform(-.05,.05),y+r.uniform(-.05,.05)
            k=len(V[i]); V[i]+=[(bx-w,by,0),(bx+w,by,0),(bx+math.cos(a)*h*.45,by+math.sin(a)*h*.45,h)]; F[i].append((k,k+1,k+2))
    for i in range(3): mesh(V[i],F[i],ms[i])
def treeline(seed,texs,y,n=34,size=(3,5),val=1.1,width=14):
    r=random.Random(seed)
    for i in range(n):
        plant(r.choice(texs),(-width/2+width*i/n+r.uniform(-.3,.3),y+r.uniform(0,3),-.2),r.uniform(*size),val,2)
def sky(c,s): B.world(c,s)
def sun(energy,color,at=(-3,-2.5,4),rim=(2.5,2.5,2.5)):
    B.light('AREA',at,energy,1.2,color); B.light('AREA',rim,energy*.6,1.5,(.7,.82,1)); B.light('AREA',(1.5,-3.5,1.2),energy*.18,2,(.9,.92,1))
def forest():
    B.surface('grnd/grnd_leaves',2.2); sky((.5,.58,.66),.7); sun(190,(1,.92,.78))
    trunk('bark/trees_atp_pine_bark',-1.75,1.6,.17); trunk('bark/trees_atp_pine_bark',1.9,2.8,.15); trunk('bark/trees_atp_birch_bark',.9,4.5,.09,val=3)
    grass('forest',420,(-4,4,-1.2,6),.22,(.09,.11,.035))
    for x,y,z in ((-1.9,.9,0),(1.8,1.3,0),(-.7,3.3,0),(2.9,3.8,0),(-3,3,0)): plant('bushes/trees_bushes_00',(x,y,z-.1),1.2)
    treeline('f',['pine/trees_atp_pine','spruce/trees_atp_spruce'],6.5)
def village():
    B.surface('grnd/grnd_dry_gr_01',2.6); sky((.62,.66,.72),.85); sun(180,(1,.93,.82))
    for x,rot,f in ((-1.7,6,1),(.45,-3,3),(2.6,8,1)): put(f'dynamics/fence/wood_fence_{f}',(0,0,rot),2.1,(x,1.7,0))
    grass('village',480,(-4,4,-1.2,6),.2,(.2,.15,.06))
    for x,y in ((-1.8,.8),(2.0,2.3),(-2.8,3.5),(.6,3.2)): plant('bushes/trees_bushes_dead',(x,y,-.05),1.1,2)
    treeline('v',['birch/trees_atp_birch','bushes/trees_bushes_02'],6,size=(2,3.6))
def lab():
    B.surface('grnd/grnd_concrete_01',2.2,dark=.55); B.surface('grnd/grnd_concrete_01',2.4,wall=True,dark=.5,y=2.2); sky((.25,.3,.28),.25)
    B.light('AREA',(-1.6,-1,2.4),110,.7,(1,.85,.55)); B.light('AREA',(2,1.4,1.8),80,.6,(.45,1,.65)); B.light('AREA',(.5,-3,1.2),22,2,(.7,.8,1))
    for z,d in ((1.15,.26),(1.5,.14)):
        bpy.ops.mesh.primitive_cylinder_add(radius=d/2,depth=12,location=(0,2.2-d/2,z),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(mat('grnd/grnd_shlak_01',val=.9,rough=.5))
    r=random.Random(5)
    for _ in range(160):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r.uniform(.012,.05),location=(r.uniform(-2.2,2.2),r.uniform(-.9,2),.01)); bpy.context.object.data.materials.append(mat(color=(.035,.033,.03)))
def swamp():
    B.surface('grnd/grnd_dirt_dark',2.4,dark=.8); sky((.34,.44,.38),.6); sun(150,(.85,.95,.8))
    water=mat(color=(.012,.022,.012),rough=.06); water.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.6
    for c,s in (((-1.9,1.2,.015),1.9),((1.9,.3,.012),1.7),((1.1,3,.018),2.8),((-2.3,3.5,.01),2.4)):
        pool(water,c,s*.55,s)
        card(mat('lfo/lfo_details/plants/water_leaves_full',val=2,alpha=True),(c[0],c[1],c[2]+.006),s*.8,len(str(c))*17,True)
    grass('reed',90,(-3.4,-1,.3,5),.95,(.16,.14,.05)); grass('reed2',90,(1,3.4,.6,5),.9,(.14,.13,.05)); grass('moss',300,(-3,3,-1.2,5),.14,(.07,.1,.03))
    trunk('bark/trees_bark_a_01',-1.45,2.1,.1,3); plant('bushes/trees_bushes_vetka_dead',(1.7,2.4,0),2.2,1.8)
    treeline('s',['willow/trees_atp_willow_00','pine/trees_atp_pine_dead','bushes/trees_bushes_dead'],6,size=(2.2,4.2))
def redforest():
    B.surface('grnd/grnd_dirt_dust_01',3,dark=.75); sky((.62,.5,.42),.75); sun(260,(1,.82,.62))
    grass('red',300,(-4,4,-1.2,6),.2,(.22,.09,.03),.9)
    trunk('bark/trees_atp_pine_bark',-2.1,2.4,.16); plant('bushes/trees_bushes_dead',(1.9,1.7,-.05),1.2,2)
    treeline('r',['pine/trees_atp_pine_dead','bushes/trees_bushes_dead'],7,size=(2.6,4.5))
def ruin():
    B.surface('grnd/grnd_shlak_01',2,dark=.9); B.surface('ston/ston_stena_pod_09',2,wall=True,dark=1.1,y=1.3); sky((.55,.6,.7),.8); sun(230,(1,.92,.8))
    B.light('AREA',(.8,-1.2,1.1),45,.8,(1,.9,.75))
    r=random.Random(9)
    for _ in range(70):
        bpy.ops.mesh.primitive_cube_add(size=r.uniform(.03,.11),location=(r.uniform(-1.8,1.8),r.uniform(-.3,1.25),.02),rotation=(r.random(),r.random(),r.random()*3)); bpy.context.object.data.materials.append(mat('grnd/grnd_concrete_01',val=.7))
    grass('ruin',90,(-2,2,.1,1.2),.16,(.17,.14,.06),.4)
# model, animations file, motion, frame 0..1, turn of the model in degrees, habitat
M={'boar':('mutant_boar/mutant_boar','mutant_boar_animation','agressiv_idle',.3,215,forest),
'dog':('dog/dog','dog_animation','stand_threaten_0',.5,220,village),
'snork':('snork/snork','snork_animation','stand_idle_0',.5,155,lab),
'bloodsucker':('krovosos/krovosos','krovosos_animation','stand_threaten_0',.4,195,swamp),
'gigant':('psevdogigant/psevdogigant_big','psevdogigant_animation','stand_idle_0',.3,205,redforest),
'tushkano':('tushkano/tushkano','tushkano_animation','stand_idle_0',.5,215,ruin)}
# the pseudogiant's model is smaller than it reads in game; grown so it runs out of the frame
SCALE={'gigant':1.7}
a=sys.argv[sys.argv.index('--')+1:]; mask=a[:1]==['mask']; names=a[mask:] or list(M)
for n in names:
    s=B.reset(); model,omf,motion,frame,turn,habitat=M[n]; s.cycles.transparent_max_bounces=48
    habitat()
    k=B.figure(model,[(motion,frame,(0,0,0))],omf,turn,'monsters')[0]
    P=[v.co for o in k for v in o.data.vertices]; lo=Vector(map(min,zip(*P))); hi=Vector(map(max,zip(*P)))
    for o in k: o.data.transform(Matrix.Translation(-Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z)))); o.data.update()
    for o in k: o.data.transform(Matrix.Scale(SCALE.get(n,1),4))
    print('SIZE',n,[round(v*SCALE.get(n,1),2) for v in hi-lo])
    lens=50; d=FRAME*lens/36; aim=FRAME*376/664/2-.12
    B.camera((0,-d,aim+1.0),(0,0,aim),lens)
    if mask:
        s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
        for o in [o for o in bpy.data.objects if o.type=='MESH' and o not in k]: bpy.data.objects.remove(o)
    B.render(f"{WORK}/out/m_{n}{'_mask' if mask else ''}.png",664,376)
