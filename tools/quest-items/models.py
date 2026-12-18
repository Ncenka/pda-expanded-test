"""Own models for fetch-quest items whose game model does not render well (Expand, 2026-12-18): guitar, harmonica, hand watch and
the two night-vision headlamps. exec'd by items.py after review.py (uses its helpers: _pbr, _rbox, _turn, _bake, _move, _clear, mesh,
tube, image, textured). Built lying on z=0, longest side along X; one unit is about half a metre for the guitar, 10 cm for the
harmonica, 3.6 cm for the watch and 20 cm for the headlamps."""

def _spline(P,per=10,closed=True):
    """Catmull-Rom curve through the points (x, y)."""
    P=[np.array(p,float) for p in P]; n=len(P); out=[]
    for i in range(n if closed else n-1):
        a,b,c,d=P[(i-1)%n],P[i],P[(i+1)%n],P[(i+2)%n]
        for t in np.linspace(0,1,per,endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return out
def _subdivided(o,cuts):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True); bm.to_mesh(o.data); bm.free(); return o
def _arch(o,fn):
    for v in o.data.vertices: v.co.z+=fn(v.co.x,v.co.y)
    o.data.update(); return o
def _x(o,at=(0,0,0)):
    """A solid of revolution about Z, laid along X."""
    return _move(o,Matrix.Translation(at)@Matrix.Rotation(math.radians(90),4,'Y'))
def _outline(name,pts,z0,z1,m,m_top=None,round_=.012):
    """Flat outline (list of x, y) from z0 to z1 with softly rounded rims; the top face may have a material of its own."""
    c=np.mean(pts,axis=0); V=[]; F=[]; n=len(pts)
    rings=[(z0,1-round_),(z0+round_,1.),(z1-round_,1.),(z1,1-round_)]
    for z,s in rings: V+=[(c[0]+(p[0]-c[0])*s,c[1]+(p[1]-c[1])*s,z) for p in pts]
    for r in range(len(rings)-1):
        for i in range(n): j=(i+1)%n; F.append((r*n+i,r*n+j,(r+1)*n+j,(r+1)*n+i))
    F.append(tuple(range(n-1,-1,-1))); F.append(tuple(range(3*n,4*n)))
    o=mesh(name,V,F,m)
    if m_top: o.data.materials.append(m_top); o.data.polygons[len(o.data.polygons)-1].material_index=1
    o.data.set_sharp_from_angle(angle=math.radians(50)); return o

