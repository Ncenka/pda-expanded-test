"""Before/after sheets as the game draws the maps. Run with -B: compare_game_view.py <old textures> <new textures> <out> [case...]

Each sheet: left = old, right = new. "zoom" is texture pixels per screen pixel: the game samples the file bilinearly, from the
mip level it picks with r__tf_mipbias -1 (the GAMMA setting); a file without mip levels is always sampled at full size."""
import sys
from pathlib import Path
import numpy as np, cv2 as cv
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
CASES = {
    'bar_near': ('map/map_l05_bar', .45, .5, 1), 'bar_far': ('map/map_l05_bar', 0, .1, 2.6),
    'agroprom_near': ('map/map_agroprom', .45, .45, 1), 'agroprom_far': ('map/map_agroprom', .05, .1, 4.5),
    'escape_far': ('map/map_escape', 0, .1, 2.6), 'pole_near': ('map/map_y04_pole', .4, .4, 1),
    'deadcity_near': ('map/map_l09_deadcity', .45, .45, 1), 'pripyat_near': ('map/map_pripyat', .45, .45, 1),
    'zaton_near': ('map/map_zaton', .45, .45, 1), 'radar_mid': ('map/map_l10_radar', .3, .3, 2),
    'global_near': ('ui/ui_global_map', .5, .6, 1), 'global_mid': ('ui/ui_global_map', .3, .4, 4),
    'global_far': ('ui/ui_global_map', 0, .3, 9.2),
}
SIZE = 880

def load(path):
    mips = int.from_bytes(path.read_bytes()[28:32], 'little')
    im = np.array(Image.open(path).convert('RGBA')).astype('uint8')
    return im, mips

def view(path, fx, fy, zoom):
    im, mips = load(path)
    level = min(max(0., np.log2(zoom) - 1), mips - 1)
    h, w = im.shape[:2]
    def sample(n):
        a = im
        for _ in range(n): a = cv.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv.INTER_AREA)
        g = np.arange(SIZE, dtype='f') * zoom
        x, y = np.meshgrid((g + fx * w + .5) / 2 ** n - .5, (g + fy * h + .5) / 2 ** n - .5)
        x, y = x.astype('f'), y.astype('f')
        out = [cv.remap(a[:, :, c], x, y, cv.INTER_LINEAR) for c in range(4)]
        return np.dstack(out).astype('f')
    # remap takes images up to 32767 px, so the 16384 px global map fits
    lo = int(level)
    s = sample(lo)
    if level > lo: s = s * (1 - level + lo) + sample(lo + 1) * (level - lo)
    k = s[:, :, 3:] / 255
    return np.clip(s[:, :, :3] * k + 18 * (1 - k) + .5, 0, 255).astype('uint8')

if __name__ == '__main__':
    old, new, out = map(Path, sys.argv[1:4])
    for case in sys.argv[4:] or CASES:
        key, fx, fy, zoom = CASES[case]
        pair = [view(p / (key + '.dds'), fx, fy, zoom) for p in (old, new)]
        sheet = Image.fromarray(np.hstack(pair))
        d = ImageDraw.Draw(sheet)
        for i, t in enumerate(('BEFORE', 'AFTER')): d.text((i * SIZE + 8, 6), f'{t}  {case}, zoom {zoom}', fill='#ffd060')
        sheet.save(out / (case + '.png'))
