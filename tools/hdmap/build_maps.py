"""HD Map: GAMMA's ground detail, AI upscaled, in the colours and with the clouds of IL BetterMaps Grey.

    python tools/hdmap/build_maps.py [name ...] [--png]     names: map_l07_military, ui_global_map, meadow; none = all

Sources are read only: GAMMA's maps (mod 358), the IL BetterMaps archive unpacked by 7-Zip into reports/hdmap/il, and
the Meadow map of Redux X Meadow. Work files go to reports/hdmap. --png stops before the DDS files.
The small video model keeps the grain of the ground; realesrgan-x4plus smears it (Expand disliked that)."""
import glob, os, subprocess, sys
import numpy as np, cv2
from PIL import Image
from weather import weather

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(HERE + '/../../src')
ROOT = os.path.abspath(HERE + '/../../../..')
WORK = ROOT + '/reports/hdmap/'
IL = WORK + 'il/gamedata/textures/'
ARCHIVE = r'D:\Gamma Files\Mods\IL_BetterMaps_Grey_1.0.7z'
GAMMA = 'F:/GAMMA/mods/358- Global Map Rework - DeadEnvoy/gamedata/textures/'
MEADOW = 'F:/GAMMA/mods/S.T.A.L.K.E.R. Anomaly Redux X Meadow update 1.6 PBR2/gamedata/textures/map/map_y04_pole.dds.OLD'
ESR = ROOT + '/external/realesrgan/'
TEXCONV = ROOT + '/tools/texmerge/third_party/atak/bin/texconv.exe'
NARROW = {'map_escape', 'map_l04_darkvalley', 'map_l05_bar', 'map_l06_rostok', 'map_limansk'}
SIZES = {'map_aes_1': (2048, 1024), 'map_aes_2': (2048, 1024), 'map_hospital': (1024, 2048), 'ui_global_map': (8192, 16384),
         **{n: (2048, 4096) for n in NARROW}}

GRAIN = 0.25       # share of the source's own fine grain mixed back into the AI picture
TONE_BLUR = 28     # px at 4096: lightness coarser than this comes from IL, finer from GAMMA
COLOR_BLUR = 4     # px at 4096: the same for colour
CLOUD = (5, 15)    # lightness above GAMMA's where IL's clouds start / fully cover the ground
STRIP, PAD = 2048, 256


def blur(x, s):
    return cv2.GaussianBlur(x, (0, 0), s)


def lab(rgb):
    return cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def rgb8(l):
    return (np.clip(cv2.cvtColor(l, cv2.COLOR_LAB2RGB), 0, 1) * 255 + .5).astype(np.uint8)


def resize(a, size):
    if (a.shape[1], a.shape[0]) == size:
        return a
    return cv2.resize(a, size, interpolation=cv2.INTER_AREA if size[0] < a.shape[1] else cv2.INTER_CUBIC)


def strips(h):
    for y in range(0, h, STRIP):
        a, b = max(0, y - PAD), min(h, y + STRIP + PAD)
        yield a, b, y, min(h, y + STRIP)


def upscaled(rgb, size, name):
    """rgb at size: the picture itself when it is big enough, else 2x AI with the source grain mixed back"""
    if size[0] <= rgb.shape[1]:
        return resize(rgb, size)
    assert size[0] == rgb.shape[1] * 2, (name, rgb.shape, size)
    a, b = WORK + 'up/in_%s.png' % name, WORK + 'up/%s.png' % name
    if not os.path.exists(b):
        os.makedirs(WORK + 'up', exist_ok=True)
        out = np.zeros((size[1], size[0], 3), np.uint8)
        for y0, y1, y, ye in strips(rgb.shape[0]):     # pieces keep the tool's memory small
            Image.fromarray(rgb[y0:y1]).save(a)
            subprocess.run([ESR + 'realesrgan-ncnn-vulkan.exe', '-i', a, '-o', b, '-n', 'realesr-animevideov3', '-s', '2',
                            '-t', '128', '-j', '1:1:1', '-m', ESR + 'models'], check=True, capture_output=True)
            out[2 * y:2 * ye] = np.array(Image.open(b).convert('RGB'))[2 * (y - y0):2 * (ye - y0)]
        os.remove(a)
        Image.fromarray(out).save(b, compress_level=1)
    ai, plain = np.array(Image.open(b)), resize(rgb, size)
    for y0, y1, y, ye in strips(size[1]):
        p = plain[y0:y1].astype(np.float32)
        plain[y:ye] = np.clip(ai[y0:y1] + GRAIN * (p - blur(p, 2.5)), 0, 255)[y - y0:ye - y0]
    return plain


_veg = None


def vegetation():
    """Lab tile of overgrown ground (young forest of GAMMA's Agroprom map), toned down like the maps"""
    global _veg
    if _veg is None:
        rgb, _ = load(GAMMA + 'map/map_agroprom.dds')
        rgb = rgb[700:1220, 250:770]
        v = lab(rgb)
        v[..., 0] *= 30 / v[..., 0].mean()
        v[..., 0] = np.clip(30 + (v[..., 0] - 30) * .6, 12, 40)
        v[..., 1:] *= .7
        _veg = v
    return _veg


