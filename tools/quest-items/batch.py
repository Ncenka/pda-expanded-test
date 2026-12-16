"""Renders one picture per model of tools/visuals.json (weapons on crates, tables and benches, artefacts on a HUD hand).
blender.exe --background --python batch.py -- [mask] [names]. Names = the first section (sorted) of each model."""
import sys,os,json,collections,random
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); exec(open(HERE+'/held.py').read().split('S={\'af_two\'')[0])
import numpy as np
exec(open(HERE+'/ground.py').read())
exec(open(HERE+'/surfaces.py').read())
exec(open(HERE+'/wear.py').read())
by=collections.defaultdict(list)
for sec,v in sorted(json.load(open(HERE+'/visuals.json')).items()): by[v.replace('\\','/').removesuffix('.ogf')].append(sec)
MODEL={secs[0]:v for v,secs in by.items()}
for i,n in enumerate(sorted(MODEL)):   # neighbours turned opposite ways
    TURN.setdefault(n,(1 if i%2 else -1)*(6+i*5%7))
MODEL['wpn_ak74']='dynamics/weapons/wpn_ak74/wpn_ak74'   # not in visuals.json: another section shows this model
# Bone names per addon, and the addons a weapon has built in (scope/silencer/launcher status 1 in its config).
BONES={'scope':('scope',),'silencer':('silen',),'launcher':('launch','grenade','gl_')}
PERMANENT={'wpn_sv98':('scope',),'wpn_svu':('silencer',),'wpn_vintorez_n1':('silencer',),'wpn_vssk':('silencer',)}
FLATTEN=.6; THUMB=(.05,-.1)   # how far the two thumb bones point below the palm plane
FINGERS=(-.8,.5,.12); PALM_UP=(0,-.2,1)   # hand under an artefact: where the fingers point, where the palm faces
GUN=1.6   # brightness of the weapon textures: near black otherwise
def weapon(n):
    scene('mtl/mtl_floor_plate_01',2,cam=(0,-1.7,2.5),at=(0,0,.05))
    for o in [o for o in bpy.data.objects if o.name.startswith('Plane')]: bpy.data.objects.remove(o)   # scene()'s flat plane
    reach=lambda o:max((v.co-o.data.vertices[0].co).length for v in o.data.vertices); real={}
    hide=[w for part,words in BONES.items() if part not in PERMANENT.get(n,()) for w in words]
    load=B.load
    def bare(p):   # the game hides these bones unless the addon is built in
        import bmesh
        new,ms=load(p)
        for o in ms:
            ids={g.index for g in o.vertex_groups if any(w in g.name.lower() for w in hide)}
            d=o.data.vertices
            gone={v.index for v in d if any(e.group in ids and e.weight>.5 for e in v.groups)}
            bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[bm.verts[i] for i in gone],context='VERTS'); bm.to_mesh(o.data); bm.free()
        ms=[o for o in ms if o.data.vertices]; real.update((o.name,reach(o)*o.matrix_world.median_scale) for o in ms); return new,ms
    B.load=bare
    try: k=put(MODEL[n],(0,90,72),2.25,drop=('wpn_addon',))
    finally: B.load=load
    B.tint(k,(1,1,1),0,GUN); jumble(n,k); big=max(k,key=lambda o:real[o.name])
    lay_on(n,sorted(x for x in MODEL if x.startswith('wpn_')).index(n),k,reach(big)/real[big.name]); fit(k,.89)
    age(k,.3,dust=.3,seed=n)
def open_thumb(arm):
    """Lays the right thumb down beside the palm: standing up, it goes through whatever lies on the hand."""
    b=arm.pose.bones; at=lambda n:b[n].head.copy()
    f=(at('bip01_r_finger2')-at('r_hand')).normalized(); nr=f.cross(at('bip01_r_finger1')-at('bip01_r_finger4')).normalized()
    if (at('bip01_r_finger22')-at('bip01_r_finger2')).dot(nr)<0: nr=-nr
    for name,end,drop in (('r_finger0','r_finger01',THUMB[0]),('r_finger01','r_finger02',THUMB[1])):
        head=at(name); d=(at(end)-head).normalized(); to=(d-nr*d.dot(nr)).normalized()-nr*drop
        M=Matrix.Translation(head)@d.rotation_difference(to.normalized()).to_matrix().to_4x4()@Matrix.Translation(-head)
        b[name].matrix=M@b[name].matrix; bpy.context.view_layer.update()
    for i in '1234':   # fingers: flatter, so wide things do not rest on the tips alone
        for name,end in ((f'bip01_r_finger{i}',f'bip01_r_finger{i}1'),(f'bip01_r_finger{i}1',f'bip01_r_finger{i}2')):
            head=at(name); d=(at(end)-head).normalized(); to=(d-nr*d.dot(nr)*FLATTEN).normalized()
            M=Matrix.Translation(head)@d.rotation_difference(to).to_matrix().to_4x4()@Matrix.Translation(-head)
            b[name].matrix=M@b[name].matrix; bpy.context.view_layer.update()
def palm_hand():
    """The right arm of the artefact HUD pose, turned palm up with the forearm coming from the bottom right.
    Returns the point in the middle of the palm."""
    out,P=hands('r',adjust=open_thumb)
    w=P['r_hand']; f=(P['bip01_r_finger2']-w).normalized(); nr=f.cross(P['bip01_r_finger1']-P['bip01_r_finger4']).normalized()
    if (P['bip01_r_finger22']-P['bip01_r_finger2']).dot(nr)<0: nr=-nr      # fingers curl towards the palm side
    def frame(a,b):
        a=a.normalized(); b=(b-a*b.dot(a)).normalized(); return Matrix((a,b,a.cross(b))).transposed()
    R=(frame(Vector(FINGERS),Vector(PALM_UP))@frame(f,nr).transposed()).to_4x4()
    c=w.lerp(P['bip01_r_finger2'],.85)+nr*.018
    for o in out: o.data.transform(Matrix.Translation(c)@R@Matrix.Translation(-c)); o.data.update()
    return c
