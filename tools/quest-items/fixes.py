"""Expand's review of the item pictures (2026-12-15): more own models, PDA screens, glass, wear list.
exec'd by items.py and other.py (items.py: after remade.py, whose helpers the models use)."""
import bpy,math,random
import numpy as np
from mathutils import Vector,Matrix,noise

def screen(k,fx0,fx1,fy0,fy1,size=(384,576)):
    """A lit, glossy screen over the model's scratched one. fx, fy: its edges as shares of the model's width and length from the
    centre (the model lies flat, long side along Y)."""
    P=[v.co for o in k for v in o.data.vertices]; lo=Vector(map(min,zip(*P))); hi=Vector(map(max,zip(*P))); c=(lo+hi)/2; d=hi-lo
    x0,x1,y0,y1=c.x+fx0*d.x,c.x+fx1*d.x,c.y+fy0*d.y,c.y+fy1*d.y
    near=[v.z for v in P if x0<v.x<x1 and y0<v.y<y1]; z=(max(near) if near else hi.z)+.002*d.y
    w,h=size; r=np.random.RandomState(4); y,x=np.mgrid[0:h,0:w].astype(float)
    g=r.rand(10,8); Y=y/h*8.999; X=x/w*6.999; iy,ix=Y.astype(int),X.astype(int); ty,tx=Y-iy,X-ix
    land=(g[iy,ix]*(1-tx)+g[iy,ix+1]*tx)*(1-ty)+(g[iy+1,ix]*(1-tx)+g[iy+1,ix+1]*tx)*ty
    a=np.zeros((h,w,3))+(.012,.04,.034); a*=(.6+.9*land)[...,None]
    def paint(where,col): a[where]=col
    paint((np.abs((land*9)%1-.5)>.47),(.05,.19,.12))                       # contour lines of the map
    paint(((x%64<1.5)|(y%64<1.5)),(.03,.1,.075))
    paint(y<h*.07,(.03,.12,.09)); paint(y>h*.86,(.015,.06,.05))
    for i in range(7):                                                      # header and message lines as bars
        yy=h*(.885+.015*i); xx=w*.06
        while i<6 and i%2==0 and xx<w*(.5+.4*r.rand()):
            n=r.randint(8,30); paint((np.abs(y-yy)<3)&(x>xx)&(x<xx+n),(.25,.7,.45)); xx+=n+9
    paint((np.abs(y-h*.035)<5)&(x>w*.06)&(x<w*.34),(.3,.75,.5)); paint((np.abs(y-h*.035)<5)&(x>w*.8)&(x<w*.94),(.3,.75,.5))
    for px,py,col,rad in ((.34,.4,(.9,.75,.2),9),(.66,.27,(.9,.2,.12),8),(.56,.66,(.3,.85,.95),8),(.22,.7,(.9,.2,.12),8)):
        q=np.hypot(x-w*px,y-h*py); paint(q<rad,col); paint(np.abs(q-rad*2.1)<1.6,col)
    img=bpy.data.images.new('screen',w,h,alpha=True); img.pixels.foreach_set(np.dstack([a[::-1],np.ones((h,w))]).astype(np.float32).ravel()); img.pack()
    m=bpy.data.materials.new('screen'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); t=N.new('ShaderNodeTexImage'); t.image=img
    b.inputs['Base Color'].default_value=(.004,.006,.006,1); b.inputs['Roughness'].default_value=.07
    L.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.85
    me=bpy.data.meshes.new('screen'); me.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)]); me.materials.append(m)
    uv=me.uv_layers.new(name='UVMap').data
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): uv[i].uv=q
    o=bpy.data.objects.new('screen',me); bpy.context.collection.objects.link(o); return k+[o]
SCREENS={'device_pda_1':(-.38,.399,-.275,.409),'pda':(-.404,.406,-.352,.389)}

def glass(k):
    """Darker, shinier glass."""
    for m in {s.material for o in k for s in o.material_slots}:
        N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); q=b.inputs['Base Color'].links
        if q:
            h=N.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=.55; h.inputs['Saturation'].default_value=1.1
            L.new(q[0].from_socket,h.inputs['Color']); L.new(h.outputs[0],b.inputs['Base Color'])
        for l in list(b.inputs['Roughness'].links): L.remove(l)
        b.inputs['Roughness'].default_value=.06; b.inputs['Specular IOR Level'].default_value=.9
        b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.04

# --- own models (helpers of remade.py) ------------------------------------------
def drug_sleepingpills(): return _blister(5,2,'tablet',((.36,.4,.55),),(.3,.32))
def antibio_chlor(): return _blister(2,1,'capsule',((.02,.3,.32),(.015,.025,.14)),(.42,.66))

