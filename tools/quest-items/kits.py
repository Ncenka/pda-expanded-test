"""Cleaning kits, each laid out after its GRIP inventory icon (Expand, 2026-12-15; reference only, none of its pixels):
p = slim tin, blue lining; s = slim tin, green cloths; r5 = wide tin, red cloth and two oil bottles; r7 = deep tin box with a
handle and two straps; ramrod_tool = long canvas case. Used, not rusty. exec'd by items.py after remade.py. Long side along X."""

def _worn(name,col,rough=.45,metal=0.,grime=.6,rust=0.,scratch=.5,edge=.6,dust=.35,bump=.35,bare=None):
    """A used surface: blotchy colour, dirt in the hollows, rust, scratches, rubbed edges and dust on top."""
    m=mat(name,col,rough); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeNewGeometry')
    def noise_(scale,stretch=(1,1,1),detail=6,rot=0.):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; mp.inputs['Rotation'].default_value=(0,0,rot); L.new(g.outputs['Position'],mp.inputs['Vector'])
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; t.inputs['Roughness'].default_value=.68
        L.new(mp.outputs[0],t.inputs['Vector']); return t.outputs[0]
    def math_(op,a,c=None,clamp=True):
        n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,v in enumerate((a,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def over(a,colour,f):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; L.new(f,n.inputs[0]); n.inputs[7].default_value=(*colour,1)
        if isinstance(a,tuple): n.inputs[6].default_value=(*a,1)
        else: L.new(a,n.inputs[6])
        return n.outputs[2]
    step=lambda v,cut,gain,amt: math_('MULTIPLY',math_('MULTIPLY',math_('SUBTRACT',v,cut,False),gain),amt)
    var=N.new('ShaderNodeMapRange'); L.new(noise_(3.5),var.inputs['Value']); var.inputs['From Min'].default_value=.3; var.inputs['From Max'].default_value=.7
    var.inputs['To Min'].default_value=.55; var.inputs['To Max'].default_value=1.45
    base=N.new('ShaderNodeVectorMath'); base.operation='SCALE'; base.inputs[0].default_value=col; L.new(var.outputs[0],base.inputs['Scale']); c=base.outputs[0]
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.09; ao.samples=8
    hollow=math_('MULTIPLY',math_('SUBTRACT',1,ao.outputs['AO']),1.6)
    dirt=math_('MAXIMUM',step(noise_(5.5),.5,6,grime),math_('MULTIPLY',hollow,grime*1.4))
    scr=math_('MAXIMUM',step(noise_(9,(9,.5,9),3,.5),.63,18,scratch),step(noise_(9,(.6,10,9),3,-.35),.65,18,scratch))
    bev=N.new('ShaderNodeBevel'); bev.inputs['Radius'].default_value=.014; bev.samples=8
    dot=N.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; L.new(bev.outputs[0],dot.inputs[0]); L.new(g.outputs['Normal'],dot.inputs[1])
    rub=math_('MULTIPLY',math_('MULTIPLY',math_('SUBTRACT',1,dot.outputs['Value']),9),step(noise_(14),.42,6,edge))
    bare=bare or tuple(min(1,v*2.2+.09) for v in col)
    c=over(c,bare,math_('MAXIMUM',scr,rub))
    ru=step(noise_(13),.54,11,rust)
    c=over(c,(.17,.052,.01),ru); c=over(c,(.05,.018,.005),math_('MULTIPLY',ru,step(noise_(45),.5,7,1)))
    c=over(c,(.028,.019,.01),math_('MULTIPLY',dirt,.9))
    sep=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'],sep.inputs[0])
    du=math_('MULTIPLY',math_('MULTIPLY',math_('MAXIMUM',sep.outputs['Z'],0),step(noise_(2.6),.45,4,dust)),step(noise_(60,detail=2),.4,4,1))
    du=math_('ADD',du,step(noise_(90,detail=1),.66,9,dust))
    c=over(c,(.3,.23,.14),du); L.new(c,b.inputs['Base Color'])
    matte=math_('MAXIMUM',math_('MAXIMUM',ru,dirt),du)
    r=math_('ADD',math_('ADD',rough,math_('MULTIPLY',matte,.4)),math_('MULTIPLY',math_('SUBTRACT',noise_(8),.5,False),.45,False)); L.new(r,b.inputs['Roughness'])
    L.new(math_('MULTIPLY',metal,math_('SUBTRACT',1,math_('MAXIMUM',matte,0))),b.inputs['Metallic'])
    h=math_('SUBTRACT',math_('ADD',noise_(38),math_('MULTIPLY',ru,.5),False),math_('MULTIPLY',scr,.6),False)
    k=N.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; k.inputs['Distance'].default_value=.018; L.new(h,k.inputs['Height']); L.new(k.outputs[0],b.inputs['Normal'])
    return m
def _uv(o,uvs):
    lay=o.data.uv_layers.new(name='UVMap').data
    for li,l in enumerate(o.data.loops): lay[li].uv=uvs[l.vertex_index]
    return o
def _paper(w,h,m,lift=.02,seed=2,n=24,name='sheet'):
    """A creased paper or rag lying flat, centred on the origin, its corners curling up."""
    rnd=Vector((seed*3.1,seed*1.7,0)); V=[]; U=[]; F=[]
    for j in range(n+1):
        for i in range(n+1):
            u,v=i/n,j/n; x,y=(u-.5)*w,(v-.5)*h
            z=lift*abs(noise.noise(Vector((u*3,v*3,0))+rnd))*1.6+lift*((2*u-1)**6+(2*v-1)**6)*.5
            V.append((x,y,z)); U.append((u,v))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
    return _uv(mesh(name,V,F,m),U)
def _rag(x,y,z,m,r=.14,seed=4,h=.07):
    """A crumpled cleaning rag."""
    rnd=Vector((seed,seed*2.3,0)); V=[]; F=[]; nr,na=14,48
    V.append((x,y,z+h))
    for j in range(1,nr+1):
        t=j/nr
        for i in range(na):
            a=2*math.pi*i/na; q=r*t*(1+.45*noise.noise(Vector((math.cos(a)*1.7,math.sin(a)*1.7,0))+rnd))
            p=Vector((math.cos(a)*q*1.25,math.sin(a)*q,0))
            zz=h*(1-t*t)*(1+1.3*noise.noise(p*19+rnd))+.022*noise.noise(p*42+rnd)*(1-t*.3)
            V.append((x+p.x,y+p.y,z+max(.003,zz)))
    for i in range(na): F.append((0,1+i,1+(i+1)%na))
    for j in range(nr-1):
        for i in range(na): a=1+j*na+i; c=1+j*na+(i+1)%na; F.append((a,a+na,c+na,c))
    return mesh('rag',V,F,m,False)
def _scatter(parts,seed,move=.008,turn=1.6):
    """Nothing in a used kit lies quite straight."""
    rnd=random.Random(seed)
    P=[v.co for o in parts for v in o.data.vertices]; c=Vector([(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in range(3)])
    M=Matrix.Translation((rnd.uniform(-move,move),rnd.uniform(-move,move),0))@Matrix.Translation(c)@Matrix.Rotation(math.radians(rnd.uniform(-turn,turn)),4,'Z')@Matrix.Translation(-c)
    for o in parts: o.data.transform(M)
    return parts
def _rod(x0,x1,y,z,r,m,n=32):
    b=min(r*.5,.008)
    o=_turn([(0,0),(r-b,0),(r,b),(r,x1-x0-b),(r-b,x1-x0),(0,x1-x0)],m,n)
    return _move(o,Matrix.Translation((x0,y,z))@Matrix.Rotation(math.radians(90),4,'Y'))
def _bristles(x0,x1,y,z,r,m,count=900,seed=3):
    """Round bore brush: hairs standing out of a twisted wire core."""
    rnd=random.Random(seed); V=[]; F=[]
    for i in range(count):
        t=i/count; a=i*2.39996+rnd.uniform(-.5,.5); x=x0+(x1-x0)*t; q=r*rnd.uniform(.55,1.08)*min(1,.45+min(t,1-t)*7)
        d=Vector((rnd.uniform(-.45,.45),math.cos(a),math.sin(a))); p=Vector((x,y,z)); e=p+d*q; side=d.cross(Vector((0,.3,1))).normalized()*.0022
        b=len(V); V+=[p-side,p+side,e+side*.5,e-side*.5]; F.append((b,b+1,b+2,b+3))
    return mesh('hairs',V,F,m,False)
def _brush(x0,x1,y,z,r,hair,metal,seed=3):
    return [_rod(x0-.09,x0,y,z,.022,metal),_rod(x0,x1+.02,y,z,.008,metal),_bristles(x0+.01,x1,y,z,r,hair,seed=seed)]
def _ferrule(x0,x1,y,z,r,body,end):
    """One section of a cleaning rod: tube with a threaded coupling at each end."""
    out=[_rod(x0+.07,x1-.07,y,z,r,body),_rod(x0,x0+.07,y,z,r*1.35,end),_rod(x1-.07,x1,y,z,r*.75,end)]
    for k in range(4): out.append(_rod(x1-.062+k*.015,x1-.055+k*.015,y,z,r*.95,end,20))
    return out
def _ring(w,d,r,n=8):
    p=[]
    for cx,cy,a0 in ((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for a in np.linspace(a0,a0+90,n): p.append((cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))))
    out=[]                                                                  # split the straight sides so they can sag
    for i,a in enumerate(p):
        b=p[(i+1)%len(p)]; k=max(1,int(math.dist(a,b)/.06))
        out+=[(a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k) for j in range(k)]
    return out
def _tray(W,D,H,outer,inner,r=.09,wall=.05,sag=0.):
    """One open tin or case: rounded corners, rolled rim, its own lining. sag makes it soft like canvas."""
    base=_ring(W,D,r); n=len(base)
    def loop(ins,z):
        out=[]
        for x,y in base:
            x*=1-2*ins/W; y*=1-2*ins/D
            k=sag*noise.noise(Vector((x*4,y*4,z*9))); out.append((x*(1+k*.3),y*(1+k),z*(1+k*(z>.02))))
        return out
    def shell(prof,m,cap_last,name):
        V=[]; F=[]
        for ins,z in prof: V+=loop(ins,z)
        for j in range(len(prof)-1):
            for i in range(n): a=j*n+i; b=j*n+(i+1)%n; F.append((a,b,b+n,a+n))
        F.append(tuple((len(prof)-1)*n+i for i in range(n)) if cap_last else tuple(range(n))[::-1])
        o=mesh(name,V,F,m); o.data.set_sharp_from_angle(angle=math.radians(50)); return o
    out=shell([(.035,0),(.008,.012),(0,.035),(0,H-.015),(-.006,H),(0,H+.014),(wall*.35,H+.018),(wall*.7,H+.008)],outer,False,'tin')
    lin=shell([(wall*.7,H+.008),(wall,H-.012),(wall+.004,.06),(wall+.02,.045)],inner,True,'lining')
    return [out,lin]
def _cloth(w,d,h,m,seed):
    """A folded soft cloth."""
    o=_rbox(w,d,h,min(h*.48,.03),m); bm=bmesh.new(); bm.from_mesh(o.data)
    for _ in range(3): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.035],cuts=1)
    rnd=Vector((seed*2.7,seed,0))
    for v in bm.verts:
        p=v.co.copy(); t=max(0,p.z/h)
        v.co.z+=t*(.028*noise.noise(p*11+rnd)+.012*noise.noise(p*31+rnd)); v.co.x+=.014*noise.noise(p*14+rnd); v.co.y+=.014*noise.noise(p*17-rnd)
    bm.to_mesh(o.data); bm.free(); return o
def _at(objs,x,y,z,a=0.):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(a),4,'Z')
    for o in objs: o.data.transform(M)
    return objs
