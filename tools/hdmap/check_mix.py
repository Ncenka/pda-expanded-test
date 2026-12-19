"""Checks a mixed HD map package from the real DDS files. Run with -B from the workspace root: check_mix.py <strength> <package name> [sheets out]

Every map and level: decodes, has the old size, and is old + strength * (full polish - old) apart from BC7 loss. With <sheets out>:
the cases of compare_game_view.py as the game draws them from the written levels (current | new)."""
import io, sys
from pathlib import Path
import numpy as np, cv2 as cv
from PIL import Image, ImageDraw
from build_hd_sets import root, averaged
from mix_hd_sets import OLD, NEW, load, mix, skip, weighted
from compare_game_view import CASES
Image.MAX_IMAGE_PIXELS = None
SIZE = 640

def levels(path):
    data = path.read_bytes()
    h, w, n = (int.from_bytes(data[i:i + 4], 'little') for i in (12, 16, 28))
    at = 148
    for i in range(max(n, 1)):
        head = bytearray(data[:148])
        head[12:16] = (h >> i).to_bytes(4, 'little'); head[16:20] = (w >> i).to_bytes(4, 'little'); head[28:32] = (1).to_bytes(4, 'little')
        size = (h >> i) * (w >> i)
        yield np.array(Image.open(io.BytesIO(bytes(head) + data[at:at + size])).convert('RGBA'))
        at += size
    assert at == len(data), path

def view(lv, fx, fy, zoom):
    h, w = lv[0].shape[:2]
    level = min(max(0., np.log2(zoom) - 1), len(lv) - 1)   # r__tf_mipbias -1
    lo = int(level); s = 0
    for n, part in ((lo, 1 - level + lo), (lo + 1, level - lo)):
        if not part: continue
        g = np.arange(SIZE, dtype='f') * zoom
        x, y = np.meshgrid((g + int(fx * w) + .5) / 2 ** n - .5, (g + int(fy * h) + .5) / 2 ** n - .5)
        s = s + part * cv.remap(lv[n], x.astype('f'), y.astype('f'), cv.INTER_LINEAR).astype('f')
    k = s[:, :, 3:] / 255
    return np.clip(s[:, :, :3] * k + 18 * (1 - k) + .5, 0, 255).astype('uint8')

if __name__ == '__main__':
    strength, pack = float(sys.argv[1]), root / 'reports' / sys.argv[2]
    files = sorted(pack.glob('Sharp*/**/*.dds'))
    for f in files:
        rel = f.relative_to(pack)
        if 'Redux' in rel.parts[0] and f.stem != 'map_y04_pole': continue
        got, old, new = list(levels(f)), load(OLD / rel), averaged(load(NEW / rel))
        assert len(got) == len(new) and got[0].shape == old.shape, rel
        errors = []
        for n in range(len(got)):
            a = old if n else old[:2048, :2048]
            want = mix(skip(a, n) if n else weighted(a), new[n][:2048, :2048] if not n else new[n], strength)
            have = got[n][:2048, :2048] if not n else got[n]
            errors.append(np.abs(weighted(have) - weighted(want)).mean())
        print(f'{rel.parts[0]:26} {f.stem:24} mean error per level: {" ".join(f"{e:.1f}" for e in errors)}', flush=True)
    print(len(files), 'files')
    if sys.argv[3:]:
        out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
        cases = [(c, *CASES[c], 'Default') for c in CASES] + [('redux_pole_near', *CASES['pole_near'], 'Redux'), ('redux_pole_far', 'map/map_y04_pole', 0, .1, 4.5, 'Redux')]
        for case, key, fx, fy, zoom, layout in cases:
            sub = f'Sharp - {layout} - Clouds/gamedata/textures/{key}.dds'
            sheet = Image.fromarray(np.hstack([view(list(levels(p / sub)), fx, fy, zoom) for p in (OLD, pack)]))
            d = ImageDraw.Draw(sheet)
            for i, t in enumerate(('CURRENT', f'NEW {strength:.0%}')): d.text((i * SIZE + 8, 6), f'{t}  {case}, zoom {zoom}', fill='#ffd060')
            sheet.save(out / (case + '.png'))
