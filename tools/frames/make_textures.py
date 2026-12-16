# Draws the frame overlay textures (white, tinted in game). Run from anywhere: python tools/make_textures.py
import math, os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', '04 Icon frames', 'gamedata', 'textures', 'ui')
PAD, LINE = 1, 1                  # UI units: overlay overhang, line width
BX, BY = 7, 10                    # bevel size in UI units (about equal on a 16:9 screen)
DX, DY, SS = 2, 1.5, 8            # texture pixels per UI unit, supersampling

def save(name, w, h, polys):   # w, h: overlay size in UI units
    size = (round(w * DX), round(h * DY))
    mask = Image.new('L', (size[0] * SS, size[1] * SS), 0)
    draw = ImageDraw.Draw(mask)
    for pts, value in polys:
        draw.polygon([(x * DX * SS, y * DY * SS) for x, y in pts], fill=value)
    img = Image.new('RGBA', size, (255, 255, 255, 0))
    img.putalpha(mask.resize(size, Image.BOX))
    img.save(os.path.join(OUT, name + '.dds'))

# kind, icon size in UI units, overhang, bevel. The news icon is at its list's left edge (anything outside is
# clipped), so its frame has no overhang; 37 x 29 is that icon at the usual scale on 16:9.
for kind, iw, ih, pad, bx, by in (('npc', 60, 60, PAD, BX, BY), ('task', 83, 60, PAD, BX, BY), ('news', 37, 29, 0, 5, 6)):
    w, h = iw + 2 * pad, ih + 2 * pad
    outer = [(0, 0), (w, 0), (w, h - by), (w - bx, h), (0, h)]
    c = by * w + bx * (h - by) - LINE * math.hypot(bx, by)   # inner bevel line: by*x + bx*y = c
    inner = [(LINE, LINE), (w - LINE, LINE), (w - LINE, (c - by * (w - LINE)) / bx),
             ((c - bx * (h - LINE)) / by, h - LINE), (LINE, h - LINE)]
    save('tbif_%s_line' % kind, w, h, [(outer, 255), (inner, 0)])
    save('tbif_%s_corner' % kind, w, h, [([(w, h - by), (w, h), (w - bx, h)], 255)])