def _thin(x0,x1,y,z,r,body,end,tip=None):
    """A thin rod with a ferrule at each end and a joint in the middle."""
    out=[_rod(x0+.05,x1-.05,y,z,r,body),_rod(x0,x0+.09,y,z,r*1.5,end),_rod(x1-.09,x1,y,z,r*1.4,tip or end),_rod((x0+x1)/2-.02,(x0+x1)/2+.02,y,z,r*1.3,end)]
    out+=[_rod(x1-.075+k*.016,x1-.067+k*.016,y,z,r*1.65,end,16) for k in range(4)]
    return out
def _jag(x,y,z,m,length=.2,r=.026):
    """A brass jag or adapter: stepped and grooved."""
    o=_turn([(0,0),(r*.6,0),(r*.6,length*.18),(r,length*.2),(r,length*.42),(r*.7,length*.45),(r*.9,length*.48),(r*.7,length*.51),(r*.9,length*.54),(r*.7,length*.57),(r*.85,length*.6),(r*.55,length*.78),(r*.25,length),(0,length)],m,24)
    return [_move(o,Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(90),4,'Y'))]
def _bore(x0,x1,y,z,r,hair,metal,seed):
    return [_rod(x0-.1,x0,y,z,.02,metal),_rod(x0-.035,x0,y,z,.029,metal),_rod(x0,x1+.02,y,z,.007,metal),_bristles(x0+.006,x1,y,z,r,hair,1100,seed)]
