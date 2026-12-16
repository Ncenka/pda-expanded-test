"""Photo sets for item pictures: many surfaces (real 3D props, slabs, outdoor grounds), a blurred wall behind,
four lighting moods and depth of field. exec'd by items.py after ground.py and surfaces.py.
Scenes are built at u = scene units per metre, so boards, nails, grass and stones keep their real size next to the item."""

def _slab(tex,tile,value=1.,rough=.8,metal=0.,bump=.7):
    def f(M,r,depth,pts):
        mat=_skin(M,tex,tile,False,value,rough=rough,metal=metal,bump=bump,vary=0)
        _box(M,r,mat,(-.95,0,-.06),(.95,depth,0),.004); _floor(M,r,depth,.6)
    return f
EXTRA={'concrete':_slab('grnd/grnd_concrete_01',.9,1.),'tiles':_slab('tile/tile_white_02',.45,.7,.3,bump=.3),
    'redtiles':_slab('tile/tile_walls_red_01',.5,.9,.35,bump=.4),'rust':_slab('mtl/mtl_rusted_01',.7,.9,.55,.4),
    'parquet':_slab('wood/wood_parquet_iov',.7,1.,.45,bump=.25),'asphalt':_slab('ston/ston_asfalt_a',.8,.9),
    'oldwood':_slab('wood/wood_old',.6,1.3),'greentile':_slab('tile/tile_walls_green_01',.5,.8,.3,bump=.3)}
PROPS={f.__name__:f for f in SURFACES}; PROPS.update(EXTRA)
OUTDOOR={'meadow':meadow,'forest':forest,'gravel':gravel,'cracked':cracked}
WALLS=('briks/briks_br1','ston/ston_beton_ch_01','wood/wood_plank1','tile/tile_walls_white_01','mtl/mtl_pod_green',
    'briks/briks_br3','wood/wood_doski','tile/tile_walls_dark_01','ston/ston_beton_iov_05')
MOODS=(   # key colour, key strength, key direction (tilt, turn), fill colour, fill strength, world colour, world strength
    ((1,.86,.66),3.2,(48,-52),(.6,.72,1),.7,(.5,.6,.75),.3),     # warm low sun from the left
    ((.92,.95,1),2.2,(30,20),(1,.9,.78),.9,(.62,.68,.78),.55),   # overcast
    ((1,.74,.46),2.8,(50,48),(.45,.6,.9),.8,(.25,.28,.36),.35),  # lamp from the right
    ((1,.97,.92),3.0,(40,-20),(.75,.85,1),.6,(.45,.45,.45),.35)) # window

def sunlight(mood):
    kc,ks,(tx,ty),fc,fs,wc,ws=MOODS[mood%len(MOODS)]
    for col,e,rot,angle in ((kc,ks,(tx,ty,0),12),(fc,fs,(55,-ty,35),40)):
        d=bpy.data.lights.new('sun','SUN'); d.energy=e; d.color=col; d.angle=math.radians(angle)
        o=bpy.data.objects.new('sun',d); bpy.context.collection.objects.link(o); o.rotation_euler=[math.radians(x) for x in rot]
    B.world(wc,ws)

def _wall(r,y,u,tex):
    _stage(tex); mat=_mat(texs=(tex,),tile=.9*u,value=.75,box=True)
    me=bpy.data.meshes.new('wall'); w=14
    me.from_pydata([(-w,y,-w),(w,y,-w),(w,y,w),(-w,y,w)],[],[(0,1,2,3)]); me.materials.append(mat); _obj(me)

def scene_set(n,kind,objs,u,index,margin=.1):
    """Puts the set called kind under objs (their bottom is at z=0)."""
    r=random.Random('set'+n)
    P=[v.co for o in objs for v in o.data.vertices]
    if kind in OUTDOOR:
        before=set(bpy.data.objects); s=min(u,7)
        OUTDOOR[kind](r,Vector((0,0,.42)),0,(index*37)%97*.13)
        reach=max(math.hypot(p.x,p.y) for p in P)/s
        for o in set(bpy.data.objects)-before:
            if o.data.name.startswith('soil'):
                for v in o.data.vertices:                # flat where the item lies
                    d=math.hypot(v.co.x,v.co.y); k=min(1,max(0,(d-reach)/(reach*.8+.05)))
                    v.co.z=v.co.z*k if v.co.z>0 else v.co.z*(.3+.7*k)
            o.matrix_world=Matrix.Scale(s,4)@Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)
    else:
        yaw=math.radians(r.uniform(4,14)*r.choice((-1,1))); R=Matrix.Rotation(-yaw,4,'Z'); Q=[R@p for p in P]
        x=(min(q.x for q in Q)+max(q.x for q in Q))/2; y=min(q.y for q in Q)-margin; top=max(q.y for q in Q)+r.uniform(.6,1.1)
        M=Matrix.Rotation(yaw,4,'Z')@Matrix.Translation((x,y,0))@Matrix.Scale(u,4); I=M.inverted()
        PROPS[kind](M,r,max(.3,(top-y)/u),[I@p for p in P[::7]])
        _wall(r,max(p.y for p in P)+r.uniform(2.2,3.4),u,WALLS[(index*5+2)%len(WALLS)])

def depth_of_field(at,fstop):
    cam=bpy.context.scene.camera; d=cam.data.dof; d.use_dof=True
    d.focus_distance=(Vector(at)-cam.location).length; d.aperture_fstop=fstop
