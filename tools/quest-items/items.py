"""Pictures of the other quest items (tools/item_visuals.json), one per model: mutant parts in a zip bag (the eye in a jar),
hides as pelts (pelts.py), everything else on a set (sets.py).
blender.exe --background --python items.py -- [mask] [names]
Names = the first section (sorted) of each model. First: python stage_batch.py <profile> item_visuals.json; python upscale_af.py"""
import sys,os,json,collections,random,math,bmesh
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
exec(open(HERE+'/parts.py').read().split("B.GD=WORK+'/gd/'\nLEG=")[0])
exec(open(HERE+'/ground.py').read())
exec(open(HERE+'/surfaces.py').read())
exec(open(HERE+'/sets.py').read())
exec(open(HERE+'/pelts.py').read())
exec(open(HERE+'/remade.py').read())
exec(open(HERE+'/kits.py').read())
exec(open(HERE+'/torch.py').read())
exec(open(HERE+'/wear.py').read())
exec(open(HERE+'/fixes.py').read())
exec(open(HERE+'/review.py').read())
exec(open(HERE+'/models.py').read())
REMADE.update({f.__name__:f for f in (hand_watch,device_torch_nv_1,device_torch_nv_2,rioc_sid_item_1,rioc_sid_item_2,rioc_duty_item,rioc_ecolog_item)})
def sharpen(objs):
    """The 4x Real-ESRGAN copies of the textures (upscale_af.py). No subdivision: it melts cases and boxes."""
    for m in {s.material for o in objs for s in o.material_slots}:
        for t in m.node_tree.nodes:
            if t.type=='TEX_IMAGE' and t.image and t.image.colorspace_settings.name!='Non-Color':
                hd=B.GD+'textures_hd/'+os.path.splitext(os.path.basename(t.image.filepath))[0]+'.png'
                if os.path.exists(hd): t.image=bpy.data.images.load(hd,check_existing=True)
                t.interpolation='Cubic'
B.GD=WORK+'/gd/'
by=collections.defaultdict(list)
for sec,v in sorted(json.load(open(HERE+'/item_visuals.json')).items()): by[v].append(sec)
MODEL={secs[0]:v for v,secs in by.items()}
# Bottles, cans and the canteen stand, seen from a low camera (Expand, 2026-12-15); the rest lies. (x, y, z) turns in degrees.
STAND={'beer':12,'bottle_metal':-18,'drug_booster':16,'energy_drink':-14,'water_drink':10,'mineral_water':-12,'tea':18,'vodka2':-16,
    'solvent':-20,'vodka_quality':14}
ROT={n:(-90,0,a) for n,a in (('gun_oil',-52),('gun_oil_ru',55),('glue_a',-60),('glue_e',52),('tobacco',-30),('hand_rolling_tobacco',28),
    ('batteries_dead',62))}
ROT.update({n:(0,0,a) for n,a in STAND.items()})
ROT.update({'hand_watch':(0,0,-35),'device_torch_nv_1':(0,0,-32),'device_torch_nv_2':(0,0,28),'medkit_army':(0,0,180),'medkit_scientic':(0,0,180),'mirror':(-90,0,35),
    'ball_hammer':(0,0,180),'device_flashlight':(0,0,180),'welding_goggles':(0,0,180)})
# long thin things: laid across the picture (degrees from level) and filling more of it, or they are too small to read
ACROSS={'guitar_a':22,'o_cleaning':18,'cleaning_kit_p':24,'cleaning_kit_s':-22,'ramrod_tool':20,'fieldcooker':-12,'morphine':28,'salicidic_acid':28}
def across(k,deg):
    P=np.array([v.co[:2] for o in k for v in o.data.vertices]); w,V=np.linalg.eigh(np.cov((P-P.mean(0)).T)); x=V[:,1]
    a=math.radians(deg)-math.atan2(x[1],x[0]); a=(a+math.pi/2)%math.pi-math.pi/2
    for o in k: o.data.transform(Matrix.Rotation(a,4,'Z')); o.data.update()