def _mats(lining):
    M=dict(tin=_worn('tin',(.013,.014,.015),.3,.55,.45,0,.55,1.,.25,.2,(.3,.24,.15)),lining=_worn('lining',lining,.85,0,.4,0,0,0,.25,.6),
        steel=_worn('steel',(.36,.36,.35),.3,1.,.4,.08,.5,.4,.12),brass=_worn('brass',(.52,.34,.1),.3,1.,.55,0,.5,.4,.12),
        copper=_worn('copper',(.42,.17,.055),.42,.9,.45,0,0,0,.12),black=_worn('black',(.014,.014,.015),.42,.1,.3,0,.4,.6,.2),
        dark=_worn('darkhair',(.035,.03,.025),.45,.4,.4,0,0,0,.15),band=_worn('band',(.012,.012,.012),.75,0,.3,0,.3,.6,.4,.8))
    return M
def _c(name,col,seed=0): return _worn(name,col,.9,0,.55,0,0,0,.2,1.)

def cleaning_kit_p():
    M=_mats((.012,.03,.045)); s,b=M['steel'],M['brass']; blue=_worn('bluegrip',(.015,.05,.12),.36,.2,.35,0,.5,.8,.2)
    W,D,H=1.95,.46,.13; out=_tray(W,D,H,M['tin'],M['lining']); z=.075
    out+=_scatter(_thin(-.86,.72,.14,z,.012,b,b),1,.004,.4)+_scatter(_thin(-.7,.84,.092,z+.012,.012,b,s),2,.004,.5)
    out+=_scatter(_thin(-.55,.6,.035,z,.013,s,b),3,.004,.7)
    out+=[_rod(-.62,-.2,-.035,z+.02,.032,blue),_rod(-.66,-.62,-.035,z+.02,.025,b),_rod(-.2,-.14,-.035,z+.02,.024,b),_rod(-.14,.14,-.035,z+.02,.012,s)]
    out+=_at([_cloth(.33,.17,.055,_c('leather',(.11,.05,.025)),4)],.37,-.02,z-.02,-4)
    out.append(_move(_turn([(0,0),(.035,.005),(.048,.035),(.046,.09),(.025,.12),(0,.122)],_c('mop',(.55,.52,.44)),32),Matrix.Translation((-.06,-.11,z+.02))@Matrix.Rotation(math.radians(90),4,'Y')))
    out+=_jag(.06,-.11,z+.02,b,.2,.018)
    out+=_bore(-.72,-.45,-.13,z+.02,.048,M['dark'],b,3)+_bore(-.33,-.14,-.14,z+.015,.04,M['dark'],b,9)
    for k in range(2): out+=_scatter(_jag(.3+k*.27,-.145,z,b,.22,.022),10+k,.008,5)
    for x in (-.45,.45): out.append(_rbox(.13,.035,.055,.012,b,(x,-D/2-.012,H-.07)))
    return out

