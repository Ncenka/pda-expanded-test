# Draws the pieces of the frames for PDA contacts' / encyclopedia pictures (white, tinted in game):
# a solid pixel and the bevelled corners (line + fill) of the bottom-right and top-left corner.
# The script taskboard_icon_frames.script assembles them around a picture of any size.
# Run from anywhere: python tools/make_pda_frames.py   (writes into src/04 Icon frames)
# Preview of the assembled frames on test pictures: python tools/make_pda_frames.py preview  (reports/pda_frames.png)
import math, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'src', '04 Icon frames', 'gamedata', 'textures', 'ui')
LINE = 1                  # UI units, the line width; must match LINE in the script
BX, BY = 7, 10            # bevel size in UI units, must match the script
DX, DY, SS = 2, 1.5, 8    # texture pixels per UI unit, supersampling

def piece(name, polys):
    size = (round(BX * DX), round(BY * DY))
    mask = Image.new('L', (size[0] * SS, size[1] * SS), 0)
    d = ImageDraw.Draw(mask)
    for pts in polys:
        d.polygon([(x * DX * SS, y * DY * SS) for x, y in pts], fill=255)
    img = Image.new('RGBA', size, (255, 255, 255, 0))
    img.putalpha(mask.resize(size, Image.BOX))
    img.save(os.path.join(OUT, name + '.dds'))

def band(sign):
    # diagonal from (BX,0) to (0,BY); sign +1 shifts it toward the top-left, -1 toward the bottom-right
    n = math.hypot(BX, BY)
    nx, ny = -BY / n * sign * LINE, -BX / n * sign * LINE
    far = 3                # runs past the box on both ends: the box clips it
    dx, dy = -BX / n, BY / n
    a = (BX - dx * far, 0 - dy * far)
    b = (0 + dx * far, BY + dy * far)
    return [a, b, (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)]

def make():
    px = Image.new('RGBA', (4, 4), (255, 255, 255, 255))
    px.save(os.path.join(OUT, 'hpio_px.dds'))
    piece('hpio_bevel_br_line', [band(+1)])
    piece('hpio_bevel_br_fill', [[(BX, 0), (BX, BY), (0, BY)]])
    piece('hpio_bevel_tl_line', [band(-1)])
    piece('hpio_bevel_tl_fill', [[(0, 0), (BX, 0), (0, BY)]])

if __name__ == '__main__':
    make()
    print('written to', os.path.normpath(OUT))