TURN.update({'rioc_sid_item_1':24,'rioc_sid_item_2':-7,'rioc_duty_item':52,'rioc_ecolog_item':-17})
LOW={'rioc_sid_item_1':33,'rioc_sid_item_2':27,'rioc_duty_item':52,'rioc_ecolog_item':24}   # camera height in degrees
# share of the frame the item fills where it differs from its kind (Expand: these larger, those smaller)
FILL={'rioc_sid_item_1':.88,'rioc_sid_item_2':.84,'rioc_duty_item':.9,'rioc_ecolog_item':.95,'hand_watch':.95,'device_torch_nv_1':.92,'guitar_a':.88,'tea':.97,'mineral_water':.97,'antibio_chlor':.6,'antirad':.62,'cigar':.63,'drug_antidot':.6,'jar':.62,'joint':.62}
SIZE={'mutant_part_lurker_tail':1.9,'mutant_part_fracture_hand':1.9,'mutant_part_cat_claw':1.0}   # in the bag; default 1.45
# which sets suit which things; neighbours cycle through them
SETS={'medicine':('table','tiles','cabinet','canvas','greentile','steel','redtiles','oldwood'),
    'food':('table','crate','meadow','canvas','pallet','forest','parquet','concrete','oldwood'),
    'work':('bench','steel','crate','rust','pallet','gravel','asphalt','oldwood'),
    'device':('table','cabinet','canvas','bench','cracked','concrete','parquet','forest'),
    'junk':('pallet','concrete','forest','cracked','gravel','parquet','asphalt','meadow'),
    'upgrade':('bench','steel','crate','rust','canvas','cabinet'),
    'hide':('pallet','bench','oldwood','crate','parquet','table'),
    'part':('crate','table','steel','cabinet','concrete','bench','tiles','pallet','oldwood','rust')}
def group(n):
    v=MODEL[n]
    if n.startswith('mutant_part_'): return 'part'
    if n.startswith('hide_'): return 'hide'
    if n.startswith('rioc_'): return 'device'
    if n=='antibio_chlor' or n=='drug_sleepingpills': return 'medicine'
    if 'upgr' in v: return 'upgrade'
    if 'medical' in v or 'glucose' in v or 'antirad' in v or 'aptechka' in v or 'cocaine' in v: return 'medicine'
    if 'repair' in v or 'misc' in v or 'workshop' in v or n.startswith('itm_'): return 'work'
    if 'detector' in v or 'dosimeter' in v or 'torch' in v or 'dev_pda' in v or 'merger' in v: return 'device'
    if '/trade/' in v.replace('\\','/') or 'rukzak' in v: return 'junk'
    return 'food'
INDOOR={'meadow':'canvas','forest':'oldwood','gravel':'crate','cracked':'bench','asphalt':'parquet','concrete':'table'}
SET={'rioc_sid_item_1':'table','rioc_sid_item_2':'crate','rioc_duty_item':'bench','rioc_ecolog_item':'cabinet','guitar_a':'oldwood','harmonica_a':'bench','hand_watch':'table','device_torch_nv_1':'bench','device_torch_nv_2':'darkwood','cooking':'table','fieldcooker':'bench','antibio_chlor':'table','mirror':'darkwood','marijuana':'bench'}
EXTRA['darkwood']=PROPS['darkwood']=_slab('wood/wood_old',.6,.32)
def place(n):
    """(set name, position within its group): set by group, in turn."""
    if n=='o_cleaning': return 'oldwood',3
    g=group(n); same=sorted(x for x in MODEL if group(x)==g); i=same.index(n)
    s=SETS[g][i%len(SETS[g])]
    return SET.get(n,INDOOR.get(s,s)),sorted(MODEL).index(n)
def bounds(k):
    P=[v.co for o in k for v in o.data.vertices]; return Vector(map(min,zip(*P))),Vector(map(max,zip(*P)))
def sized(n,rot,size):
    """The model (ours if remade) at this longest side; returns it and the units per metre that follow from its real size."""
    if n in REMADE:
        k=REMADE[n](); a,b=bounds(k); R=Matrix.Rotation(math.radians(rot[2]),4,'Z')
        for o in k: o.data.transform(R@Matrix.Translation(-(a+b)/2))
        real={'sewing_kit_h':.22,'vodka_quality':.24,'bread':.3,'itm_sleepbag':.55,'cards':.2,'duct_tape':.13,'steel_wool':.14,'morphine':.16,'cooking':.34,'cleaning_kit_p':.34,'cleaning_kit_s':.34,'ramrod_tool':.34,'o_cleaning':.34,'cleaning_kit_r7':.3,'guitar_a':1.0,'harmonica_a':.11,'hand_watch':.2,'device_torch_nv_1':.22,'device_torch_nv_2':.22,'rioc_sid_item_1':.5,'rioc_sid_item_2':.5,'rioc_duty_item':.15,'rioc_ecolog_item':.45}.get(n,.12)
        a,b=bounds(k); s=size/max(b-a)
        for o in k: o.data.transform(Matrix.Scale(s,4)); o.data.update()
        a,b=bounds(k)
        for o in k: o.data.transform(Matrix.Translation((0,0,-a.z)))
        return k,size/real
    k=put(MODEL[n],rot,None)
    a,b=bounds(k); real=max(b-a)
    for o in k: o.data.transform(Matrix.Scale(size/real,4)); o.data.update()
    return k,size/min(.6,max(.07,real))
