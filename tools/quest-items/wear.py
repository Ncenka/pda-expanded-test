"""Use marks laid over any model's own materials (Expand, 2026-12-15): dust on top, grime, fine scratches, small dents,
and blood for faction patches and pelts. Procedural, in units of the item's size. exec'd by items.py, batch.py, held.py."""
import bpy,random
from mathutils import Vector

def age(objs,wear=1.,blood=0.,dust=1.,paper=False,seed='w',dry=0.):
    """wear: scratches, grime, dents (1 = used but whole); paper: creases, yellow stains and rubbed spots instead of dents."""
    P=[v.co for o in objs for v in o.data.vertices]
    lo=Vector(map(min,zip(*P))); hi=Vector(map(max,zip(*P))); size=max(hi-lo); r=random.Random('age'+seed)
    off=Vector((r.uniform(0,40),r.uniform(0,40),r.uniform(0,40)))
    done=set()
    for m in [s.material for o in objs for s in o.material_slots]:
        if not m or m.name in done: continue
        done.add(m.name); _age(m,size,off,wear,blood,dust,paper,dry)

def _age(m,size,off,wear,blood,dust,paper,dry):
    N=m.node_tree.nodes; L=m.node_tree.links
    b=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
    if not b: return                                        # clear plastic and lit parts stay clean
    def node(kind,**inputs):
        n=N.new(kind)
        for k,v in inputs.items():
            sock=n.inputs[int(k[1:])] if k[0]=='i' and k[1:].isdigit() else n.inputs[k]
            if hasattr(v,'is_output'): L.new(v,sock)
            else: sock.default_value=v
        return n
    def math_(op,a,c=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,c)):
            if v is None: continue
            if hasattr(v,'is_output'): L.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    def ramp(v,a,c):                                        # 0 at a, 1 at c
        n=N.new('ShaderNodeMapRange'); n.clamp=True; n.inputs['From Min'].default_value=a; n.inputs['From Max'].default_value=c
        L.new(v,n.inputs['Value']); return n.outputs[0]
    geo=N.new('ShaderNodeNewGeometry')
    pos=node('ShaderNodeVectorMath'); pos.operation='SCALE'; L.new(geo.outputs['Position'],pos.inputs[0]); pos.inputs['Scale'].default_value=1/size
    add=N.new('ShaderNodeVectorMath'); L.new(pos.outputs[0],add.inputs[0]); add.inputs[1].default_value=off; p=add.outputs[0]
    def noise(scale,detail=4,rough=.6,vec=None):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough
        L.new(vec or p,n.inputs['Vector']); return n.outputs['Fac']
    def streaks(angle,scale,thin):
        k=N.new('ShaderNodeMapping'); k.inputs['Rotation'].default_value=(.4,.3,angle); L.new(p,k.inputs['Vector'])
        s=N.new('ShaderNodeVectorMath'); s.operation='MULTIPLY'; L.new(k.outputs[0],s.inputs[0]); s.inputs[1].default_value=(3,90,30)
        line=ramp(noise(scale,1,.4,s.outputs[0]),thin,thin+.05)
        return math_('MULTIPLY',line,ramp(noise(5,2),.45,.6))
    link=b.inputs['Base Color'].links
    if link: col=link[0].from_socket
    else: c=N.new('ShaderNodeRGB'); c.outputs[0].default_value=b.inputs['Base Color'].default_value; col=c.outputs[0]
    def over(col,new,fac,kind='MIX'):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=kind
        if hasattr(fac,'is_output'): L.new(fac,x.inputs['Factor'])
        else: x.inputs['Factor'].default_value=fac
        L.new(col,x.inputs[6])
        if hasattr(new,'is_output'): L.new(new,x.inputs[7])
        else: x.inputs[7].default_value=(*new,1)
        return x.outputs[2]
    rl=b.inputs['Roughness'].links
    if rl: rough=rl[0].from_socket
    else: v=N.new('ShaderNodeValue'); v.outputs[0].default_value=b.inputs['Roughness'].default_value; rough=v.outputs[0]
    def rmix(rough,value,fac): return math_('ADD',math_('MULTIPLY',rough,math_('SUBTRACT',1,fac)),math_('MULTIPLY',fac,value))
    height=None
    if wear>0:
        grime=math_('MULTIPLY',ramp(noise(3.5,6,.65),.48,.7),min(1,.45*wear))
        col=over(col,(.32,.22,.11) if paper else (.3,.25,.18),grime,'MULTIPLY')
        fade=math_('MULTIPLY',ramp(noise(7,5,.7),.56,.68),min(1,.3*wear))           # rubbed, paler spots
        light=over(col,(.62,.55,.42) if paper else (.33,.3,.26),.65)
        col=over(col,light,fade)
        scr=math_('MAXIMUM',streaks(.5,1.6,.64),streaks(2.1,2.3,.66))
        if paper: scr=math_('MAXIMUM',scr,math_('MAXIMUM',streaks(1.57,.6,.66),streaks(0,.5,.68)))
        col=over(col,(.62,.58,.5) if paper else (.42,.4,.36),math_('MULTIPLY',scr,min(1,(.7 if paper else .36)*wear)))
        rough=rmix(rough,.75,math_('MAXIMUM',grime,fade))
        dents=ramp(noise(9,1,.3),.6,.75)
        height=math_('ADD',math_('MULTIPLY',dents,0 if paper else -.5*wear),math_('MULTIPLY',scr,-.2*wear))
    if dust>0:
        up=node('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'],up.inputs[0])
        d=math_('MULTIPLY',math_('MULTIPLY',ramp(up.outputs['Z'],.2,.95),ramp(noise(4,7,.7),.42,.72)),min(1,.5*dust))
        speck=math_('MULTIPLY',ramp(noise(75,2,.5),.62,.7),min(1,.25*dust))
        d=math_('MAXIMUM',d,speck)
        col=over(col,(.27,.22,.15),d); rough=rmix(rough,.95,d)
    if blood>0:
        w=N.new('ShaderNodeVectorMath'); w.operation='ADD'; L.new(p,w.inputs[0])
        n3=N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=9; L.new(p,n3.inputs['Vector'])
        k=N.new('ShaderNodeVectorMath'); k.operation='SCALE'; L.new(n3.outputs['Color'],k.inputs[0]); k.inputs['Scale'].default_value=.16; L.new(k.outputs[0],w.inputs[1])
        blot=ramp(noise(3.2,5,.62,w.outputs[0]),.585,.63)
        vor=N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value=22; L.new(w.outputs[0],vor.inputs['Vector'])
        drops=math_('MULTIPLY',math_('SUBTRACT',1,ramp(vor.outputs['Distance'],.16,.26)),ramp(noise(4,3,.6),.5,.62))
        s=math_('MINIMUM',math_('MAXIMUM',blot,drops),1)
        dark=ramp(noise(14,3),.4,.65)
        mix_=lambda a,c: tuple(x+(y-x)*dry for x,y in zip(a,c))          # dry: blood that has turned brown-black in the air
        red=over(over(col,mix_((.2,.004,.002),(.085,.006,.003)),.92),mix_((.045,.001,.001),(.026,.002,.001)),math_('MULTIPLY',dark,.75))
        col=over(col,red,math_('MULTIPLY',s,min(1,.95*blood)))
        rough=rmix(rough,.28+.14*dry,s)
    L.new(col,b.inputs['Base Color']); L.new(rough,b.inputs['Roughness'])
    if height is not None:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.02*size
        L.new(height,bp.inputs['Height'])
        nl=b.inputs['Normal'].links
        if nl: L.new(nl[0].from_socket,bp.inputs['Normal'])
        L.new(bp.outputs[0],b.inputs['Normal'])
