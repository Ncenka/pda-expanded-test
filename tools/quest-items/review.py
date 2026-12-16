"""Expand's review of HPIO 0.7.7: own fracture hand, lurker tail and cyan strip, a fuller sewing kit, sausage casing detail,
battery inscription. exec'd by items.py after fixes.py (uses the helpers of remade.py)."""

def _organic(chains,m,voxel=.008,smooth_=4):
    """One skin over chains of (point, radius): spheres along them, voxel remeshed and smoothed."""
    bm=bmesh.new()
    for chain in chains:
        for (p,r),(q,s) in zip(chain,chain[1:]):
            p,q=Vector(p),Vector(q); n=max(2,int((q-p).length/(min(r,s)*.3)))
            for i in range(n+1):
                t=i/n; bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r+(s-r)*t,matrix=Matrix.Translation(p.lerp(q,t)))
    me=bpy.data.meshes.new('skin'); bm.to_mesh(me); bm.free()
    o=_link('skin',me); md=o.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=voxel
    sm=o.modifiers.new('s','SMOOTH'); sm.iterations=smooth_; sm.factor=.6
    o=_bake([o])[0]; o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o

def _hide(name,base,blotch,vein,rough=.45,bump=1.,veins=1.):
    """Mottled, wrinkled skin with dark branching veins."""
    m=mat(name,base,rough); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeNewGeometry')
    def noise_(scale,detail=5,dist=0.):
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; t.inputs['Distortion'].default_value=dist
        L.new(g.outputs['Position'],t.inputs['Vector']); return t.outputs['Fac']
    def ramp(v,a,c):
        n=N.new('ShaderNodeMapRange'); n.clamp=True; n.inputs['From Min'].default_value=a; n.inputs['From Max'].default_value=c; L.new(v,n.inputs['Value']); return n.outputs[0]
    def over(col,new,fac):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(fac,x.inputs['Factor'])
        if hasattr(col,'is_output'): L.new(col,x.inputs[6])
        else: x.inputs[6].default_value=(*col,1)
        x.inputs[7].default_value=(*new,1); return x.outputs[2]
    col=over(base,blotch,ramp(noise_(6,6),.44,.62))
    col=over(col,tuple(v*.45 for v in base),ramp(noise_(34,3),.5,.68))
    a=N.new('ShaderNodeMath'); a.operation='SUBTRACT'; L.new(noise_(5.5,3,1.1),a.inputs[0]); a.inputs[1].default_value=.5
    c=N.new('ShaderNodeMath'); c.operation='ABSOLUTE'; L.new(a.outputs[0],c.inputs[0])
    line=ramp(c.outputs[0],.022*veins,.004)
    col=over(col,vein,line); L.new(col,b.inputs['Base Color'])
    h=N.new('ShaderNodeMath'); h.operation='ADD'; L.new(noise_(22,6,.6),h.inputs[0]); L.new(line,h.inputs[1])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.035; L.new(h.outputs[0],bp.inputs['Height'])
    L.new(bp.outputs[0],b.inputs['Normal']); return m

