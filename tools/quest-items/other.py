"""One sample per remaining item type, all from the game's models; consumables in small groups. blender.exe --background --python other.py -- [mask] <names>"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); exec(open(HERE+'/render.py').read().split('S={')[0])
def group(path,places,size):
    k=[]
    for x,y,rot in places: k+=put(D+path,rot,size,(x,y,0))
    return k
def S_(tex,path,places,size,fill,dark=1.,**k): return (lambda:scene(tex,2.6,dark=dark,**k),lambda:group(path,places,size),fill)
low=dict(cam=(0,-3,1.9),at=(0,0,.3))
exec(open(HERE+'/fixes.py').read().split('# --- own models')[0])
S={
'conserva':S_('wood/wood_table_01','devices/dev_conserv/dev_conserv',[(-.55,.25,(0,0,20)),(.5,.3,(0,0,-35)),(0,-.3,(0,0,5))],.75,.86,.8,**low),
'vodka':S_('wood/wood_table_01','devices/dev_vodka/dev_vodka',[(-.35,.2,(0,0,15)),(.12,.3,(0,0,-30)),(.5,-.05,(0,0,60))],1.5,.92,.6,cam=(0,-3.3,2.3),at=(0,0,.6)),
'bandage':S_('tile/tile_white_01','devices/dev_bandage/dev_bandage',[(-.55,.2,(0,0,20)),(.5,.25,(0,0,-25)),(.02,-.3,(0,0,70))],.8,.82,.8),
'upgrade':S_('mtl/mtl_floor_plate_01','upgrade/upgr_o_1',[(0,0,(0,0,18))],1.6,.82,.8,cam=(0,-2.3,2)),
'glue':S_('wood/wood_table_01','repair/glue_b',[(-.32,.12,(-90,0,52)),(.3,-.1,(-90,0,38))],1.1,.85,.7),
'pda':S_('wood/wood_table_01','devices/dev_pda/dev_pda_3',[(0,0,(0,0,0))],1.5,.86,.7),
'rope':S_('wood/wood_table_01','equipments/trade/rope',[(0,0,(0,0,20))],1.6,.86),
}
a=sys.argv[sys.argv.index('--')+1:]; mask=a[:1]==['mask']; names=a[mask:] or list(S)
for n in names:
    s=B.reset(); make,obj,fill=S[n]; make(); k=obj(); k=screen(k,*SCREENS[n]) if n in SCREENS else k; jumble(n,k)
    if n=='pda':   # turned after the screen is laid on the straight model
        c=sum((v.co for o in k for v in o.data.vertices),Vector())/sum(len(o.data.vertices) for o in k)
        for o in k: o.data.transform(Matrix.Translation(c)@Matrix.Rotation(math.radians(28),4,'Z')@Matrix.Translation(-c))
    fit(k,fill-.03)
    if mask:
        s.cycles.samples=8; s.cycles.max_bounces=0; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
        for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Plane')]: bpy.data.objects.remove(o)
    B.render(f"{WORK}/out/o_{n}{'_mask' if mask else ''}.png",664,376)
