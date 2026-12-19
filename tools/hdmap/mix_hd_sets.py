"""Build the HD map package that ships: the old maps (HD-Map 0.2.4) with a share of the full polish (HD-Map 0.3.0).
Run with -B from the workspace root: mix_hd_sets.py <strength 0..1> <new package name> [map...]

Expand accepted 0.3 (2026-12-19, example_strength.py). Level 0 is old + strength * (new - old). Each smaller level is the same
mix of the averaged new map and the old map with skipped pixels, which is what the game shows without mip levels: plain
averaged levels would be the full polish when zoomed out. Colours are weighted by opacity, because the two packages hold
different colours under transparent pixels. Then import_maps.py copies the package into src/70 and src/71."""
import shutil, sys
from build_hd_sets import root, cache, averaged, write, Image, np
Image.MAX_IMAGE_PIXELS = None
OLD, NEW = (root / 'reports' / p for p in ('HD-Map-0.2.4', 'HD-Map-0.3.0'))

def skip(a, n):
    """Level n as the game samples it from the full picture: the 2x2 pixels at each centre, colours times opacity."""
    k = 2 ** n; c = k // 2
    total = 0
    for y in (c - 1, c):
        for x in (c - 1, c): total = total + weighted(a[y::k, x::k])
    return total / 4

def weighted(a):
    a = a.astype('f')
    a[:, :, :3] *= a[:, :, 3:] / 255
    return a

def mix(old, new, s):
    """old: colours times opacity; new: plain RGBA uint8, its colours also fill what is transparent in both."""
    m = s * weighted(new) + (1 - s) * old
    alpha = m[:, :, 3:]
    rgb = np.where(alpha > .5, m[:, :, :3] * 255 / np.maximum(alpha, .5), new[:, :, :3])
    return np.clip(np.dstack([rgb, alpha]) + .5, 0, 255).astype('uint8')

def load(path):
    with Image.open(path) as im: return np.array(im.convert('RGBA'))

def render(rel, layout, s):
    sub = f'Sharp - {layout} - Clouds/gamedata/textures'
    old, levels = load(OLD / sub / rel), averaged(load(NEW / sub / rel))
    assert old.shape == levels[0].shape, rel
    first = np.empty_like(old)
    for y in range(0, len(old), 1024):
        first[y:y + 1024] = mix(weighted(old[y:y + 1024]), levels[0][y:y + 1024], s)
    write([first] + [mix(skip(old, n), new, s) for n, new in enumerate(levels) if n], out / sub / rel)
    print(layout, rel, old.shape, flush=True)

if __name__ == '__main__':
    strength, out = float(sys.argv[1]), root / 'reports' / sys.argv[2]
    assert out not in (OLD, NEW), 'choose a new package name'
    cache.mkdir(exist_ok=True, parents=True)
    top = NEW / 'Sharp - Default - Clouds/gamedata/textures'
    for rel in sorted(p.relative_to(top) for p in top.rglob('*.dds')):
        if sys.argv[3:] and rel.stem not in sys.argv[3:]: continue
        render(rel, 'Default', strength)
        if rel.stem == 'map_y04_pole': render(rel, 'Redux', strength)
        else:
            src, dst = (out / f'Sharp - {t} - Clouds/gamedata/textures' / rel for t in ('Default', 'Redux'))
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
