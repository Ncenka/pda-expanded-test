"""Sample renders of fetch-task items from the models profile 'Claude Test' loads (2026-12-13).
blender.exe --background --python render.py -- [mask] <names>. Overlay of the needed meshes/textures: gd/ (stage.py)."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); sys.path.insert(0,HERE+'/..')
WORK=HERE+'/../../../../reports/pda-items'   # generated: gd/ (stage.py) and out/
import blend_lib as B
import bpy
B.GD=WORK+'/gd/'
def scene(tex,tile=2.6,dark=1.,key=150,cam=(0,-2.3,2.3),at=(0,.02,.12)):
    B.surface(tex,tile,dark=dark); B.world((.55,.62,.75),.35)
    B.light('AREA',(-2.2,1.2,3.2),key,1.2,(1,.95,.87)); B.light('AREA',(2.6,-2,2.2),key*.28,2,(.75,.85,1)); B.camera(cam,at,50)
def put(path,rot,size,loc=(0,0,0),drop=()):
    """B.item, minus the meshes whose texture name contains one of drop (weapon addons)."""
    load=B.load
    def f(p):
        new,ms=load(p); gone=[o for o in ms if any(d in n.image.filepath for s in o.material_slots for n in s.material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image for d in drop)]
        for o in gone: ms.remove(o); new.remove(o); bpy.data.objects.remove(o)
        return new,ms
    B.load=f
    try: return B.item(path,loc,rot,size)
    finally: B.load=load
def fit(objs,fill):
    """Moves the camera (same angle) until the item fills this share of the tighter frame side and sits centred."""
    from bpy_extras.object_utils import world_to_camera_view as W
    sc=bpy.context.scene; c=sc.camera; sc.render.resolution_x,sc.render.resolution_y=664,376
    P=[v.co for o in objs for v in o.data.vertices]
    for _ in range(12):
        bpy.context.view_layer.update(); q=[W(sc,c,p) for p in P]
        x0,x1=min(v.x for v in q),max(v.x for v in q); y0,y1=min(v.y for v in q),max(v.y for v in q); d=sum(v.z for v in q)/len(q)
        M=c.matrix_world.to_3x3(); w=d*c.data.sensor_width/c.data.lens
        c.location+=M.col[0]*((x0+x1)/2-.5)*w+M.col[1]*((y0+y1)/2-.5)*w*376/664
        c.location+=M.col[2]*d*(max(x1-x0,y1-y0)/fill-1)
# Turn of each picture in degrees, + = left (counter-clockwise), - = right. Set by hand so neighbours differ;
# a name not listed gets a seeded one. '...in' = the thing inside its bag, on top of the bag's own turn.
TURN={'legin':-33,'leg':-9,'tailin':-7,'tail':9,'meatin':0,'meat':-7,
'medkit':10,'wpn_ak74':-8,'boar_leg':9,'freedom_patch':-11,'basickit':7,'af_fireball':-10,'patches':-8,
'patches_csky':9,'patches_stalker':-6,'patches_ecolog':11,'patches_bandit':-10,'patches_dolg':7,'patches_monolith':-9,
'patches_army':6,'patches_killer':-11,'patches_isg':10,'patches_greh':-7,'patches_renegade':8,
'bread':40,'itm_sleepbag':34,
'conserva':8,'vodka':-9,'bandage':7,'upgrade':-12,'cleaning':11,'glue':-8,'pda':-12,'rope':10}
def jumble(seed,objs):
    """Turns the things as one about their centre (TURN, else seeded by the name, so masks match)."""
    import random,math
    from mathutils import Matrix,Vector
    r=random.Random('turn'+seed); a=TURN.get(seed,r.uniform(5,12)*r.choice((-1,1))); P=[v.co for o in objs for v in o.data.vertices]
    c=Vector([(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in range(3)])
    M=Matrix.Translation(c)@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation(-c)
    for o in objs: o.data.transform(M); o.data.update()
D='dynamics/'
S={   # scene, item, share of the frame
'medkit':(lambda:scene('tile/tile_white_01',3),lambda:put(D+'devices/dev_aptechka/dev_aptechka_low',(0,0,194),1.5),.82),
'boar_leg':(lambda:scene('wood/wood_table_01',3),lambda:put(D+'zpf/item_boar_leg',(0,0,25),1.6),.82),
'freedom_patch':(lambda:scene('wood/wood_table_01',3,dark=.75,cam=(0,-1.3,2.6),at=(0,0,.05)),lambda:put(D+'tfw_badges/tfw_badge_freedom',(0,0,0),1.25),.86),
'basickit':(lambda:scene('wood/wood_old',3.2),lambda:put(D+'equipments/quest/box_toolkit_1',(0,0,12),1.7,(0,.05,0)),.82),
'af_fireball':(lambda:scene('grnd/grnd_dirt_dust_01',2.6,dark=.55,key=110),lambda:put(D+'artefacts/af_fireball',(0,0,0),1.15),.72),
}
a=sys.argv[sys.argv.index('--')+1:]; mask=a[:1]==['mask']; names=a[mask:] or list(S)
for n in names:
    s=B.reset(); make,obj,fill=S[n]; make(); k=obj(); jumble(n,k); fit(k,fill-.03)
    if mask:
        s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
        for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Plane')]: bpy.data.objects.remove(o)
    os.makedirs(WORK+'/out',exist_ok=True); B.render(f"{WORK}/out/{n}{'_mask' if mask else ''}.png",664,376)