FLIP={'af_pin':(180,0,0)}
SIZE={'af_empty':.1,'af_full_empty':.1}
def lift(item,hand):
    """Raises the item until no part of it is inside the hand (both ways, so big faces count too)."""
    from mathutils.bvhtree import BVHTree
    def tree(objs):
        V=[]; F=[]
        for o in objs:
            F+=[[i+len(V) for i in p.vertices] for p in o.data.polygons]; V+=[o.matrix_world@v.co for v in o.data.vertices]
        return V,BVHTree.FromPolygons(V,F)
    HV,H=tree(hand); IV,I=tree(item); up=Vector((0,0,1)); d=0
    for v in IV:
        hit=H.ray_cast(Vector((v.x,v.y,2)),-up)[0]
        if hit: d=max(d,hit.z-v.z)
    for v in HV:
        hit=I.ray_cast(Vector((v.x,v.y,-2)),up)[0]
        if hit: d=max(d,v.z-hit.z)
    for o in item: o.data.transform(Matrix.Translation((0,0,d+.001))); o.data.update()
    print('LIFT',round(d,3))
# meshes the game draws as haze, light rays or glow sprites: opaque they are red-green blobs, black fans and black shells
EFFECTS=('anim_dist','pfx_','artifact_glow','fire_light')
ADDITIVE=('artifact_lighting','anim_lightning')   # bright veins on black: only the light is seen
def smooth(o):
    """Rounds a low-polygon mesh (subdivision), keeping edges sharper than 50 degrees."""
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    crease=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        sharp=len(e.link_faces)!=2 or e.calc_face_angle(0)>math.radians(50)
        e[crease]=1. if sharp else 0.; e.smooth=not sharp
    for p in bm.faces: p.smooth=True
    bm.to_mesh(o.data); bm.free()
    m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=2 if len(o.data.vertices)<3000 else 1
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),depsgraph=bpy.context.evaluated_depsgraph_get())
    o.modifiers.clear(); o.data=me
def refine(objs):
    """Upscaled textures (upscale_af.py), additive veins as light, smooth surfaces."""
    for m in {s.material for o in objs for s in o.material_slots}:
        N=m.node_tree.nodes; L=m.node_tree.links
        t=next((x for x in N if x.type=='TEX_IMAGE' and x.image and x.image.colorspace_settings.name!='Non-Color'),None)
        if not t: continue
        name=os.path.splitext(os.path.basename(t.image.filepath))[0]; hd=B.GD+'textures_hd/'+name+'.png'
        if os.path.exists(hd): t.image=bpy.data.images.load(hd,check_existing=True)
        t.interpolation='Cubic'
        if name.endswith(ADDITIVE):
            out=next(x for x in N if x.type=='OUTPUT_MATERIAL'); e=N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value=2.5
            g=N.new('ShaderNodeRGBToBW'); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; x=N.new('ShaderNodeMixShader'); tr=N.new('ShaderNodeBsdfTransparent')
            L.new(t.outputs['Color'],e.inputs['Color']); L.new(t.outputs['Color'],g.inputs[0]); L.new(g.outputs[0],k.inputs[0]); L.new(t.outputs['Alpha'],k.inputs[1])
            L.new(k.outputs[0],x.inputs[0]); L.new(tr.outputs[0],x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],out.inputs['Surface'])
    for o in objs: smooth(o)
def artefact(n):
    c=palm_hand()
    base(.38,(c.x,c.y-.56,c.z+.23),(c.x+.012,c.y,c.z+.052),62)
    for o in [o for o in bpy.data.objects if o.name.startswith('Plane')]: bpy.data.objects.remove(o)   # base()'s flat plane
    ground(n,sorted(x for x in MODEL if x.startswith('af_')).index(n),c); focus(c)
    hand=[o for o in bpy.context.scene.objects if o.name.startswith('hand')]
    k=put(MODEL[n],FLIP.get(n,(0,0,0)),SIZE.get(n,.125),(c.x,c.y,c.z-.004),drop=EFFECTS); refine(k); jumble(n,k); lift(k,hand)
    px=[]
    for m in {s.material for o in k for s in o.material_slots}:
        t=next((x for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image),None)
        if t:
            if len(t.image.pixels): px.append(np.array(t.image.pixels[:],np.float32).reshape(-1,4)[::97,:3].mean(0))
    col=sum(px)/len(px) if px else (1,.9,.8); col=tuple(float(x/max(col)) for x in col)
    B.tint(k,(1,1,1),0,1.0,.3); B.light('POINT',c+Vector((0,-.09,.02)),.5,color=col)
# 'item' = mask of the artefact without the hand (build_sheet.py's glow)
a=sys.argv[sys.argv.index('--')+1:]; item=a[:1]==['item']; mask=item or a[:1]==['mask']; names=a[mask:] or sorted(MODEL)
if item: names=[n for n in names if n.startswith('af_')]
for n in names:
    out=f"{WORK}/out/{n}{'_item' if item else '_mask' if mask else ''}.png"
    try:
        s=B.reset(); (weapon if n.startswith('wpn_') else artefact)(n)
        if mask:
            s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
            for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Plane') or item and o.name.startswith('hand')]: bpy.data.objects.remove(o)
        os.makedirs(WORK+'/out',exist_ok=True); B.render(out,664,376); print('DONE',n)
    except Exception as e:
        import traceback; traceback.print_exc(); print('FAILED',n,e)