def mutant_part_fracture_hand():
    """A long gnarled arm broken at the elbow and folded: forearm with its clawed hand, the upper arm beside it (layout of the
    GRIP icon, none of its pixels)."""
    skin=_hide('arm',(.19,.105,.065),(.085,.045,.035),(.035,.012,.018),.4,1.)
    claw=_pbr('claw',(.3,.23,.15),.25,0,.3,60); gore=_pbr('gore',(.075,.004,.003),.12,0,1.,30); bone=_pbr('bone',(.5,.42,.28),.4,0,.5,40)
    def c(*p): return [((x,y,z),r) for x,y,z,r in p]
    fore=c((.6,.56,.13,.11),(.42,.53,.15,.13),(.1,.39,.14,.105),(-.2,.21,.11,.072),(-.36,.08,.1,.062),(-.44,-.01,.1,.075))
    palm=[c((-.44,-.01,.1,.07),(-.6,-.12,.09,.075)),c((-.44,-.01,.1,.07),(-.48,-.17,.09,.075)),c((-.44,-.01,.1,.07),(-.36,-.14,.09,.065))]
    fingers=[c((-.6,-.12,.09,.052),(-.74,-.25,.1,.05),(-.76,-.4,.08,.036),(-.72,-.53,.04,.02)),
        c((-.52,-.16,.09,.052),(-.6,-.33,.12,.05),(-.58,-.49,.09,.036),(-.52,-.62,.04,.02)),
        c((-.45,-.17,.09,.05),(-.45,-.35,.11,.047),(-.41,-.49,.08,.033),(-.34,-.59,.04,.019)),
        c((-.36,-.13,.09,.047),(-.29,-.29,.1,.044),(-.22,-.39,.07,.03),(-.14,-.46,.04,.018)),
        c((-.44,.02,.1,.055),(-.27,-.04,.09,.045),(-.16,-.13,.06,.028))]
    upper=c((.64,.5,.13,.12),(.6,.3,.17,.15),(.42,.03,.18,.175),(.2,-.24,.14,.13),(.06,-.4,.11,.095),(.0,-.47,.1,.1))
    out=[_organic([fore]+palm+fingers,skin),_organic([upper],skin)]
    for f in fingers:
        (a,_),(b,r)=f[-2],f[-1]; a,b=Vector(a),Vector(b); d=(b-a).normalized()
        out+=_bake([tube([b-d*.012,b+d*.055+Vector((0,0,-.004)),b+d*.1+Vector((.012,0,-.03))],r*.95,.001,claw)])
    for p,r in (((.66,.57,.13),.095),((.69,.52,.13),.085),((.0,-.49,.1),.085)):
        out.append(_organic([[(p,r),((p[0]+.02,p[1]+(.015 if p[1]>0 else -.03),p[2]),r*.7)]],gore,.01,1))
    out+=_bake([tube([Vector((.66,.57,.17)),Vector((.74,.65,.2))],.032,.022,bone),tube([Vector((.0,-.48,.14)),Vector((-.05,-.57,.15))],.03,.02,bone)])
    return out

