"""Builds gamedata/textures/map/map_y04_pole.dds (4096, BC7): the Meadow map in IL BetterMaps Grey colors.

Sources are read from the installed mods (workspace.paths.json is not needed: pass --mods to override).
Run from anywhere:  python build_map.py [--mods F:/GAMMA/mods]
"""
import argparse, glob, os, subprocess
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('--mods', default='F:/GAMMA/mods')
args = ap.parse_args()

MOD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # pda-expanded
ROOT = os.path.dirname(os.path.dirname(MOD))
WORK = os.path.join(ROOT, 'reports', 'pda-map')
# Standalone map of the retired Meadow Grey PDA Map; parts 70-79 come from import_maps.py, never from here.
OUT = os.path.join(ROOT, 'reports', 'meadow-grey-pda-map')
TEXCONV = os.path.join(ROOT, 'tools', 'texmerge', 'third_party', 'atak', 'bin', 'texconv.exe')
GREY = os.path.join(args.mods, 'IL_BetterMaps_Grey_1.0', 'gamedata', 'textures', 'map')
MEADOW = os.path.join(args.mods, 'S.T.A.L.K.E.R. Anomaly Redux X Meadow update 1.6 PBR2',
                      'gamedata', 'textures', 'map', 'map_y04_pole.dds.OLD')   # 2048, the sharpest copy

SIZE = 4096
QUANT = [0.5, 5, 25, 50, 75, 95, 99.5]
TONE = 0.75      # 1 = lightness spread of the IL maps, 0 = Meadow's own
CHROMA = 0.75    # 1 = color strength of the IL maps
RED = 0.45       # how much of the reddish tint is kept
DARKEN = 0.9     # final lightness factor: the neighbor maps are darker than the statistics say
SHARPEN = 0.55   # unsharp mask amount after the upscale


def lab_pixels(path):
    im = np.array(Image.open(path).convert('RGBA'))[::8, ::8]
    px = im[im[..., 3] > 250][:, :3].astype(np.float32) / 255
    return cv2.cvtColor(px[None], cv2.COLOR_RGB2LAB)[0]


ref = np.concatenate([lab_pixels(p) for p in sorted(glob.glob(os.path.join(GREY, 'map_*.dds')))])

src = Image.open(MEADOW).convert('RGBA')
a = np.array(src).astype(np.float32) / 255
# premultiplied upscale, so the transparent border adds no fringe
pm = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
pm = np.clip(cv2.resize(pm, (SIZE, SIZE), interpolation=cv2.INTER_LANCZOS4), 0, 1)
alpha = pm[..., 3]
# drop the almost invisible haze of the source border (it showed as a faint line above the map)
alpha = np.clip((alpha - 6 / 255) / (1 - 6 / 255), 0, 1)
rgb = np.clip(pm[..., :3] / np.maximum(alpha[..., None], 1e-3), 0, 1)

lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
solid = alpha > 0.98
own_q = np.percentile(lab[..., 0][solid], QUANT)
ref_q = np.percentile(ref[:, 0], QUANT)
goal_q = own_q + (ref_q - own_q) * TONE
L = np.interp(lab[..., 0], np.r_[0, own_q, 100], np.r_[0, goal_q, 100]).astype(np.float32)
for c in (1, 2):
    v = lab[..., c]
    scale = min(ref[:, c].std() / max(v[solid].std(), 1e-3), 1.0) * CHROMA
    d = (v - v[solid].mean()) * scale
    if c == 1:  # a: pull the red-brown ground of the Meadow toward the IL grey-olive
        d = np.where(d > 0, d * RED, d)
    lab[..., c] = d + ref[:, c].mean()
# sharpen lightness only
L += SHARPEN * (L - cv2.GaussianBlur(L, (0, 0), 1.6))
lab[..., 0] = np.clip(L * DARKEN, 0, 100)
rgb = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1)

os.makedirs(WORK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
png = os.path.join(WORK, 'map_y04_pole.png')
Image.fromarray((np.dstack([rgb, alpha]) * 255 + 0.5).astype(np.uint8), 'RGBA').save(png)
subprocess.run([TEXCONV, '-nologo', '-y', '-f', 'BC7_UNORM', '-m', '1', '-sepalpha', '-o', OUT, png], check=True)
print('L percentiles  meadow', own_q.round(1), ' IL', ref_q.round(1))