def joint():
    """An unlit hand-rolled cigarette: wrinkled paper cone, cardboard filter, the tip twisted shut."""
    paper=_pbr('paper',(.62,.58,.47),.75,0,.9,22); card=_pbr('card',(.36,.23,.11),.8,0,.4,60); seam=_pbr('seam',(.5,.46,.36),.8)
    n,k=64,70; V=[]; F=[]
    for i in range(k):
        t=i/(k-1); z=-.8+1.6*t; R=.062+.062*t
        if t>.93: R*=1-(t-.93)/.07*.75
        for j in range(n):
            a=2*math.pi*j/n; q=R*(1+.07*noise.noise(Vector((math.cos(a)*2.4,math.sin(a)*2.4,z*4)))*min(1,t*6))
            if t>.93: a+=(t-.93)*38; q*=1+.28*math.sin(a*5)*(t-.93)/.07
            V.append((q*math.cos(a),q*math.sin(a),z))
    for i in range(k-1):
        for j in range(n): p=i*n+j; s=i*n+(j+1)%n; F.append((p,s,s+n,p+n))
    out=[mesh('roll',V,F,paper)]
    out.append(_turn([(0,-.8),(.05,-.8),(.063,-.79),(.0645,-.5),(.066,-.49)],card,n))
    out+=_bake([tube([Vector((.072,0,-.45)),Vector((.1,.02,.2)),Vector((.118,0,.66))],.006,.006,seam),
        tube([Vector((0,0,.79)),Vector((.02,.015,.86)),Vector((-.01,.04,.9))],.014,.004,paper)])
    R=Matrix.Translation((0,0,.125))@Matrix.Rotation(math.radians(90),4,'Y')
    return [_move(o,R) for o in out]

def mirror():
    """An inspection mirror: chrome-rimmed round glass on a bent steel stem with a knurled grip."""
    chrome=_pbr('chrome',(.72,.74,.78),.2,1.); glass_=_pbr('glass',(.82,.9,.98),.11,1.); grip=_pbr('grip',(.3,.31,.33),.38,1.,.5,80)
    out=[_move(_turn([(0,0),(.3,0),(.34,.02),(.345,.06),(.325,.085),(.3,.075),(.29,.055)],chrome,96),Matrix.Translation((-.72,0,0))),
        _move(_turn([(0,.066),(.295,.062)],glass_,96),Matrix.Translation((-.72,0,0)))]
    out+=_bake([tube([Vector((-.4,0,.045)),Vector((-.24,0,.09)),Vector((-.05,0,.1)),Vector((.3,0,.1))],.036,.036,chrome)])
    R=Matrix.Translation((0,0,.1))@Matrix.Rotation(math.radians(90),4,'Y')
    out.append(_move(_turn([(0,.24),(.06,.25),(.085,.3),(.085,1.0),(.065,1.03),(0,1.04)],grip,48),R))
    for z in (.34,.4,.46,.86,.92): out.append(_move(_turn([(.083,z),(.097,z+.012),(.097,z+.028),(.083,z+.04)],chrome,48),R))
    return out

def marijuana():
    """Dried buds, shown in a zip bag (items.py packs them like a mutant part)."""
    rnd=random.Random(11); out=[]
    greens=[_pbr('bud%d'%i,c,.8,0,1.,55) for i,c in enumerate(((.07,.15,.02),(.13,.24,.04),(.04,.09,.015),(.2,.28,.07)))]
    hair=_pbr('hair',(.45,.17,.02),.7)
    def ball(p,r,m):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=(0,0,0)); o=bpy.context.object
        for v in o.data.vertices: v.co=v.co*(1+noise.noise(v.co*55+Vector(p)*9)*.6)+Vector(p)
        o.data.materials.append(m); out.append(o)
    for cx,cy,ang,lx,ly in ((-.3,.08,35,.3,.17),(.22,-.05,-20,.34,.19),(.02,.24,80,.2,.13),(-.05,-.22,10,.18,.11)):
        R=Matrix.Rotation(math.radians(ang),3,'Z')
        for i in range(210):
            u=rnd.uniform(-1,1); a=rnd.uniform(0,6.283); w=(1-u*u)**.5*(.55+.45*rnd.random())
            d=R@Vector((u*lx,math.cos(a)*w*ly,0)); p=(cx+d.x,cy+d.y,.1+math.sin(a)*w*ly*.6)
            ball(p,rnd.uniform(.022,.045),greens[rnd.randrange(4)])
            if i%6==0: out.extend(_bake([tube([Vector(p),Vector(p)+Vector((rnd.uniform(-.06,.06),rnd.uniform(-.06,.06),.07))],.006,.002,hair)]))
    return out

REMADE.update({f.__name__:f for f in (drug_sleepingpills,antibio_chlor,joint,mirror,marijuana)})

# items with use marks (Expand's red crosses, the journals and the upgrade kits): wear, dust, paper
WEAR={n:.7 for n in ('beans','cooking','e_syringe','grease','gun_oil','gun_oil_ru_d','hand_rolling_tobacco','itm_advancedkit','jar','morphine',
    'swiss_knife','tomato','tushonka','vodka_quality','water_drink')}
# Expand's review of HPIO 0.7.7: these looked too new (more), these too worn (less)
WEAR.update({n:1.35 for n in ('caffeine','duct_tape','fieldcooker','grease','gun_oil','gun_oil_ru','mirror','sewing_kit_a',
    'sewing_kit_b','sewing_kit_h','solvent','stimpack')})
WEAR.update({'hand_rolling_tobacco':.4,'morphine':.35})
WEAR['stimpack']=2.4; DUST={n:1.1 for n,w in WEAR.items() if w>1}; DUST.update({'stimpack':1.8,'hand_rolling_tobacco':.4,'morphine':.35})
# Expand's review of HPIO 0.7.8: 40% less wear on these (the sausage: its casing() strength in review.py)
for n in ('caffeine','stimpack','gun_oil_ru','sewing_kit_a','sewing_kit_b','sewing_kit_h','solvent'):
    WEAR[n]*=.6; DUST[n]*=.6
for n in ('duct_tape','grease'):                  # red crosses: 70% less than in HPIO 0.7.8
    WEAR[n]*=.3; DUST[n]*=.3
PAPER={'porn':1.7,'porn2':1.7,'cards':1.2}