def cleaning_kit_s():
    M=_mats((.015,.018,.016)); s,b=M['steel'],M['brass']; green=_c('green',(.045,.09,.045))
    W,D,H=1.95,.5,.13; out=_tray(W,D,H,M['tin'],M['lining']); z=.07
    out+=_scatter(_thin(-.86,.8,.155,z,.015,M['black'],b),1,.004,.4)+_scatter(_thin(-.82,.55,.095,z,.012,s,b),2,.004,.6)
    out+=_at([_cloth(.36,.2,.07,green,1)],.06,.015,z-.025,6)+_at([_cloth(.3,.19,.05,green,2)],-.14,-.075,z-.03,-9)
    out+=_at([_cloth(.19,.15,.085,green,3)],.56,.09,z-.02,4)+_at([_cloth(.24,.12,.09,_c('felt',(.06,.12,.07)),5)],-.7,-.11,z-.02,5)
    out.append(_move(_turn([(0,0),(.065,0),(.07,.015),(.07,.05),(.05,.062),(0,.062)],s,40),Matrix.Translation((.34,.08,z))))
    out+=_jag(.58,.02,z+.03,b,.3,.034)+_jag(.35,-.02,z+.02,s,.2,.02)
    out+=_bore(-.46,-.22,-.155,z+.025,.052,M['copper'],b,4)+_bore(-.02,.22,-.15,z+.025,.052,M['copper'],b,7)
    for k in range(3): out+=_scatter(_jag(.36+k*.17,-.14+k*.012,z,b,.15,.02),20+k,.012,9)
    out+=_scatter(_thin(-.5,.42,-.085,z+.04,.01,b,b),6,.006,2)
    for x in (-.45,.45): out.append(_rbox(.13,.035,.055,.012,M['black'],(x,-D/2-.012,H-.07)))
    return out