def compose(ground, il, scale, y0, grain):
    """Lab strip: ground detail of GAMMA on the tone and colour of IL, weathered paving, IL's clouds on top"""
    g, i = lab(ground), lab(il)
    tone, hue = TONE_BLUR * scale, max(COLOR_BLUR * scale, 1)
    gl, il_l = blur(g[..., 0], tone), blur(i[..., 0], tone)
    gain = np.clip((il_l + 4) / (gl + 4), .65, 1)        # a darker place gets less contrast, as IL has
    gain *= np.clip(1 - (il_l - gl - 2) / 20, .2, 1)     # thin cloud veils the ground
    out = i.copy()
    out[..., 0] = il_l + (g[..., 0] - gl) * gain
    for c in (1, 2):
        out[..., c] = blur(i[..., c], hue)
    over = blur(i[..., 0] - g[..., 0], tone * .5)
    m = np.clip((over - CLOUD[0]) / (CLOUD[1] - CLOUD[0]), 0, 1)
    m = (m * m * (3 - 2 * m))[..., None]
    keep = 1 - np.clip(blur(m[..., 0], 20 * (grain or 1)) * 4, 0, 1)
    out = out * (1 - m) + i * m
    return rgb8(weather(out, y0, grain, vegetation(), keep) if grain else out)


def load(path):
    a = np.array(Image.open(path).convert('RGBA'))
    return a[..., :3], a[..., 3]


def build(name):
    sub = 'ui/' if name.startswith('ui_') else 'map/'
    size = SIZES.get(name, (4096, 4096))
    rgb, alpha = load(GAMMA + sub + name + '.dds')
    ground = upscaled(rgb, size, name)
    il, _ = load(IL + sub + name + '.dds')
    scale = size[0] / (4096 if size[0] > 2048 or name not in NARROW else 2048)
    if name == 'map_hospital' or name.startswith('map_aes'):
        scale = .5
    il = resize(il, size)
    out = np.zeros_like(ground)
    for y0, y1, y, ye in strips(size[1]):
        out[y:ye] = compose(ground[y0:y1], il[y0:y1], scale, y0, 0 if sub == 'ui/' else size[0] / (2048 if name in NARROW or size[0] <= 2048 else 4096))[y - y0:ye - y0]
    if alpha.min() < 255 and not sub == 'ui/':
        return np.dstack([out, resize(alpha, size)])
    return out


def build_meadow():
    """the Meadow of Redux X Meadow, toned like the IL maps (was mods/meadow-grey-pda-map/tools/build_map.py)"""
    quant, tone, chroma, red, darken = [.5, 5, 25, 50, 75, 95, 99.5], .75, .75, .45, .9
    px = []
    for p in sorted(glob.glob(IL + 'map/map_*.dds')):
        rgb, alpha = load(p)
        px.append(lab(rgb[::8, ::8][alpha[::8, ::8] > 250][None])[0])
    ref = np.concatenate(px)
    rgb, alpha = load(MEADOW)
    size = (4096, 4096)
    l = lab(upscaled(rgb, size, 'meadow'))
    a = np.clip((resize(alpha, size).astype(np.float32) - 6) / 249, 0, 1)    # drops the faint haze of the source border
    solid = a > .98
    own, goal = np.percentile(l[..., 0][solid], quant), np.percentile(ref[:, 0], quant)
    goal = own + (goal - own) * tone
    l[..., 0] = np.clip(np.interp(l[..., 0], np.r_[0, own, 100], np.r_[0, goal, 100]) * darken, 0, 100)
    for c in (1, 2):
        v = l[..., c]
        d = (v - v[solid].mean()) * min(ref[:, c].std() / max(v[solid].std(), 1e-3), 1) * chroma
        l[..., c] = (np.where(d > 0, d * red, d) if c == 1 else d) + ref[:, c].mean()
    l = weather(l, 0, 1, vegetation())
    return np.dstack([rgb8(l), (a * 255 + .5).astype(np.uint8)])


def dds(img, name, folder, fmt):
    png = WORK + 'out/' + name + '.png'
    os.makedirs(os.path.dirname(png), exist_ok=True)
    os.makedirs(SRC + folder, exist_ok=True)
    Image.fromarray(img).save(png, compress_level=1)
    if '--png' not in sys.argv:
        subprocess.run([TEXCONV, '-nologo', '-y', '-f', fmt, '-m', '1', '-sepalpha', '-srgbi', '-srgbo', '-o', SRC + folder, png],
                       check=True, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    if not os.path.isdir(IL):
        os.makedirs(WORK + 'il', exist_ok=True)
        subprocess.run([r'C:\Program Files\7-Zip\7z.exe', 'x', '-y', ARCHIVE], cwd=WORK + 'il', check=True, stdout=subprocess.DEVNULL)
    names = [a for a in sys.argv[1:] if not a.startswith('--')]
    names = names or sorted(os.path.basename(p)[:-4] for p in glob.glob(IL + 'map/*.dds')) + ['ui_global_map', 'meadow']
    for n in names:
        if n == 'meadow':
            dds(build_meadow(), 'map_y04_pole', '/71 HD Map Redux X Meadow/gamedata/textures/map', 'BC7_UNORM')
        elif n == 'ui_global_map':
            big = build(n)
            dds(big, n, '/72 HD Map Sharp global map/gamedata/textures/ui', 'BC1_UNORM')
            dds(resize(big, (4096, 8192)), n, '/73 HD Map Light global map/gamedata/textures/ui', 'BC1_UNORM')
        else:
            dds(build(n), n, '/70 HD Map/gamedata/textures/map', 'BC7_UNORM')
        print(n, flush=True)