# --- guitar ----------------------------------------------------------------------
def guitar_a():
    """A steel-string acoustic lying on its back: spruce top, rosette, bridge, rosewood neck with frets, slotted headstock, six strings."""
    spruce=_pbr('spruce',(.6,.38,.16),.42,0,.12,160); side=_pbr('gside',(.2,.08,.03),.4,0,.15,90); rose=_pbr('rosewood',(.1,.04,.025),.4,0,.35,90)
    black=_pbr('gblack',(.012,.01,.01),.5); cream=_pbr('gcream',(.82,.74,.55),.45); steel=_pbr('gsteel',(.74,.76,.8),.22,1.)
    up=[(0,0),(.015,.15),(.07,.29),(.2,.375),(.34,.365),(.44,.3),(.5,.245),(.56,.26),(.68,.3),(.82,.28),(.93,.2),(.985,.1),(1.0,0)]
    loop=up+[(x,-y) for x,y in reversed(up[1:-1])]
    out_=[tuple(p) for p in _spline(loop,10)]; t=.2
    out=[_outline('body',out_,0,t,side,spruce,.02)]
    inner=[(.62,0,t+.002,.118,black)]
    for r0,r1,m in ((.118,.128,cream),(.128,.136,black),(.136,.146,cream)):
        out.append(_move(_turn([(r0,0),(r1,0)],m,64),Matrix.Translation((.62,0,t+.0015))))
    out.append(_move(_turn([(0,0),(.118,0)],black,64),Matrix.Translation((.62,0,t+.002))))
    out.append(_rbox(.05,.24,.03,.008,rose,(.27,0,t))); out.append(_rbox(.012,.2,.012,.004,cream,(.285,0,t+.026)))
    nut_x=1.57; bw0,bw1=.14,.1      # fretboard width at the body and at the nut
    fb=[(.64,-bw0/2),(nut_x,-bw1/2),(nut_x,bw1/2),(.64,bw0/2)]
    out.append(_outline('fretboard',fb,t-.07,t+.02,rose,None,.004))
    for n in range(1,20):
        x=nut_x-1.3*(1-2**(-n/12)); w=bw1+(bw0-bw1)*(nut_x-x)/(nut_x-.64)
        if x>.645: out.append(_rbox(.006,w,.008,.002,steel,(x,0,t+.02)))
    for x in (nut_x-1.3*(1-2**(-k/12)) for k in (3,5,7,9,12)):
        out.append(_move(_turn([(0,0),(.012,0)],cream,24),Matrix.Translation((x+.025,0 if x>.89 or x<.8 else 0,t+.0305))))
    out.append(_rbox(.012,bw1,.016,.004,cream,(nut_x+.004,0,t+.02)))
    hs=[(nut_x+.01,-.057),(nut_x+.4,-.075),(nut_x+.42,0),(nut_x+.4,.075),(nut_x+.01,.057)]
    out.append(_outline('head',hs,t-.01,t+.025,spruce,black,.006))
    for i,x in enumerate((1.68,1.78,1.88)):
        for s in (-1,1):
            out.append(_move(_turn([(.012,0),(.012,.07)],steel,16),Matrix.Translation((x,s*.063,t-.03))))
            out.append(_rbox(.04,.018,.012,.004,steel,(x,s*(.097),t+.02)))
    for i in range(6):
        y0=(i-2.5)*.0145; y1=(i-2.5)*.0125
        out.append(_bake([tube([Vector((.27,y0*1.4,t+.032)),Vector((nut_x,y1,t+.034)),Vector((1.86,(i-2.5)*.02,t+.03))],.0028,.0028,steel)])[0])
    return out

# --- harmonica -------------------------------------------------------------------
def harmonica_a():
    """A ten-hole diatonic harmonica lying on its back, the holes towards the camera (-y): chrome covers, brass reed plates, dark comb."""
    steel=_pbr('hsteel',(.82,.84,.88),.14,1.); brass=_pbr('hbrass',(.86,.62,.2),.3,1.); comb=_pbr('hcomb',(.13,.065,.03),.5,0,.5,60); hole=_pbr('hhole',(.004,.004,.004),.7)
    L,D,Hh,arch=1.,.25,.17,.03
    out=[_rbox(L*.97,D*.96,.016,.007,steel,(0,0,0)),_rbox(L*.95,D*.92,.012,.003,brass,(0,0,.016)),
        _rbox(L*.93,D*.88,Hh-.08,.004,comb,(0,0,.028))]
    zt=Hh-.05; out.append(_rbox(L*.95,D*.92,.012,.003,brass,(0,0,zt)))
    top=_subdivided(_rbox(L*.97,D*.96,.016,.007,steel,(0,0,zt+.012)),7)
    _arch(top,lambda x,y:arch*(1-(2*y/(D*.96))**2)); out.append(top)
    zs=zt+.028                                   # top face of the cover at the middle of its width
    for i in range(10): out.append(_rbox(.052,.02,.075,.004,hole,(-.4+i*.0889,-D*.44-.003,.04)))
    for s in (-1,1): out.append(_move(_turn([(.02,0),(.02,.01),(.012,.016),(0,.016)],steel,24),Matrix.Translation((s*.42,0,zs+arch))))
    for i in range(10):
        y=D*.2; out.append(_rbox(.012,.04,.003,.0012,hole,(-.4+i*.0889,y,zs+arch*(1-(2*y/(D*.96))**2)+.0005)))
    return out

