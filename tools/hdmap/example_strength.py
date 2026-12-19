"""Example sheets of the HD map polish at a chosen strength; writes no maps. Run with -B from the workspace root:
example_strength.py <strength 0..1> <out> [case...]

Columns: current maps (HD-Map 0.2.4), the example, the full polish (HD-Map 0.3.0, rejected by Expand as too strong).
Strength scales everything: pixels are old + strength * (new - old); each smaller mip level is the same mix of the averaged new
map and the old map with skipped pixels (what the game shows without mip levels). mix_hd_sets.py builds the maps the same way."""
import sys
from pathlib import Path
import numpy as np, cv2 as cv
from PIL import Image, ImageDraw
from compare_game_view import CASES
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[4] / 'reports'
OLD, NEW = (ROOT / p / 'Sharp - Default - Clouds/gamedata/textures' for p in ('HD-Map-0.2.4', 'HD-Map-0.3.0'))
SIZE = 640

def sample(a, n, zoom):
    g = np.arange(SIZE, dtype='f') * zoom
    x, y = np.meshgrid((g + .5) / 2 ** n - .5, (g + .5) / 2 ** n - .5)
    return cv.remap(a, x, y, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)

def average(a, n):
    for _ in range(n): a = cv.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv.INTER_AREA)
    return a

def skip(a, n):
    """Level n as the game would sample it from the full picture: the 2x2 pixels at each centre."""
    if not n: return a
    k = 2 ** n; c = k // 2
    return (a[c - 1::k, c - 1::k] + a[c::k, c - 1::k] + a[c - 1::k, c::k] + a[c::k, c::k]) / 4

def mixed(old, new, s, zoom):
    level = max(0., np.log2(zoom) - 1)   # r__tf_mipbias -1
    lo = int(level); f = level - lo
    def at(n): return sample(s * average(new, n) + (1 - s) * skip(old, n), n, zoom)
    return at(lo) * (1 - f) + (at(lo + 1) * f if f else 0)

if __name__ == '__main__':
    s, out = float(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for case in sys.argv[3:] or ('deadcity_near', 'pripyat_near', 'bar_far', 'escape_far', 'global_near'):
        key, fx, fy, zoom = CASES[case]
        crops = []
        for p in (OLD, NEW):
            im = Image.open(p / (key + '.dds')).convert('RGBA')
            x, y = int(fx * im.width) // 16 * 16, int(fy * im.height) // 16 * 16
            n = int(np.ceil(SIZE * zoom / 16) + 2) * 16
            a = np.asarray(im.crop((x, y, x + n, y + n))).astype('f')
            crops.append(np.dstack([a[:, :, :3] * (a[:, :, 3:] / 255) + 18 * (1 - a[:, :, 3:] / 255)]))
        old, new = crops
        views = [sample(old, 0, zoom), mixed(old, new, s, zoom), mixed(old, new, 1, zoom)]
        sheet = Image.fromarray(np.clip(np.hstack(views) + .5, 0, 255).astype('uint8'))
        d = ImageDraw.Draw(sheet)
        for i, t in enumerate(('CURRENT', f'EXAMPLE {s:.0%}', 'REJECTED 100%')): d.text((i * SIZE + 8, 6), f'{t}  {case}', fill='#ffd060')
        sheet.save(out / (case + '.png'))
