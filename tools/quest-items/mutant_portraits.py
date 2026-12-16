"""Cut-out renders of the hunted mutants that have no picture in HD PDA Icons; mutant_compose.py adds background and painted look.
Run mutant_stage.py first. blender.exe --background --python mutant_portraits.py -- [probe|quick] <names>
(probe = quick views of the whole animal at several times of its motion, for choosing a pose)."""
import sys,os,math
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); sys.path.insert(0,HERE+'/..')
WORK=HERE+'/../../../../reports/pda-items/mut/'
import blend_lib as B
import bpy
from mathutils import Vector
B.GD=HERE+'/../../../../reports/pda-items/gd/'
def fur(objs):
    """Fur is drawn on alpha cards: blend_lib makes every material opaque, so their alpha is put back."""
    for m in {s.material for o in objs for s in o.material_slots}:
        N=m.node_tree.nodes; t=next((n for n in N if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name!='Non-Color'),None); b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
        if t and 'fur' in t.image.filepath.lower(): m.node_tree.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
def yard():
    """Ground, wall, barrel and crate round the tushkano, at game size."""
    B.surface('grnd/grnd_dirt_dark',2.4,dark=1.1); w=B.surface('ston/ston_stena_pod_09',2.4,wall=True,dark=.8); w.rotation_euler.z=math.radians(-40); w.location=(1.2,1.6,0)
    P='dynamics/'; B.item(P+'balon/bochka_close_1',(.05,1.75,0),(0,0,30)); B.item(P+'box/box_wood_01',(1.25,.75,0),(0,0,-25))
def pose(model,omf,motion,frame):
    """The animal frozen in a game motion; omf None = the model file holds its own motions."""
    if omf: return B.figure(model,[(motion,frame,(0,0,0))],omf=omf,rot=180,base='monsters')[0]
    load,imp=B.load,bpy.ops.xray_import
    def own(path):
        before=set(bpy.data.objects); d,f=os.path.split(B.GD+'meshes/'+path+'.ogf'); imp.ogf(directory=d+os.sep,files=[{'name':f}],import_motions=True)
        new=[o for o in bpy.data.objects if o not in before]; return new,[o for o in new if o.type=='MESH']
    class NoOmf:   # figure() always imports an omf: skip that step
        class xray_import: omf=staticmethod(lambda **k:None)
        def __getattr__(self,k): return getattr(bpy.ops,k)
    class Bpy:
        ops=NoOmf()
        def __getattr__(self,k): return getattr(bpy,k)
    B.load,B.bpy=own,Bpy()
    try: return B.figure(model,[(motion,frame,(0,0,0))],rot=180,base='monsters')[0]
    finally: B.load,B.bpy=load,bpy
def beast(model,omf,motion,frame,az,size,dx=0,dz=0,el=4,lens=70,at=None,key=1.,rim=1.,side=-1,amb=.75,warm=(1,.93,.84),cool=(.75,.87,1)):
    """Portrait: az = camera angle round the head (negative: the animal looks right), size = picture height in metres, dx/dz = aim from
    the head joint (at = aim point instead, metres, the model faces -Y). Lights as in HD PDA Icons' monster()."""
    B.HEADS.clear(); r=pose(model,omf,motion,frame); fur(r)
    h=Vector(at) if at else (B.HEADS[0] or Vector((0,0,.5))).copy()
    a,e=math.radians(az),math.radians(el); d=size*664/376*lens/36; t=h+Vector((math.cos(a),math.sin(a),0))*dx+Vector((0,0,dz))
    v=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); s=Vector((math.cos(a),math.sin(a),0)); k=size/.9
    B.camera(t+v*d,t,lens); B.world((.6,.68,.8),amb)
    B.light('AREA',t+(v*1.6+s*side*1.4+Vector((0,0,1.3)))*k,120*key*k*k,.7*k,warm,t); B.light('AREA',t+(-v*1.2-s*side*1.5+Vector((0,0,1)))*k,95*rim*k*k,.6*k,cool,t); B.light('AREA',t+(v*1.5-s*side*1.4)*k,16*key*k*k,k,(.8,.88,1),t)
    return r
