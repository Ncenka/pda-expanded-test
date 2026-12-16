"""Artefact held in the game's HUD hands (artefact HUD idle pose) and patches in a pile. blender.exe --background --python held.py -- [mask] <names>"""
import sys,os,math
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); exec(open(HERE+'/render.py').read().split('a=sys.argv')[0])
from mathutils import Vector,Matrix
def hands(keep=None,roll=0,adjust=None):
    """Posed hands as frozen meshes. keep 'l' / 'r' = one arm; roll = its turn about the forearm, degrees."""
    new,ms=B.load('anomaly_weapons/hands/wpn_hand_01'); arm=next(o for o in new if o.type=='ARMATURE'); bpy.context.view_layer.objects.active=arm; arm.select_set(True)
    bpy.ops.xray_import.omf(directory=B.GD+'meshes/anomaly_weapons/hud_hands_animation'+os.sep,files=[{'name':'dev_hand_artefact_hud_animation.omf'}],import_motions=True,import_bone_parts=True)
    for o in ms:
        for s in o.material_slots: B.fix_material(s.material)
    a=bpy.data.actions['dev_artefact_idle']; arm.animation_data_create(); arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]; bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
    if adjust: arm.animation_data.action=None; adjust(arm); bpy.context.view_layer.update()
    pos=lambda n:(arm.matrix_world@arm.pose.bones[n].matrix).translation.copy()
    P={n:pos(n) for n in('lead_gun','l_hand','r_hand','l_forearm','r_forearm','bip01_l_finger2','bip01_r_finger2','bip01_r_finger1','bip01_r_finger4','bip01_r_finger22')}
    dg=bpy.context.evaluated_depsgraph_get(); out=[]; rest={}
    for o in ms:
        e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e,depsgraph=dg); me.transform(e.matrix_world)
        n=bpy.data.objects.new('hand',me); bpy.context.collection.objects.link(n); out.append(n); rest[n]=[v.co.x for v in o.data.vertices]
    for o in new: bpy.data.objects.remove(o)
    if keep:
        import bmesh
        for o in out:
            bm=bmesh.new(); bm.from_mesh(o.data); side=-1 if keep=='l' else 1
            bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i,x in enumerate(rest[o]) if x*side<0],context='VERTS'); bm.to_mesh(o.data); bm.free()
            ax=(P[keep+'_hand']-P[keep+'_forearm']).normalized(); c=P[keep+'_hand']
            M=Matrix.Translation(c)@Matrix.Rotation(math.radians(roll),4,ax)@Matrix.Translation(-c); o.data.transform(M)
        P={k:M@v for k,v in P.items()}
    return out,P
exec(open(HERE+'/wear.py').read())
def glow(objs,at,col):
    B.tint(objs,(1,1,1),0,1.15,1.6); B.light('POINT',at,1.2,color=col)
def base(dark,cam,at,lens,tex='grnd/grnd_dirt_dust_01'):
    p=B.surface(tex,1.2,dark=dark); p.location.z=-.55; B.world((.5,.58,.7),.45)
    B.light('AREA',(-.8,-.2,.9),14,.6,(1,.95,.87),at); B.light('AREA',(1,.1,.6),5,.8,(.75,.85,1),at); B.light('AREA',(.2,1.3,.5),8,.4,(.8,.85,1),at); B.camera(cam,at,lens)
def two():
    _,P=hands(); c=Vector((P['lead_gun'].x,P['lead_gun'].y+.015,P['lead_gun'].z)); base(.3,(0,c.y-.42,c.z+.3),(c.x,c.y-.015,c.z-.01),62)
    glow(put(D+'artefacts/af_fireball',(0,0,0),.1,(c.x,c.y,c.z-.05)),c+Vector((0,-.07,.05)),(1,.45,.15))
def one(roll,keep):
    def f():
        _,P=hands(keep,roll); h=P[keep+'_hand']; tip=P['bip01_%s_finger2'%keep]; c=h.lerp(tip,.62)
        base(.3,(c.x,c.y-.4,c.z+.34),(c.x,c.y-.04,c.z),62)
        glow(put(D+'artefacts/af_fireball',(0,0,0),.09,(c.x,c.y,c.z+.0)),c+Vector((0,-.05,.11)),(1,.45,.15))
    return f
def patches(badge='freedom',name='patches'):
    base_=scene('wood/wood_table_01',3,dark=.75,cam=(0,-1.5,2.6),at=(0,0,.05))
    k=[]
    for i,(x,y,r) in enumerate(((-.62,.28,24),(.6,.3,-19),(-.3,-.12,9),(.36,-.16,-8),(.02,.02,2))):
        k+=put(D+'tfw_badges/tfw_badge_'+badge,(0,0,r),1.0,(x,y,i*.045))
    if name=='patches_isg':   # its own model shows the Monolith emblem: the ecologist model on the second atlas has the ISG microscope
        for m in {m.material for o in k for m in o.material_slots}:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image and n.image.filepath.endswith('act_faction_badges_tfw.dds'):
                    n.image=bpy.data.images.load(B.GD+'textures/act/act_faction_badges_tfw_2.dds')
    jumble(name,k); fit(k,.87); age(k,.15,.85,.6,seed=name,dry=.45)
S={'af_two':two,'af_left':one(-90,'l'),'af_right':one(90,'r'),'patches':patches}
# the other factions' piles: item section <faction>_patch -> badge model
from functools import partial
for f,b in {'csky': 'csky', 'stalker': 'defiance', 'ecolog': 'ecolog', 'bandit': 'bandit', 'dolg': 'dolg', 'monolith': 'monolith', 'army': 'military', 'killer': 'merc', 'isg': 'ecolog', 'greh': 'greh', 'renegade': 'renegade'}.items(): S['patches_'+f]=partial(patches,b,'patches_'+f)
a=sys.argv[sys.argv.index('--')+1:]; mask=a[:1]==['mask']; names=a[mask:] or list(S)
for n in names:
    s=B.reset(); S[n]()
    if mask:
        s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
        for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Plane')]: bpy.data.objects.remove(o)
    B.render(f"{WORK}/out/{n}{'_mask' if mask else ''}.png",664,376)
