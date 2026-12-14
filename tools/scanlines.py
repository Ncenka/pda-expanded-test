# Builds the FOMOD option "Scanlines and softer colours": python tools/scanlines.py
# The two picture sheets (01, 02) with the look of the KVMA Portraits Overhaul portraits (scanlines, less saturation),
# same names and layout, so they replace the sheets of parts 01 and 02. Run again after either sheet changes.
import io, os, re
import numpy as np
from PIL import Image

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
OUT = os.path.join(SRC, '09 Scanline style', 'gamedata', 'textures', 'ui')
SHEETS = [('01 HD pictures', 'ui_hdpni_icons', 'zzzz_hdpni_icons'),
          ('02 Quest item pictures', 'ui_qip_icons', 'zzzz_qip_icons')]
SATURATION = .65   # KVMA's portraits are duller than these pictures
STRENGTH = .075    # brightness of a light / dark line: 1 +- STRENGTH
LINES = 43.5       # line pairs per picture height, as in KVMA (2 rows of an 87 px portrait), so it looks alike on screen
GUTTER = 2         # repeated edge texels round every picture in the sheets

# the DXT1 encoder of HD PDA Icons
pack = open(os.path.join(SRC, '..', '..', 'hd-pda-notification-icons', 'tools', 'pack.py'), encoding='utf-8').read()
ns = {'np': np}
exec(pack[pack.index('def bc1'):pack.index('if __name__')], ns)

def rows(height, total):
    """Brightness of each texel row of a picture `height` tall, lines averaged over the row."""
    y = np.arange(total)[:, None] - GUTTER + (np.arange(16) + .5) / 16
    return 1 + STRENGTH * np.where((y * LINES / height) % 1 < .5, 1, -1).mean(1)

def style(rgb, height):
    """The effect on one picture (float RGB with its gutter rows)."""
    luma = (rgb @ [.299, .587, .114])[..., None]
    return np.clip((luma + (rgb - luma) * SATURATION) * rows(height, len(rgb))[:, None, None], 0, 255)

def sheet(folder, name, descr):
    data = os.path.join(SRC, folder, 'gamedata')
    a = np.array(Image.open(os.path.join(data, 'textures', 'ui', name + '.dds')).convert('RGB'))
    out = a.astype(np.float64)
    xml = open(os.path.join(data, 'configs', 'ui', 'textures_descr', descr + '.xml'), encoding='utf-8').read()
    for r in sorted(set(re.findall(r'x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"', xml))):
        x, y, w, h = map(int, r)
        box = slice(y - GUTTER, y + h + GUTTER), slice(x - GUTTER, x + w + GUTTER)
        out[box] = style(a[box].astype(np.float64), h)
    dds = ns['bc1'](out.round().astype(np.uint8))
    open(os.path.join(OUT, name + '.dds'), 'wb').write(dds)
    print(name, Image.open(io.BytesIO(dds)).size)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for s in SHEETS:
        sheet(*s)
