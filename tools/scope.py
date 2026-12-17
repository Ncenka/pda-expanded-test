# Draws the scope reticle shown over a kill target's face: python tools/scope.py [out.dds]
# The reticle of HD PDA Notification Icons' sniper picture (its tools/compose.py), coordinates on its 664 x 376
# canvas, moved down so the aim point (tip of the top chevron) is in the middle of the task picture. solid white over a
# soft shadow; the script sets the opacity (MCM, default 60 %). Texture: 2x the task icon (83 x 60 units).
# The sniper task picture (tools/compose.py) bakes in this same texture at 60 %.
import os, sys
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), '..', 'src', '06 Kill target crosshair', 'gamedata', 'textures', 'ui', 'qip_scope.dds')
W, H, SS = 664, 376, 8
AIM = (332, 86)                  # aim point of the source reticle
DY = H / 2 - AIM[1]              # moves it to the middle of the canvas

def scope(size=(166, 120), alpha=1.0, shadow=.58):
    mask = Image.new('L', (size[0] * SS, size[1] * SS), 0)
    d = ImageDraw.Draw(mask)
    def line(w, *p):   # w is in canvas units
        d.line([(x / W * size[0] * SS, (y + DY) / H * size[1] * SS) for x, y in p], fill=255,
               width=round(w * size[0] / W * SS), joint='curve')
    for side in (-1, 1):
        line(6, (332 + side * 146, 86), (332 + side * 262, 86))
        for n in range(7):
            x = 332 + side * (38 + n * 16); line(6, (x, 86), (x, 116 if n % 2 == 0 else 104))
    for y, a, h, w in ((86, 24, 24, 6), (134, 17, 16, 4), (176, 17, 16, 4), (218, 17, 16, 4)):
        line(w, (332 - a, y + h), (332, y), (332 + a, y + h))
    line(3, *[((1 - t) ** 2 * 92 + 2 * t * (1 - t) * 232 + t * t * 308,
               (1 - t) ** 2 * 298 + 2 * t * (1 - t) * 262 + t * t * 150) for t in (i / 59 for i in range(60))])
    line(5, (332, 220), (332, 376))  # the post runs off the bottom edge
    m = mask.resize(size, Image.BOX)
    under = Image.new('RGBA', size, (0, 0, 0, 0))
    under.putalpha(m.filter(ImageFilter.GaussianBlur(1)).point(lambda v: round(v * shadow)))
    top = Image.new('RGBA', size, (226, 228, 225, 0))
    top.putalpha(m.point(lambda v: round(v * alpha)))
    return Image.alpha_composite(under, top)

# PDA notifications fade their children by replacing the texture alpha (engine, CUIColorAnimConrollerContainer), so the
# script can't set the opacity there: copies with the opacity baked in, qip_scope_<percent>.dds, 20 to 90 in steps of 10
# (100 is qip_scope.dds). zzz_quest_item_pictures_scope.script picks the nearest one.
STEPS = range(20, 100, 10)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        scope().save(sys.argv[1])
    else:
        im = scope()
        im.save(OUT)
        for pct in STEPS:
            v = im.copy()
            v.putalpha(im.getchannel('A').point(lambda a: round(a * pct / 100)))
            v.save(OUT.replace('.dds', '_%d.dds' % pct))