def o_cleaning():
    M=_mats((.012,.018,.04)); s,b=M['steel'],M['brass']; red=_c('maroon',(.12,.022,.018))
    W,D,H=1.7,.8,.17; out=_tray(W,D,H,M['tin'],M['lining']); z=.075
    for k,(x0,x1,y,m) in enumerate(((-.76,.34,.31,s),(-.74,.2,.25,s),(-.72,.1,.19,s),(-.7,-.04,.125,b))):
        out+=_scatter(_thin(x0,x1,y,z+.02,.013,m,b if k%2 else s),k,.004,.8)
    out+=_at([_cloth(.55,.34,.07,red,1)],.34,.1,z-.02,-3)+_at([_cloth(.5,.3,.06,red,2)],.36,.12,z+.035,2)
    out+=_bore(-.55,-.26,-.05,z+.04,.07,_c('redhair',(.16,.03,.02)),b,3)+_scatter(_thin(-.76,-.1,.04,z,.012,b,s),7,.005,1.5)
    milk=_worn('bottle',(.6,.62,.62),.28,0,.25,0,.3,0,.2,.15); bs=next(n for n in milk.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); bs.inputs['Transmission Weight'].default_value=.6
    for k,(x,y,ln,r) in enumerate(((-.2,-.17,.5,.085),(.12,-.28,.44,.072))):
        o=_turn([(0,0),(r*.85,0),(r,r*.3),(r,ln*.68),(r*.45,ln*.82),(r*.4,ln*.86),(0,ln*.86)],milk,48)
        c=_turn([(0,ln*.85),(r*.5,ln*.85),(r*.52,ln*.99),(r*.44,ln),(0,ln)],_c('cap%d'%k,((.02,.04,.14),(.5,.5,.48))[k]),24)
        out+=_at([_move(v,Matrix.Translation((0,0,z-.02+r))@Matrix.Rotation(math.radians(90),4,'Y')) for v in (o,c)],x,y,0,(5,-3)[k])
    for k in range(3): out+=_scatter(_jag(-.74+k*.03,-.13-k*.085,z,b,.22,.022),10+k,.01,6)
    out+=_scatter(_bore(.55,.74,-.19,z+.02,.035,M['dark'],b,11),12,.01,5)+_scatter(_jag(.56,-.3,z,b,.2,.02),13,.01,6)
    for x in (-.5,0,.5): out.append(_rbox(.11,.04,.06,.012,M['black'],(x,-D/2-.015,H-.08)))
    return out

