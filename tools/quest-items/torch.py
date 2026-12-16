"""The flashlight's front (Expand, 2026-12-15): its flat grey disc becomes a chrome reflector with a bulb behind a glossy
glass lens. exec'd by items.py; works on the model as put() leaves it (axis along Y, front towards -Y, model units in metres)."""
def torch(k,u):
    for g in [g for g in k if 'glass' in g.data.materials[0].name]: k.remove(g); bpy.data.objects.remove(g)   # the model's own flat pane
    o=max(k,key=lambda o:len(o.data.vertices)); me=o.data
    lo=min(v.co.y for v in me.vertices); front=lo+.0034*u; zc=(min(v.co.z for v in me.vertices)+max(v.co.z for v in me.vertices))/2; R=.0258*u
    bm=bmesh.new(); bm.from_mesh(me)
    gone=[f for f in bm.faces if abs(f.calc_center_median().y-front)<.0012*u and math.hypot(f.calc_center_median().x,f.calc_center_median().z-zc)<R]
    assert gone,'flashlight front not found'
    bmesh.ops.delete(bm,geom=gone,context='FACES'); bm.to_mesh(me); bm.free()
    M=Matrix.Translation((0,front,zc))@Matrix.Rotation(math.radians(-90),4,'X')     # local +z = into the body
    chrome=_pbr('chrome',(.92,.93,.95),.2,1.); brass=_pbr('brass',(.7,.48,.14),.25,1.); dark=_pbr('seal',(.01,.01,.011),.5)
    hot=_pbr('filament',(.9,.5,.15),.3,1.); b=next(n for n in hot.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value=(1,.55,.18,1); b.inputs['Emission Strength'].default_value=9
    M=M@Matrix.Scale(u,4)
    def add(o): k.append(o); return _move(o,M)
    R/=u; deep=.017
    add(_turn([(.004,deep),(.008,deep*.93),(.013,deep*.74),(.018,deep*.5),(.022,deep*.25),(R*.99,0),(R*1.02,-.0004)],chrome,96))
    for i in range(1,4):                                                                         # rings of the reflector
        q=.007+i*.0045; z=deep*(1-((q-.004)/(R-.004))**1.3)
        add(_turn([(q-.0005,z),(q,z-.0006),(q+.0005,z-.0008)],chrome,96))
    add(_turn([(0,deep),(.0048,deep),(.0048,deep*.6),(.0035,deep*.55),(0,deep*.55)],brass,48))    # holder
    add(_turn([(.0045,deep*.62),(.008,deep*.42),(.0095,deep*.2),(.0078,deep*.02),(.0045,-.0022),(0,-.003)],_clear('bulb',.1,.9),48))
    for x in (-.0028,.0028): add(tube([Vector((x,0,deep*.6)),Vector((x,0,deep*.18))],.0005,.0005,brass))
    add(tube([Vector((-.0028+i*.0007,.001*(i%2*2-1),deep*.18+.0007*(i%2))) for i in range(9)],.00075,.00075,hot))
    add(_turn([(R*.99,-.0006),(R*1.0,-.0024),(R*1.06,-.0024),(R*1.07,-.0006)],dark,96))           # seal
    add(_turn([(0,-.0062),(.01,-.0056),(.018,-.0041),(R*1.01,-.0014)],_clear('lens',.035,.85,(.94,.98,1.),.015),96))
    k[1:]=_bake(k[1:])
def glint(k):
    """Soft boxes where the lens mirrors them into the camera, so the glass shines."""
    a,b=bounds(k); body=(a+b)/2; a,b=bounds([k[-1]]); lens=(a+b)/2
    n=lens-body; n.z=0; n.normalize(); v=(bpy.context.scene.camera.location-lens).normalized(); r=2*n.dot(v)*n-v
    side=r.cross(Vector((0,0,1))).normalized(); up=side.cross(r).normalized()
    if up.z<0: up=-up
    for off,power,size,col in ((up*.2-side*.22,7,.34,(1,.98,.95)),(-up*.1+side*.28,2,.09,(.75,.85,1))):
        B.light('AREA',tuple(lens+(r+off).normalized()*1.3),power,size,col,tuple(lens))