M={   # model, animations
'chimera':('chimera/chimera','chimera_animation'),
'boar':('mutant_boar/mutant_boar_strong','mutant_boar_animation'),'dog':('dog/dog_red','dog_animation'),'pseudodog':('pseudodog/pseudodog_big','pseudodog_big_animation'),
'flesh':('flesh/flesh','flesh_animation'),'gigant':('psevdogigant/psevdogigant_big','psevdogigant_big_animation'),'psysucker':('psysucker/psysucker_white','krovosos_animation'),
'poltergeist':('poltergeist/poltergeist','poltergeist_animation'),'lurker':('lurker/lurker','chimera_animation'),'cat':('cat/cat_normal','cat_normal_animation'),
'fracture':('fracture/fracture',None),'tushkano':('tushkano/tushkano','tushkano_animation'),'karlik':('karlik/karlik','karlik')}
def probe(n):
    """Every idle/threat/attack motion, whole animal, three quarter view."""
    s=B.reset(); model,omf=M[n]; new,ms=B.load('monsters/'+model) if omf else ([],[])
    if omf:
        arm=next(o for o in new if o.type=='ARMATURE'); bpy.context.view_layer.objects.active=arm
        bpy.ops.xray_import.omf(directory=B.GD+'meshes/monsters'+os.sep,files=[{'name':omf+'.omf'}],import_motions=True,import_bone_parts=True)
    else: d,f=os.path.split(B.GD+'meshes/monsters/'+model+'.ogf'); bpy.ops.xray_import.ogf(directory=d+os.sep,files=[{'name':f}],import_motions=True)
    names=[x.name for x in bpy.data.actions]; print('MOTIONS',n,names)
    pick=[x for x in names if any(k in x for k in('threat','agress','stand_idle','stand_attack_0','stand_attack_1','jump_attack','growl','scared','eat_0')) and x[0] not in '!_'][:9]
    for i,mo in enumerate(pick):
        s=B.reset(); s.cycles.samples=10; s.render.film_transparent=False; r=pose(model,omf,mo,.4); fur(r)
        P=[v.co for o in r for v in o.data.vertices]; lo=Vector(map(min,zip(*P))); hi=Vector(map(max,zip(*P))); c=(lo+hi)/2; k=max(hi-lo)
        if not i: print('SIZE',n,[round(v,2) for v in hi-lo],'HEAD',B.HEADS[-1])
        B.camera(c+Vector((-.75,-1.1,.35))*k*1.6,c,50); B.world((.7,.75,.8),1); B.light('AREA',c+Vector((-1.5,-1.5,1.6))*k,60*k*k,k,(1,.95,.9),c)
        B.render(f'{WORK}probe/{n}_{i}_{mo}.png',332,188)
S={   # motion, time, camera angle, picture height in metres, the rest see beast(). Small animals whole, big ones only their face
'chimera':dict(motion='stand_idle_0',frame=.4,az=25,size=1.0,at=(-.02,-.1,1.0),el=0,key=.9,rim=.7,amb=.75),   # stands upright, both heads in view (Expand, 2026-12-16: the crouching one was hard to recognize)
'boar':dict(motion='stand_idle_1',frame=.4,az=-42,size=.98,dx=.06,dz=-.02,key=.75),
'dog':dict(motion='stand_attack_0',frame=.4,az=-48,size=.64,dx=-.05,dz=.01,key=.8),
'pseudodog':dict(motion='stand_idle_0',frame=.4,az=-34,size=.78,dx=-.023,dz=.04,key=.9),
'flesh':dict(motion='stand_idle_0',frame=.4,az=-24,size=1.12,dx=.05,dz=-.06,key=.7),
'gigant':dict(motion='stand_attack_0',frame=.4,az=-30,size=1.0,at=(.02,-.75,1.2),lens=50,key=.65,rim=1.2),
'psysucker':dict(motion='stand_run_attack_left_0',frame=.6,az=-46,size=1.5,at=(.04,0,.83),el=2,key=.6),
'lurker':dict(motion='stand_idle_0',frame=.4,az=-34,size=.8,dx=.016,dz=.0,key=.65),
'cat':dict(motion='stand_idle_0',frame=.4,az=-34,size=.66,dx=-.02,dz=.03,key=.75),
'fracture':dict(motion='stand_attack_0',frame=.4,az=-30,size=.66,dx=-.065,dz=.02,key=.6),
'tushkano':dict(motion='stand_idle_0',frame=.4,az=-48,size=1.05,at=(.03,.1,.42),el=13,lens=50,key=.9),
'karlik':dict(motion='stand_attack_1',frame=.4,az=-24,size=.58,dx=0,dz=.02,key=.75)}
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    if a[:1]==['probe']:
        for n in a[1:] or M:
            try: probe(n)
            except Exception as e: print('FAIL',n,e)
        sys.exit()
    quick=a[:1]==['quick']; os.makedirs(WORK+'cut',exist_ok=True)
    for n in a[quick:] or S:
        s=B.reset(); s.cycles.samples=24 if quick else 160; s.cycles.transparent_max_bounces=48; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
        model,omf=M[n]; r=beast(model,omf,**S[n]); B.render(WORK+f'cut/{n}.png',664,376); print('DONE',n)
        if n=='tushkano':   # its background: the animal only leaves its shadow
            for o in r: o.visible_camera=False
            yard(); s.render.film_transparent=False; B.render(WORK+'cut/tushkano_yard.png',664,376)
