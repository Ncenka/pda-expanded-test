"""The compass of storyline tasks (vanilla id ui_iconsTotal_storyline, until 2.1.6 the game's own 83x47 picture). A worn field compass
after the game's picture: deep dull case, yellowed dial with four letters, black-tipped red and blue needle, dark rusty ground, hard light.
The dial is drawn from coordinates, the case is our own model, rendered in Blender (Expand, 2026-12-18: the drawn one was too cartoony; then: less detail, still not cartoony).
python tools/story_compass.py -> reports/pda-hd/render/comp/ui_iconsTotal_storyline.png (664x376); then tools/put_picture.py."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..').replace('\\', '/')
WORK = ROOT + '/reports/pda-hd/render/'; CARD, DIRT, RAW = (WORK + f'tex/compass_{n}.png' for n in ('card', 'glass', 'raw'))
OUT = WORK + 'comp/ui_iconsTotal_storyline.png'
BLENDER = ROOT + '/external/blender/blender.exe'
NEEDLE = 62          # degrees to the left of north, as in the old picture
try:
    import bpy
except ImportError:
    bpy = None

def textures():
    """The dial (with its stains) and the dirt of the glass."""
    import cv2, numpy as np
    from PIL import Image, ImageDraw, ImageFont
    N, S = 2048, 2; n = N * S; c, r = n / 2, n / 2
    rng = np.random.default_rng(11)
    def noise(size, n=N):
        k = max(2, int(n / size)); return cv2.resize(rng.random((k, k)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    def cloud(size): return sum(noise(size / 2 ** i) * .5 ** i for i in range(6)) / 1.97
    im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im)
    red = Image.new('L', (n, n), 0); dr = ImageDraw.Draw(red)
    pt = lambda deg, q: (c + math.sin(math.radians(deg)) * q * r, c - math.cos(math.radians(deg)) * q * r)
    for k in range(0, 120, 5):
        big = k % 10 == 0
        d.line([pt(k * 3, .82 if big else .86), pt(k * 3, .93)], fill=255, width=(26 if big else 13) * S)
    for q, w in ((.945, 9),):
        d.ellipse([c - q * r, c - q * r, c + q * r, c + q * r], outline=255, width=w * S)
    for k, t in enumerate('NESW'):
        f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', int(.30 * r))
        g = Image.new('L', (n // 4, n // 4), 0); ImageDraw.Draw(g).text((n // 8, n // 8), t, font=f, fill=255, anchor='mm')
        g = g.rotate(-k * 90, Image.BICUBIC); x, y = pt(k * 90, .60)                  # the letters stand on the circle
        (red if k == 0 else im).paste(255, (int(x - n / 8), int(y - n / 8)), g)
    ink, red = (np.asarray(q.resize((N, N), Image.BOX), np.float32) / 255 for q in (im, red))
    yy, xx = np.mgrid[-1:1:N * 1j, -1:1:N * 1j].astype(np.float32); rad = np.hypot(xx, yy)
    worn = np.clip((cloud(260) - .25) * 5, .7, 1) * np.clip((noise(7) * .6 + noise(22) * .4 - .1) * 5, .8, 1)   # rubbed print
    stain = np.clip((cloud(700) - .47) * 4, 0, 1)
    face = np.float32((188, 172, 120)) * (.80 + .4 * cloud(420))[..., None] * (.95 + .1 * noise(3))[..., None]
    def mix(a, col, m): return a * (1 - m[..., None]) + np.float32(col) * m[..., None]
    face = mix(face, (112, 82, 40), stain * .35)
    face = mix(face, (70, 52, 30), np.clip((rad - .70) / .3 + (cloud(200) - .5) * 1.2, 0, 1) ** 1.5 * .75)          # dirt creeps in from the edge
    face = mix(face, (22, 19, 17), ink * worn * .95); face = mix(face, (96, 24, 18), red * worn * .95)
    Image.fromarray(np.clip(face, 0, 255).astype(np.uint8)).save(CARD)
    g = np.clip((cloud(300) - .5) * 1.6, 0, 1) * .22 + np.clip((rad - .80) / .2, 0, 1) ** 2 * (.2 + .6 * cloud(120))   # dust on the glass
    s = Image.new('L', (N, N), 0); ds = ImageDraw.Draw(s)
    for _ in range(14):
        x, y, a = rng.uniform(0, N), rng.uniform(0, N), rng.normal(.6, .7); l = rng.exponential(150) + 25; b = rng.normal(0, .12)
        ds.line([(x + math.cos(a + b * t) * l * t, y + math.sin(a + b * t) * l * t) for t in np.linspace(0, 1, 12)], fill=int(rng.uniform(50, 210)), width=int(rng.choice([1, 2, 2, 3])))
    g = np.clip(g + np.asarray(s, np.float32) / 255 * .6 , 0, 1)
    Image.fromarray((g * 255).astype(np.uint8)).save(DIRT)

def scene():
    sys.path.insert(0, HERE); import blend_lib as B
    s = B.reset(); s.cycles.samples = 512; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    def lathe(name, prof, mat, seg=160):
        v = [(q * math.cos(2 * math.pi * k / seg), q * math.sin(2 * math.pi * k / seg), z) for k in range(seg) for q, z in prof]; m = len(prof)
        f = [(k * m + i, ((k + 1) % seg) * m + i, ((k + 1) % seg) * m + i + 1, k * m + i + 1) for k in range(seg) for i in range(m - 1)]
        return mesh(name, v, f, mat, True)
    def mesh(name, v, f, mat, smooth=False):
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        me.materials.append(mat)
        for p in me.polygons: p.use_smooth = smooth
        return o
    def mat(name, col, worn, metal, rough, scale=5., amount=.5, dirt=(.02, .014, .009)):
        """Paint or metal with bare worn edges, dirt in patches and small dents."""
        m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(q for q in N if q.type == 'BSDF_PRINCIPLED')
        tc = N.new('ShaderNodeTexCoord')
        def noise(sc, lo, hi, det=10):
            t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = det; L.new(tc.outputs['Object'], t.inputs['Vector'])
            r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi; L.new(t.outputs[0], r.inputs['Value']); return r.outputs[0]
        def mixc(fac, a, c):
            x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(fac, x.inputs['Factor'])
            for i, q in ((6, a), (7, c)):
                if isinstance(q, tuple): x.inputs[i].default_value = (*q, 1)
                else: L.new(q, x.inputs[i])
            return x.outputs[2]
        bev = N.new('ShaderNodeBevel'); bev.inputs['Radius'].default_value = .035; geo = N.new('ShaderNodeNewGeometry')
        dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L.new(bev.outputs[0], dot.inputs[0]); L.new(geo.outputs['Normal'], dot.inputs[1])
        e = N.new('ShaderNodeMapRange'); e.inputs['From Min'].default_value = .995; e.inputs['From Max'].default_value = .90; L.new(dot.outputs['Value'], e.inputs['Value'])
        edge = N.new('ShaderNodeMath'); edge.operation = 'MULTIPLY'; L.new(e.outputs[0], edge.inputs[0]); L.new(noise(scale, .30, .60, 3), edge.inputs[1])
        chips = N.new('ShaderNodeMath'); chips.operation = 'MAXIMUM'; L.new(edge.outputs[0], chips.inputs[0]); L.new(noise(scale * 1.7, .80 - amount * .1, .83 - amount * .1), chips.inputs[1])
        base = mixc(chips.outputs[0], col, worn); L.new(mixc(noise(scale * .5, .46, .85, 4), base, dirt), b.inputs['Base Color'])
        met = N.new('ShaderNodeMath'); met.operation = 'MAXIMUM'; met.inputs[0].default_value = metal; L.new(chips.outputs[0], met.inputs[1]); L.new(met.outputs[0], b.inputs['Metallic'])
        r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = rough - .12; r.inputs['To Max'].default_value = rough + .22; L.new(noise(scale * 4, .3, .7), r.inputs['Value']); L.new(r.outputs[0], b.inputs['Roughness'])
        bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .10; bump.inputs['Distance'].default_value = .006; L.new(noise(scale * 9, .2, .8), bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])
        return m
    case = mat('case', (.050, .054, .046), (.30, .28, .24), .15, .50)
    ring = mat('ring', (.105, .110, .092), (.42, .39, .32), .75, .42, 9, .35)
    brass = mat('brass', (.20, .13, .05), (.50, .36, .16), 1, .38, 14)
    lathe('case', [(0, 0), (1.22, 0), (1.31, .05), (1.335, .12), (1.335, .34), (1.31, .40), (1.25, .43), (1.22, .43), (1.205, .41)], case)
    lathe('ring', [(1.21, .40), (1.205, .445), (1.19, .46), (1.12, .47), (1.07, .455), (1.05, .43), (1.035, .30), (1.03, .13)], ring)
    def picture(path, data=True):
        i = bpy.data.images.load(path); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
    def disc(name, z, q, path, data):
        seg = 160; v = [(0, 0, z)] + [(q * math.cos(2 * math.pi * k / seg), q * math.sin(2 * math.pi * k / seg), z) for k in range(seg)]
        m = bpy.data.materials.new(name); m.use_nodes = True; o = mesh(name, v, [(0, k + 1, (k + 1) % seg + 1) for k in range(seg)], m)
        uv = o.data.uv_layers.new()
        for l in o.data.loops: x, y, _ = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = (.5 + x / q / 2, .5 + y / q / 2)
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = picture(path, data); return m, t
    m, t = disc('card', .14, 1.035, CARD, False); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
    m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7; b.inputs['Specular IOR Level'].default_value = .25
    # glass: clear, dust and scratches catch the light; no reflection (it made a white glint on the dial, Expand)
    m, t = disc('glass', .40, 1.05, DIRT, True); N, L = m.node_tree.nodes, m.node_tree.links; out = next(q for q in N if q.type == 'OUTPUT_MATERIAL')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.93, .94, .88, 1); di = N.new('ShaderNodeBsdfDiffuse'); di.inputs[0].default_value = (.42, .37, .28, 1)
    c = N.new('ShaderNodeMixShader')
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .55; L.new(t.outputs[0], k.inputs[0]); L.new(k.outputs[0], c.inputs[0]); L.new(tr.outputs[0], c.inputs[1]); L.new(di.outputs[0], c.inputs[2]); L.new(c.outputs[0], out.inputs['Surface'])
    # needle: a thin ridge, black ends, red north half and blue south half
    black = mat('black', (.012, .012, .012), (.16, .15, .13), .3, .45, 3, 0)
    for h, col in ((0, mat('red', (.27, .02, .013), (.20, .17, .14), .1, .5, 3, 0)), (180, mat('blue', (.02, .034, .15), (.20, .18, .16), .1, .5, 3, 0))):
        a = math.radians(90 + NEEDLE + h); ux, uy = math.cos(a), math.sin(a); p = lambda l, w, z: (ux * l - uy * w, uy * l + ux * w, z)
        w = lambda l: .105 * (1 - l / .84); z = .25
        for l0, l1, m in ((0, .56, col), (.56, .835, black)):
            mesh('needle', [p(l0, w(l0), z), p(l1, w(l1), z), p(l1, 0, z + .022), p(l0, 0, z + .022), p(l0, -w(l0), z), p(l1, -w(l1), z)], [(0, 3, 2, 1), (3, 4, 5, 2)], m)
    lathe('cap', [(.0001, .335), (.04, .33), (.075, .305), (.10, .27), (.105, .24), (.06, .14)], brass, 48)
    g = B.surface('mtl/mtl_rust_dark', 9., dark=.7); g.rotation_euler = (0, 0, math.radians(24))
    B.light('AREA', (-2.6, 2.2, 5.4), 560, 1.0, (1, .94, .83)); B.light('AREA', (4, -2, 3), 70, 3, (.6, .72, .88)); B.light('AREA', (.5, 5, 2.2), 70, 2, (.8, .88, 1))
    B.world((.35, .40, .45), .22)
    c = B.camera((.25, -3.1, 5.2), (.02, -.06, .2), 60); c.rotation_euler.rotate_axis('Z', math.radians(-5))
    B.render(RAW, 1328, 752)

def finish():
    import cv2, numpy as np
    o = cv2.imread(RAW).astype(np.float32) / 255; h, w = o.shape[:2]
    luma = (o @ np.float32([.114, .587, .299]))[..., None]; o = luma + (o - luma) * .88
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; o *= (1 - .45 * np.clip((x * x * 1.1 + y * y * .6) / 1.7, 0, 1) ** 1.2)[..., None]
    o = cv2.resize(o, (664, 376), interpolation=cv2.INTER_AREA)
    o += (o - cv2.GaussianBlur(o, (0, 0), 1.2)) * .5
    o += np.random.default_rng(3).normal(0, .018, (376, 664, 1))
    cv2.imwrite(OUT, (np.clip(o, 0, 1) * 255).round().astype(np.uint8))

if bpy: scene()
else:
    import subprocess
    textures()
    subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__)], check=True, stdout=subprocess.DEVNULL if '-q' in sys.argv else None)
    finish()