def mutant_part_lurker_tail():
    """A thick grey tail of close rings, tapering, in one long curve (shape of the GRIP icon, none of its pixels)."""
    skin=_hide('tail',(.15,.17,.19),(.055,.062,.075),(.075,.085,.1),.45,.7,.3)
    gore=_pbr('gore',(.09,.006,.004),.14,0,1.,30)
    ctrl=[Vector(p) for p in ((-.95,.16,0),(-.8,.1,0),(-.55,-.13,0),(-.15,-.25,0),(.3,-.2,0),(.68,.0,0),(.88,.24,0),(.94,.4,0))]
    pts=[]
    for i in range(1,len(ctrl)-2):
        p0,p1,p2,p3=ctrl[i-1:i+3]
        for t in np.linspace(0,1,40,endpoint=False): pts.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    # swept mesh, not a sphere skin: a union of spheres fills the grooves between the rings
    fine=[]
    for a,b in zip(pts,pts[1:]):
        for t in np.linspace(0,1,6,endpoint=False): fine.append(a.lerp(b,t))
    n=96; V=[]; F=[]; groove=[]; s=0.
    for i,p in enumerate(fine):
        if i: s+=(p-fine[i-1]).length
        u=i/(len(fine)-1); ring=abs(math.sin(s*36))**.45
        r=(.175-.145*u**1.25)*(1+.11*(ring-.7))*(min(1,(1-u)/.04)**.5*.85+.15)*(min(1,u/.02)*.3+.7)
        t=(fine[min(i+1,len(fine)-1)]-fine[max(i-1,0)]).normalized(); side=Vector((-t.y,t.x,0))
        for j in range(n):
            a=2*math.pi*j/n; q=r*(1+.04*noise.noise(Vector((s*9,a*2.5,.4))))
            V.append(Vector((p.x,p.y,.18-.12*u))+side*math.cos(a)*q+Vector((0,0,math.sin(a)*q))); groove.append(.45+.55*ring**1.5)
    for i in range(len(fine)-1):
        for j in range(n): k=i*n+j; l=i*n+(j+1)%n; F.append((k,l,l+n,k+n))
    o=mesh('tail',V,F,skin)
    at=o.data.attributes.new('groove','FLOAT','POINT').data
    for i,v in enumerate(groove): at[i].value=v
    N=skin.node_tree.nodes; L=skin.node_tree.links; bs=next(q for q in N if q.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeAttribute'); g.attribute_name='groove'; mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'
    L.new(bs.inputs['Base Color'].links[0].from_socket,mx.inputs[0]); L.new(g.outputs['Fac'],mx.inputs['Scale']); L.new(mx.outputs[0],bs.inputs['Base Color'])
    out=[o]
    p=Vector((fine[0].x,fine[0].y,.18)); out.append(_organic([[(tuple(p+Vector((-.03,.012,0))),.13),(tuple(p+Vector((-.075,.03,0))),.1)]],gore,.01,1))
    return out

def antirad(): return _blister(2,1,'capsule',((.55,.075,.03),(.09,.05,.36)),(.44,.9))
def antirad_kalium(): return _blister(5,2,'tablet',((.02,.36,.34),),(.3,.32))

_kit=sewing_kit_h
def sewing_kit_h():
    """The pouch of remade.py with stitched seams, a pin cushion, thimble, tape measure, loose thread and a lid strap."""
    out=_kit()
    thread=_pbr('stitch',(.42,.33,.19),.7); steel=_pbr('steel2',(.55,.57,.6),.22,1.); red=_pbr('cushion',(.22,.012,.01),.85,0,.9,60)
    leather=_pbr('strap',(.11,.05,.018),.55,0,.6,70); tape=_pbr('tape',(.6,.4,.03),.5,0,.3,50); ink=_pbr('ink',(.01,.01,.01),.6)
    def stitches(x0,y0,x1,y1,z,M=Matrix()):
        a,b=Vector((x0,y0,z)),Vector((x1,y1,z)); n=int((b-a).length/.07)
        ang=math.atan2(y1-y0,x1-x0)
        for i in range(n):
            out.append(_move(_rbox(.04,.011,.008,.003,thread,seg=1),M@Matrix.Translation(a.lerp(b,(i+.5)/n))@Matrix.Rotation(ang,4,'Z')))
    for y in (.42,-.42): stitches(-.8,y,.8,y,.24)
    for x in (-.81,.81): stitches(x,-.4,x,.4,.24)
    hinge=Matrix.Translation((0,.46,.18))@Matrix.Rotation(math.radians(70),4,'X')@Matrix.Translation((0,.42,-.05))
    out.append(_move(_rbox(1.52,.68,.012,.006,_pbr('lining',(.045,.038,.022),.95,0,.8,60)),hinge@Matrix.Translation((0,0,.096))))
    for y in (.385,-.385): stitches(-.8,y,.8,y,.104,hinge)
    for x in (-.805,.805): stitches(x,-.38,x,.38,.104,hinge)
    for x in (-.45,.45):                                                    # leather straps with press studs on the lid
        out.append(_move(_rbox(.1,.5,.022,.008,leather),hinge@Matrix.Translation((x,.02,.106))))
        out.append(_move(_turn([(0,0),(.035,0),(.03,.02),(0,.026)],steel,32),hinge@Matrix.Translation((x,-.18,.128))))
    for i in range(5):                                                      # needles tucked in the lid
        out+=_bake([tube([hinge@Vector((-.24+i*.11,-.18,.118)),hinge@Vector((-.19+i*.11,.2,.118))],.009,.001,steel)])
    at=Vector((.27,.2,.145))
    out.append(_move(_turn([(0,0),(.11,0),(.125,.035),(.11,.085),(.06,.11),(0,.115)],red,48),Matrix.Translation(at)))
    heads=((.6,.6,.58),(.03,.09,.3),(.5,.35,.02),(.05,.2,.07),(.5,.5,.48),(.02,.02,.02))
    for i,col in enumerate(heads):
        a=i*1.05; base=at+Vector((math.cos(a)*.055,math.sin(a)*.055,.09)); tip=base+Vector((math.cos(a)*.06,math.sin(a)*.06,.11))
        out+=_bake([tube([base,tip],.006,.006,steel)])
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.022,location=(0,0,0)); o=bpy.context.object
        o.data.transform(Matrix.Translation(tip)); o.data.materials.append(_pbr('head%d'%i,col,.25)); out.append(o)
    T=Matrix.Translation((.72,.26,.145))
    out.append(_move(_turn([(.062,0),(.07,.008),(.064,.02),(.054,.12),(.04,.15),(0,.158)],steel,48),T))
    for k in range(4):
        for i in range(12):
            a=2*math.pi*(i+.5*(k%2))/12; r=.0635-k*.0028
            out.append(_move(_rbox(.01,.01,.01,.004,ink,seg=1),T@Matrix.Translation((math.cos(a)*r,math.sin(a)*r,.04+k*.022))))
    T=Matrix.Translation((-.23,-.29,.145))                                  # rolled tape measure with its end out
    out.append(_move(_turn([(.02,0),(.085,0),(.09,.008),(.09,.062),(.085,.07),(.02,.07)],tape,64,closed=True),T))
    for q in (.04,.06,.075): out.append(_move(_turn([(q-.002,.07),(q,.0725),(q+.002,.07)],ink,64),T))
    out.append(_move(_rbox(.19,.06,.008,.003,tape),Matrix.Translation((-.11,-.375,.148))))
    for i in range(14): out.append(_move(_rbox(.004,.03 if i%5==0 else .017,.004,.001,ink,seg=1),Matrix.Translation((-.19+i*.012,-.36,.156))))
    out+=_bake([tube([Vector((x,y,.152)) for x,y in ((-.36,.19),(-.3,.04),(-.36,-.08),(-.2,-.14),(-.08,-.05),(.1,-.02),(.2,-.1))],.0055,.0055,
        _pbr('loose',(.45,.2,.11),.55))])
    return out

