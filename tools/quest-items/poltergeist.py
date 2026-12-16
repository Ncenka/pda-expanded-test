"""The poltergeist's hunt picture: it cannot be seen in game, so no body (Expand, 2026-12-15). A dark room, a knot of
branching lightning and the things it has lifted; the composition follows Expand's reference (art/poltergeist.png), drawn anew.
blender.exe --background --python poltergeist.py. Writes reports/pda-items/mut/cut/poltergeist_room.png."""
import sys,os,math,random
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); sys.path.insert(0,HERE+'/..')
import blend_lib as B
import bpy
from mathutils import Vector,Matrix,Euler
s=B.reset(); r=random.Random(11)
B.surface('wood/wood_old',1.6,dark=.35)
B.surface('briks/briks_br1',2.2,wall=True,y=2.6,dark=.45)
def flat(name,col,rough=.8,emit=0.):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    return m
def box(at,size,m,rot=(0,0,0),bevel=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=at); o=bpy.context.object; o.scale=size; o.rotation_euler=[math.radians(a) for a in rot]
    o.data.materials.append(m); k=o.modifiers.new('b','BEVEL'); k.width=bevel; return o
def textured(tex):
    m=flat(tex,(.5,.5,.5)); N=m.node_tree.nodes; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(B.GD+'textures/'+tex+'.dds',check_existing=True)
    m.node_tree.links.new(t.outputs[0],next(n for n in N if n.type=='BSDF_PRINCIPLED').inputs['Base Color']); return m
wood=textured('wood/wood_old'); frame=flat('frame',(.03,.024,.018)); night=flat('night',(.09,.13,.3),1,.7)
# a broken window on the left, a doorway on the right
box((-2.3,2.56,1.35),(.95,.04,1.05),night)
for x,w,h,z in ((-2.8,.09,1.2,1.35),(-1.8,.09,1.2,1.35),(-2.3,.05,1.1,1.35),(-2.3,1.1,.09,1.9),(-2.3,1.1,.09,.8),(-2.3,1.0,.05,1.4)):
    box((x,2.5,z),(w,.07,h),frame)
box((2.35,2.56,1.05),(1.0,.03,2.1),flat('void',(.002,.002,.004),1))
for x,w,h,z in ((1.8,.12,2.2,1.1),(2.9,.12,2.2,1.1),(2.35,1.22,.12,2.16)): box((x,2.5,z),(w,.09,h),frame)
# things it has lifted: crates, planks, a chair's parts
def crate(at,k,rot):
    M=Matrix.LocRotScale(Vector(at),Euler([math.radians(a) for a in rot]),Vector((k,k,k)))
    parts=[box((0,0,0),(.92,.92,.92),wood)]
    for a in (-.47,.47):
        for b in (-.42,.42):
            parts+=[box((a,0,b),(.05,1,.14),wood),box((0,a,b),(1,.05,.14),wood),box((b,0,a),(.14,1,.05),wood)]
    for o in parts: o.matrix_world=M@Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)
crate((-1.55,.5,.62),.42,(24,-18,33)); crate((1.6,.2,1.55),.3,(-30,22,-41)); crate((2.0,1.4,.23),.45,(0,0,28))
for at,ln,rot in (((-1.9,.9,1.75),.9,(10,62,20)),((1.15,-.2,.45),.75,(35,-28,-30)),((-.75,-.5,.2),.6,(8,16,48)),((.9,1.2,1.95),.7,(-20,75,5)),((-.2,1.5,.12),1.1,(0,4,-15))):
    box(at,(ln,.12,.045),wood,rot)
for _ in range(60):                                                       # splinters caught in the pull
    a=r.uniform(0,6.283); d=r.uniform(.55,2.1); at=(math.cos(a)*d,r.uniform(-.5,1.2),max(.03,.95+math.sin(a)*d*.55))
    box(at,(r.uniform(.03,.13),r.uniform(.012,.03),r.uniform(.008,.02)),wood,(r.uniform(0,180),r.uniform(0,180),r.uniform(0,180)),.002)
# lightning: jagged paths made by halving, each bolt throwing thinner forks
CORE=Vector((.12,.35,1.08))
hot=flat('hot',(.55,.55,1),1,6); mid_=flat('mid',(.25,.25,.9),1,3.5); dim=flat('dim',(.14,.13,.65),1,2.2)
def path(a,b,rough,steps):
    P=[a,b]
    for _ in range(steps):
        Q=[P[0]]
        for p,q in zip(P,P[1:]):
            d=(q-p).length; m=(p+q)/2+Vector((r.gauss(0,1),r.gauss(0,.6),r.gauss(0,1)))*d*rough
            Q+=[m,q]
        P=Q
    return P
def stroke(P,width,m):
    c=bpy.data.curves.new('l','CURVE'); c.dimensions='3D'; c.bevel_depth=width; c.bevel_resolution=1
    sp=c.splines.new('POLY'); sp.points.add(len(P)-1)
    for i,(pt,p) in enumerate(zip(sp.points,P)): pt.co=(*p,1); pt.radius=1-.85*i/(len(P)-1)
    o=bpy.data.objects.new('l',c); bpy.context.collection.objects.link(o); c.materials.append(m)
def bolt(a,b,width,m,depth):
    P=path(a,b,.17,6); stroke(P,width,m)
    if depth:
        for _ in range(r.randint(4,7)):
            i=r.randrange(len(P)//6,len(P)-4); p=P[i]
            out_=(p-a).normalized()+Vector((r.uniform(-1,1),r.uniform(-.4,.4),r.uniform(-1,1)))*.9
            bolt(p,p+out_.normalized()*(b-a).length*r.uniform(.2,.45),width*.5,dim if depth==1 else mid_,depth-1)
for i in range(15):
    a=2*math.pi*i/15+r.uniform(-.2,.2); L=r.uniform(.6,1.25)
    bolt(CORE,CORE+Vector((math.cos(a)*L*1.25,r.uniform(-.5,.4),math.sin(a)*L*.75)),.0075,hot if i%3==0 else mid_,2)
for i in range(70):                                                       # the dense knot in the middle
    p=CORE+Vector((r.gauss(0,.14),r.gauss(0,.1),r.gauss(0,.11)))
    stroke(path(p,p+Vector((r.uniform(-.3,.3),r.uniform(-.2,.2),r.uniform(-.3,.3))),.25,4),.0028,hot if i%4==0 else mid_)
for at,e,size in ((CORE,55,.25),(CORE+Vector((-.8,-.2,.2)),18,.3),(CORE+Vector((.85,-.1,-.2)),18,.3)):
    B.light('POINT',at,e,size,(.45,.48,1))
B.light('AREA',(-2.3,2.3,1.6),22,1.0,(.35,.5,1),(-1,0,0)); B.world((.12,.14,.25),.35)
B.camera((0,-4.3,1.45),(0,.4,1.02),45)
B.render(HERE+'/../../../../reports/pda-items/mut/cut/poltergeist_room.png',664,376)