def smooth(k,angle=40):
    """For models too coarse to show: hard edges stay, everything else is rounded."""
    for o in k:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
        lay=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
        for e in bm.edges: e[lay]=1. if len(e.link_faces)!=2 else .65 if e.calc_face_angle(0)>math.radians(angle) else 0.
        bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(75))
        for p in o.data.polygons: p.use_smooth=True
        m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=3
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for o in k:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); o.modifiers.clear(); o.data=me
def plain(n):
    kind,i=place(n); k,u=sized(n,ROT.get(n,(0,0,0)),1.5)
    if n not in REMADE: sharpen(k); B.tint(k,(1,1,1),0,1.35)
    if n=='harmonica_a': harmonica_skin(k)
    if n=='device_flashlight': torch(k,u)
    if n.startswith('upgr_o_'): smooth(k)
    if n in ('jgut','gun_oil_ru','gun_oil_ru_d'): smooth(k,62)
    if n=='beer': glass(k)
    if n=='sausage': casing(k)
    if n=='grease': calm(k,.6,(.018,.016,.014),.7)
    if n=='batteries_dead': k=inscription(k,'battery_label.png')
    if n in SCREENS: k=screen(k,*SCREENS[n])
    if n in ACROSS: across(k,ACROSS[n])
    else: jumble(n,k)
    a,b=bounds(k)
    for o in k: o.data.transform(Matrix.Translation((-(a.x+b.x)/2,-(a.y+b.y)/2,-a.z))); o.data.update()
    a,b=bounds(k); mid=(a+b)/2
    if n in WEAR or n.startswith('upgr_'): age(k,WEAR.get(n,.6),dust=DUST.get(n,.7),seed=n)
    if n in PAPER: age(k,PAPER[n],dust=.8,paper=True,seed=n)
    r=random.Random('cam'+n); el=math.radians(r.uniform(38,50))
    if n in LOW: el=math.radians(LOW[n])
    elif n in STAND: el=math.radians(r.uniform(14,19))
    elif 'cleaning' in n or n=='ramrod_tool': el=math.radians(57)
    elif n in('cards','sewing_kit_h'): el=math.radians(55)
    B.camera((0,mid.y-5*math.cos(el),mid.z+5*math.sin(el)),(0,mid.y,mid.z),75); fit(k,FILL[n] if n in FILL else .52 if n=='drug_radioprotector' else .86 if n in STAND else .9 if n in ACROSS or n in('sewing_kit_h','cards','itm_expertkit','mirror') else .76)
    scene_set(n,kind,k,u,i,margin=.28); sunlight(i)
    if n=='device_flashlight': glint(k); depth_of_field(mid,.45)
def hide(n):
    kind,i=place(n); k=pelt(n,i); jumble(n,k); age(k,0,.9,1.1,seed=n,dry=1)
    a,b=bounds(k); mid=Vector(((a.x+b.x)/2,(a.y+b.y)/2,.05))
    B.camera((mid.x,mid.y-2.6,4.6),mid,75); fit(k,.86)
    scene_set(n,kind,k,2.2,i,margin=.12); sunlight(i); depth_of_field(mid,.8)
def part(n):
    if n=='mutant_part_pseudogigant_eye': return jar_eye()
    kind,i=place(n); B.camera((0,-.8,3),(0,0,.1),50)
    k,u=sized(n,ROT.get(n,(0,0,0)),SIZE.get(n,1.45))
    a,b=bounds(k)
    for o in k: o.data.transform(Matrix.Translation((0,0,.02-a.z))); o.data.update()
    if n not in REMADE: sharpen(k)
    if n in REMADE: pass
    elif MODEL[n]=='it_canine': B.tint(k,(1.,.9,.7),1,2.6)   # the tooth's own texture is moss green
    else: B.tint(k,(1,1,1),0,2.1)
    if n=='mutant_part_controller_glass': age(k,1.1,dust=.8,seed=n)
    jumble(n+'in',k); inside(k,1.95,1.65); bag(k,1.95,1.65,blood=n!='marijuana'); lay_bag(n)
    got=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('front','back','bar'))]
    scene_set(n,kind,got,u,i,margin=.45); sunlight(i)
    B.light('AREA',(-1.4,1.4,2.2),45,.6,(1,.96,.9)); depth_of_field((0,0,.2),.8)
a=sys.argv[sys.argv.index('--')+1:]; mask=a[:1]==['mask']; names=a[mask:] or sorted(MODEL)
for n in names:
    out=f"{WORK}/out/{'' if n.startswith('o_') else 'i_'}{n}{'_mask' if mask else ''}.png"
    try:
        s=B.reset(); s.cycles.transparent_max_bounces=32
        (guitar_scene if n=='guitar_a' else part if n.startswith('mutant_part_') or n=='marijuana' else hide if n.startswith('hide_') else plain)(n)
        if mask:
            s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
            s.camera.data.dof.use_dof=False
            for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('Plane','nail'))]: bpy.data.objects.remove(o)
        s.view_settings.exposure=.55; B.render(out,664,376); print('DONE',n)
    except Exception as e:
        import traceback; traceback.print_exc(); print('FAILED',n,e)