# --- hand watch ------------------------------------------------------------------
def _disc(name,r,z,m,n=96):
    """Flat disc facing up with UVs 0..1 across, for a printed dial."""
    V=[(0,0,z)]+[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    F=[(0,1+i,1+(i+1)%n) for i in range(n)]; o=mesh(name,V,F,m); uv=o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: v=o.data.vertices[o.data.loops[li].vertex_index].co; uv.data[li].uv=(v.x/(2*r)+.5,v.y/(2*r)+.5)
    return o
def _dial_image():
    h=w=1024; y,x=np.mgrid[0:h,0:w].astype(float); X=(x/w-.5); Y=(y/h-.5); rad=np.hypot(X,Y); ang=np.degrees(np.arctan2(Y,-X))%360   # clockwise from 12, which is towards -x
    a=np.zeros((h,w,3))+(.88,.85,.74); a*=(1-.25*np.clip(rad*2,0,1)**3)[...,None]
    a[(rad<.5)&(rad>.488)]=(.07,.07,.07)
    for k in range(60):
        d=abs((ang-k*6+180)%360-180); five=k%5==0
        a[(d*rad*2*math.pi/360*w<(3.2 if five else 1.5))&(rad>.488-(.07 if five else .03))&(rad<.488)]=(.06,.06,.06)
    for k in (0,3,6,9):
        d=abs((ang-k*30+180)%360-180); a[(d*rad*2*math.pi/360*w<7)&(rad>.38)&(rad<.44)]=(.05,.05,.05)
    a[rad<.012]=(.2,.2,.2); return a
def hand_watch():
    """A Soviet mechanical wristwatch lying face up (12 towards -x): steel case, cream dial, black hands at ten past ten, leather strap, buckle."""
    steel=_pbr('wsteel',(.78,.8,.84),.2,1.); lug=_pbr('wlug',(.7,.72,.76),.28,1.); dial=textured('dial',image('dial',_dial_image()),.5)
    leather=_pbr('leather',(.2,.095,.04),.6,0,.8,90); stitch=_pbr('stitch',(.75,.68,.5),.7); hand=_pbr('hand',(.02,.02,.025),.35,.6)
    dark=_pbr('whole',(.01,.007,.005),.8)
    out=[_turn([(0,0),(.51,0),(.53,.03),(.53,.12),(.5,.16),(.47,.16),(0,.16)],steel,128),_disc('dial',.47,.168,dial)]
    out.append(_turn([(.47,.16),(.5,.16),(.5,.172),(.47,.172)],lug,128))
    for s in (-1,1):
        for sy in (-1,1): out.append(_rbox(.22,.085,.07,.025,lug,(s*.58,sy*.3,.03)))
    out.append(_move(_turn([(0,0),(.05,0),(.06,.02),(.06,.07),(.05,.085),(0,.085)],steel,32),Matrix.Translation((0,.53,.08))@Matrix.Rotation(math.radians(-90),4,'X')))
    def hnd(l,wd,phi):                    # a bar from the centre at the clock angle phi (clockwise from 12)
        o=_rbox(l,wd,.008,.003,hand,(l*.3,0,0)); o.data.transform(Matrix.Translation((0,0,.172))@Matrix.Rotation(math.radians(180-phi),4,'Z')); return o
    out+=[hnd(.3,.045,305),hnd(.42,.03,60)]
    for sgn,ln in ((-1,1.3),(1,1.6)):
        out.append(_rbox(ln,.5,.05,.02,leather,(sgn*(.62+ln/2),0,.015)))
        for sy in (-1,1):
            for i in range(int(ln/.09)-1): out.append(_rbox(.05,.012,.004,.002,stitch,(sgn*(.68+i*.09),sy*.2,.065)))
    for i in range(6): out.append(_move(_turn([(0,0),(.028,0)],dark,20),Matrix.Translation((.62+.5+i*.17,0,.0655))))
    xe=-(.62+1.3)                         # buckle at the end of the 12 o'clock strap
    out+=[_rbox(.03,.62,.03,.01,steel,(xe-.04,0,.015)),_rbox(.03,.62,.03,.01,steel,(xe-.28,0,.015)),
        _rbox(.28,.03,.03,.01,steel,(xe-.16,.3,.015)),_rbox(.28,.03,.03,.01,steel,(xe-.16,-.3,.015))]
    return out

# --- night-vision headlamps ------------------------------------------------------
def _band(a,b,h,th,m,n=96):
    """An elastic head strap lying on its edge: an ellipse x a, y b, h high, th thick."""
    V=[]; F=[]
    for i in range(n):
        t=2*math.pi*i/n; c,s=math.cos(t),math.sin(t); nx,ny=b*c,a*s; l=math.hypot(nx,ny); nx,ny=nx/l,ny/l
        for r in (0,th): V+=[(a*c+nx*r,b*s+ny*r,z) for z in (0,h)]
    for i in range(n):
        j=(i+1)%n; F+=[(4*i,4*j,4*j+1,4*i+1),(4*i+2,4*i+3,4*j+3,4*j+2),(4*i+1,4*j+1,4*j+3,4*i+3),(4*i,4*i+2,4*j+2,4*j)]
    return mesh('band',V,F,m)
def _headlamp(v):
    """A head strap with a lamp and a night-vision monocular side by side on a front plate. v 1: olive 1PN93-1, v 2: black PN21KL."""
    black=_pbr('hl_black',(.025,.025,.028),.55,0,.6,80); alu=_pbr('hl_alu',(.34,.35,.37),.38,1.,.2,80); strap=_pbr('hl_strap',(.03,.03,.032),.85,0,.4,160)
    body=_pbr('nv_body',(.13,.16,.075) if v==1 else (.03,.03,.034),.6,0,.2,150); rub=_pbr('hl_rubber',(.015,.015,.015),.9,0,.9,120)
    coat=mat('nv_coat',(.05,.45,.16) if v==1 else (.1,.12,.6),.06); b=next(n for n in coat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value=.5
    lens=mat('hl_lens',(.95,.93,.85),.05); b=next(n for n in lens.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value=(1,.95,.8,1); b.inputs['Emission Strength'].default_value=.6
    a,bb=.8,.62; out=[_band(a,bb,.25,.03,strap),_rbox(.3,1.2,.62,.05,black,(a+.1,0,0))]
    ln,rad=(1.15,.3) if v==1 else (1.05,.27)
    out.append(_x(_turn([(0,0),(rad*.8,0),(rad,.05),(rad,ln),(rad*1.1,ln+.04),(rad*1.1,ln+.12),(rad*.9,ln+.12),(rad*.9,ln+.06)],body,64),(a+.25,-.3,.31)))
    for k in range(5): out.append(_x(_turn([(rad*1.03,.34+k*.05),(rad*1.03,.38+k*.05)],rub,48),(a+.25,-.3,.31)))
    out.append(_x(_turn([(0,ln+.11),(rad*.86,ln+.11)],coat,64),(a+.25,-.3,.31)))
    out.append(_x(_turn([(0,0),(rad*.55,0),(rad*.55,-.12),(rad*.45,-.16),(0,-.16)],rub,48),(a+.25,-.3,.31)))
    lr=.2; out.append(_x(_turn([(0,0),(lr*.8,0),(lr,.04),(lr,.55),(lr*1.12,.6),(lr*1.12,.74),(lr*.9,.74),(lr*.9,.66)],alu,64),(a+.25,.36,.27)))
    out.append(_x(_turn([(0,.72),(lr*.88,.72)],lens,48),(a+.25,.36,.27)))
    out.append(_rbox(.5,.12,.14,.03,black,(a+.4,.0,.55)))
    return out
def device_torch_nv_1(): return _headlamp(1)
def device_torch_nv_2(): return _headlamp(2)