REMADE.update({f.__name__:f for f in (mutant_part_fracture_hand,mutant_part_lurker_tail,antirad,antirad_kalium,sewing_kit_h)})

def casing(objs,k=.3):
    """k: strength (Expand: 70% less than in HPIO 0.7.8). Sausage: fat flecks, mottling, a wrinkled shiny casing; only where the model's own colour is red, so the label stays."""
    for m in {s.material for o in objs for s in o.material_slots}:
        N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); col=b.inputs['Base Color'].links[0].from_socket
        g=N.new('ShaderNodeNewGeometry')
        def noise_(scale,detail=3):
            t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; L.new(g.outputs['Position'],t.inputs['Vector']); return t.outputs['Fac']
        def ramp(v,a,c):
            n=N.new('ShaderNodeMapRange'); n.clamp=True; n.inputs['From Min'].default_value=a; n.inputs['From Max'].default_value=c; L.new(v,n.inputs['Value']); return n.outputs[0]
        def mul(a,c):
            n=N.new('ShaderNodeMath'); n.operation='MULTIPLY'; L.new(a,n.inputs[0])
            if hasattr(c,'is_output'): L.new(c,n.inputs[1])
            else: n.inputs[1].default_value=c
            return n.outputs[0]
        def over(col,new,fac,kind='MIX'):
            x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=kind; L.new(col,x.inputs[6]); x.inputs[7].default_value=(*new,1); L.new(fac,x.inputs['Factor']); return x.outputs[2]
        sep=N.new('ShaderNodeSeparateColor'); L.new(col,sep.inputs[0])
        d=N.new('ShaderNodeMath'); d.operation='DIVIDE'; L.new(sep.outputs[1],d.inputs[0])
        a=N.new('ShaderNodeMath'); a.operation='ADD'; L.new(sep.outputs[0],a.inputs[0]); a.inputs[1].default_value=.001; L.new(a.outputs[0],d.inputs[1])
        red=ramp(d.outputs[0],.55,.35)
        c=over(col,(.42,.13,.1),mul(mul(ramp(noise_(9,5),.42,.66),red),k),'MULTIPLY')        # darker and lighter meat
        c=over(c,(.18,.012,.008),mul(mul(ramp(noise_(26),.52,.62),red),.75*k))
        c=over(c,(.62,.42,.3),mul(mul(ramp(noise_(38,2),.6,.66),red),.9*k))              # fat flecks
        c=over(c,(.16,.05,.02),mul(ramp(noise_(3.5,4),.5,.68),.45*k))                    # smoked patches
        L.new(c,b.inputs['Base Color'])
        for l in list(b.inputs['Roughness'].links): L.remove(l)
        b.inputs['Roughness'].default_value=.27; b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.15
        h=N.new('ShaderNodeMath'); h.operation='ADD'; L.new(mul(noise_(14,4),1.),h.inputs[0]); L.new(mul(noise_(48,2),.35),h.inputs[1])
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7*k; bp.inputs['Distance'].default_value=.035; L.new(h.outputs[0],bp.inputs['Height'])
        nl=b.inputs['Normal'].links
        if nl: L.new(nl[0].from_socket,bp.inputs['Normal'])
        L.new(bp.outputs[0],b.inputs['Normal'])