def cleaning_kit_r7():
    M=_mats((.012,.012,.013)); s,b=M['steel'],M['brass']; grey=_c('grey',(.17,.17,.15)); wood=_worn('wood',(.13,.055,.022),.4,0,.45,0,.5,.5,.15)
    W,D,H=1.5,.92,.26; out=_tray(W,D,H,M['tin'],M['lining'],.1,.06); z=.15
    out.append(_rbox(W-.13,D-.13,.08,.01,M['lining'],(0,0,.045)))                  # packed bed, the tools lie high
    rnd=random.Random(17); y=.33; k=0
    while y>-.33:                                                                   # rows of tools side by side
        x=-.63+rnd.uniform(0,.08)
        while x<.45:
            ln=rnd.uniform(.24,.62); ln=min(ln,.63-x); m=rnd.choice((b,b,s,b,wood,s)); zz=z+rnd.uniform(-.012,.02); r=rnd.uniform(.015,.028)
            if k%3==0: out+=_jag(x,y,zz,m,ln,r*1.2)
            elif k%3==1: out+=_thin(x,x+ln,y,zz,r*.6,m,b)
            else: out+=[_rod(x,x+ln*.6,y,zz,r,m),_rod(x+ln*.6,x+ln,y,zz,r*.55,s),_rod(x+ln*.55,x+ln*.62,y,zz,r*1.15,b)]
            x+=ln+rnd.uniform(.01,.05); k+=1
        y-=rnd.uniform(.055,.07)
    out+=_at([_cloth(.3,.24,.05,grey,1)],-.2,.16,z+.012,28)+_at([_cloth(.26,.2,.05,grey,2)],.5,.26,z+.01,-8)
    out+=_bore(-.46,-.3,-.27,z+.04,.04,M['copper'],b,5)
    for x in (-.31,.27): out.append(_rbox(.075,D-.07,.02,.008,M['band'],(x,0,z+.075)))
    for x in (-.31,.27): out+=[_rbox(.11,.05,.03,.01,s,(x,sy*(D/2-.035),H+.005)) for sy in (-1,1)]
    out+=_bake([tube([Vector((-.3,-D/2,H-.1)),Vector((-.26,-D/2-.09,H-.11)),Vector((0,-D/2-.11,H-.11)),Vector((.26,-D/2-.09,H-.11)),Vector((.3,-D/2,H-.1))],.03,.03,M['black'])])
    for x in (-.31,.31): out.append(_rbox(.075,.04,.09,.012,s,(x,-D/2-.012,H-.145)))
    out.append(_rbox(.14,.05,.09,.015,b,(.55,-D/2-.018,H-.11)))
    return out

def ramrod_tool():
    M=_mats((.012,.012,.012)); s,b=M['steel'],M['brass']
    canvas=_worn('canvas',(.06,.058,.04),.92,0,.7,0,0,.7,.3,1.,(.2,.18,.12)); flap=_worn('canvas2',(.14,.12,.08),.92,0,.6,0,0,.5,.25,1.)
    wood=_worn('wood',(.2,.075,.025),.42,0,.5,0,.6,.6,.12,.5,(.42,.24,.1)); blue=_c('navy',(.014,.026,.07))
    iron=_worn('iron',(.07,.07,.072),.38,.9,.45,.12,.6,.7,.15)
    W,D,H=2.3,.42,.12; out=_tray(W,D,H,canvas,M['lining'],.14,.055,.09); z=.085
    for k,(y,dx) in enumerate(((.075,0),(-.005,.03),(-.085,-.02))):
        m=wood if k<2 else blue
        rod=[_rod(-.92+dx,.86+dx,y,z,.027,m),_rod(-1.04+dx,-.86+dx,y,z,.034,iron),_rod(.8+dx,1.02+dx,y,z,.034,iron),_rod(-.3+dx,-.26+dx,y,z,.031,iron)]
        rod+=[_rod(.84+dx+i*.028,.853+dx+i*.028,y,z,.04,iron,20) for i in range(6)]
        out+=_scatter(rod,k,.004,.5)
    out+=_at([_cloth(.68,.11,.085,blue,1)],-.55,.135,.05,1)+_at([_cloth(.4,.2,.07,blue,2)],.48,-.03,z-.005,-3)
    out+=_at([_cloth(.5,D-.02,.05,flap,3)],-.02,0,z+.02,2)
    out.append(_rbox(.07,D+.03,.03,.01,canvas,(.17,0,z+.055)))
    for i in range(46):                                                           # stitching along the hem
        x=-1.05+i*.0467
        for y in (-D/2+.022,D/2-.022): out.append(_rbox(.024,.007,.008,.003,flap,(x,y,H+.016),seg=1))
    return out
REMADE.update({f.__name__:f for f in (cleaning_kit_p,cleaning_kit_s,cleaning_kit_r7,ramrod_tool,o_cleaning)})