def calm(k,share,flat,amount):
    """The model's own painted-on wear above this share of its height, faded towards one colour (the grease jar's lid)."""
    z=[v.co.z for o in k for v in o.data.vertices]; cut=min(z)+share*(max(z)-min(z))
    for m in {s.material for o in k for s in o.material_slots}:
        N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); col=b.inputs['Base Color'].links[0].from_socket
        g=N.new('ShaderNodeNewGeometry'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sep.inputs[0])
        over_=N.new('ShaderNodeMath'); over_.operation='GREATER_THAN'; L.new(sep.outputs['Z'],over_.inputs[0]); over_.inputs[1].default_value=cut
        f=N.new('ShaderNodeMath'); f.operation='MULTIPLY'; L.new(over_.outputs[0],f.inputs[0]); f.inputs[1].default_value=amount
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(f.outputs[0],x.inputs['Factor']); L.new(col,x.inputs[6]); x.inputs[7].default_value=(*flat,1)
        L.new(x.outputs[2],b.inputs['Base Color'])

def inscription(k,file):
    """A printed label (card_faces.py) on the top face, along the model's long side."""
    P=np.array([v.co for o in k for v in o.data.vertices]); c=P[:,:2].mean(0); w,V=np.linalg.eigh(np.cov((P[:,:2]-c).T)); x=V[:,1]; x=x if x[0]>0 else -x; y=np.array((-x[1],x[0]))
    u=(P[:,:2]-c)@x; v=(P[:,:2]-c)@y; mid=c+x*(u.max()+u.min())/2+y*(v.max()+v.min())/2
    L_,W_=(u.max()-u.min())*.8,(v.max()-v.min())*.72; z=P[:,2].max()+.006
    m=textured('label',bpy.data.images.load(B.GD+'textures_hd/'+file,check_existing=True),.4)
    V_=[(*(mid+x*a*L_/2+y*b*W_/2),z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    o=mesh('label',V_,[(0,1,2,3)],m,False); lay=o.data.uv_layers.new(name='UVMap').data
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): lay[i].uv=q
    return k+[o]
