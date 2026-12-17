"""The scales of "supporter of balance" (vanilla id ui_inGame2_PD_storonnik_ravnovesiya, goodwill messages): the whole pair of scales.
The game's picture and our redraw of it up to 2.4.0 showed only the lower half. Drawn from coordinates, mirrored round one centre line.
python tools/scales.py -> reports/pda-hd/render/comp/ui_inGame2_PD_storonnik_ravnovesiya.png (664x376); then tools/put_picture.py 01."""
import os, cv2, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE + '/../../../reports/pda-hd/render/comp/ui_inGame2_PD_storonnik_ravnovesiya.png'
W, H, S = 664, 376, 4
CX, ARM, BEAM_Y, PAN_Y, PAN_R = 332, 196, 74, 246, 92      # centre line, half beam, beam height, pan rim height, pan radius
INK = (14, 13, 16)
yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32) / S
rng = np.random.default_rng(5)

def mask(f):
    im = Image.new('L', (W * S, H * S), 0); f(ImageDraw.Draw(im)); return np.asarray(im, np.float32) / 255

def up(p): return [(x * S, y * S) for x, y in p]
def both(p): return [p, [(2 * CX - x, y) for x, y in p]]
def line(d, p, w): d.line(up(p), fill=255, width=int(w * S), joint='curve')
def disc(x, y, rx, ry=None):
    ry = ry or rx; return lambda d: d.ellipse(up([(x - rx, y - ry), (x + rx, y + ry)]), fill=255)

def mix(i, col, a): return i * (1 - a[..., None]) + np.asarray(col, np.float32) * a[..., None]
def outlined(i, a, col, ink=2.2):
    k = int(ink * S) * 2 + 1
    return mix(mix(i, INK, cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))), col, a)

# brass: dark edge, warm body, narrow highlight; t = 0..1 across the part
KEYS = np.float32([(0, 46, 28, 14), (.2, 132, 86, 42), (.36, 236, 196, 128), (.46, 190, 136, 72), (.75, 104, 62, 30), (1, 40, 24, 14)])
def brass(t):
    t = np.clip(t, 0, 1); return np.stack([np.interp(t, KEYS[:, 0], KEYS[:, c]) for c in (1, 2, 3)], -1).astype(np.float32)

# background: dark blue with engraved hatching
glow = np.exp(-(((xx - CX) / 330) ** 2 + ((yy - 170) / 190) ** 2))
i = np.float32((17, 25, 44)) + np.float32((34, 48, 74)) * glow[..., None]
for ang, n, col, al in ((-38, 520, (6, 9, 18), .75), (-38, 330, (104, 128, 166), .5), (32, 260, (6, 9, 18), .55)):
    def strokes(d):
        c, s = np.cos(np.deg2rad(ang)), np.sin(np.deg2rad(ang))
        for _ in range(n):
            x, y, l = rng.uniform(-40, W + 40), rng.uniform(-30, H + 30), rng.uniform(25, 85); b = rng.normal(0, 2.5)
            line(d, [(x - c * l, y - s * l), (x + b, y + b), (x + c * l, y + s * l)], rng.uniform(.7, 1.9))
    i = mix(i, col, mask(strokes) * al * (.45 + .55 * glow))

# base and pillar
for x0, x1, y0, y1 in ((-86, 86, 340, 358), (-62, 62, 326, 341), (-34, 34, 314, 327)):
    a = mask(lambda d: d.rounded_rectangle(up([(CX + x0, y0), (CX + x1, y1)]), 4 * S, fill=255))
    i = outlined(i, a, brass(.12 + .8 * (yy - y0) / (y1 - y0)) * (1.1 - .55 * np.abs(xx - CX) / 90)[..., None])
prof = both([(CX - 13, 315), (CX - 8, 296), (CX - 6, 200), (CX - 5, BEAM_Y), (CX, BEAM_Y)])
pole = mask(lambda d: d.polygon(up(prof[0] + prof[1][::-1]), fill=255))
half = np.interp(yy[:, 0], (BEAM_Y, 200, 296, 315), (5, 6, 8, 13))[:, None]
i = outlined(i, pole, brass((xx - CX) / (2 * half) + .5))
for y, r, h in ((300, 14, 4), (112, 11, 4)):
    i = outlined(i, mask(disc(CX, y, r, h)), brass((xx - CX) / (2 * r) + .5))

# pans and chains, then the beam over their hooks
for sx in (-1, 1):
    X = CX + sx * ARM; hook = BEAM_Y + 16
    back = mask(lambda d: line(d, [(X, hook), (X, PAN_Y - 15)], 1.6))
    i = outlined(i, back, (112, 112, 122), 1)
    dx, dy = (xx - X) / PAN_R, (yy - PAN_Y)
    bowl = mask(lambda d: d.pieslice(up([(X - PAN_R, PAN_Y - 40), (X + PAN_R, PAN_Y + 40)]), 0, 180, fill=255))
    i = outlined(i, bowl, brass(.15 + .85 * np.clip(dy / 40 + .25 * dx, 0, 1)))
    i = outlined(i, mask(disc(X, PAN_Y, PAN_R, 17)), brass(.36 + .3 * np.abs(dx + .3)))
    inner = mask(disc(X, PAN_Y + 1, PAN_R - 6, 13.5))
    i = mix(i, np.float32((34, 22, 16)) + np.float32((112, 70, 34)) * np.clip(.5 + .6 * dx + dy / 26, 0, 1)[..., None], inner)
    i = mix(i, (250, 232, 190), cv2.GaussianBlur(mask(disc(X + 22, PAN_Y + 6, 15, 2.6)), (0, 0), 3) * .85)
    for k in (-1, 1):
        i = outlined(i, mask(lambda d: line(d, [(X, hook), (X + k * (PAN_R - 5), PAN_Y)], 2)), (176, 176, 186), 1.1)
    i = outlined(i, mask(disc(X, hook - 4, 6)) - mask(disc(X, hook - 4, 3)), (206, 160, 92), 1.2)
t = np.linspace(0, 1, 60)
top = [(CX - ARM - 8 + t_ * (ARM + 8), BEAM_Y + 2 - 13 * np.sin(t_ * np.pi / 2) ** 2) for t_ in t]
low = [(CX - ARM - 8 + t_ * (ARM + 8), BEAM_Y + 9 + 3 * np.sin(t_ * np.pi / 2) ** 2) for t_ in t]
beam = np.maximum(*[mask(lambda d: d.polygon(up(a + b[::-1]), fill=255)) for a, b in zip(both(top), both(low))])
u = 1 - np.clip(np.abs(xx - CX) / (ARM + 8), 0, 1); sn = np.sin(u * np.pi / 2) ** 2
i = outlined(i, beam, brass((yy - (BEAM_Y + 2 - 13 * sn)) / (7 + 16 * sn)))
for x in (CX - ARM - 8, CX + ARM + 8):
    i = outlined(i, mask(disc(x, BEAM_Y + 5, 8)), brass(np.hypot(xx - x + 2, yy - BEAM_Y - 2) / 11 + .3))
i = outlined(i, mask(disc(CX, BEAM_Y, 17)), brass(np.hypot(xx - CX + 5, yy - BEAM_Y + 5) / 24 + .3))
i = outlined(i, mask(disc(CX, BEAM_Y, 7)), brass(np.hypot(xx - CX - 2, yy - BEAM_Y - 2) / 10 + .36), 1.3)
i = outlined(i, mask(lambda d: d.polygon(up([(CX - 6, 58), (CX, 24), (CX + 6, 58)]), fill=255)), brass((xx - CX) / 12 + .5))

i *= (1 - .42 * np.clip(((xx / W * 2 - 1) ** 2 + (yy / H * 2 - 1) ** 2 * .7) / 1.7, 0, 1) ** 1.4)[..., None]
o = cv2.resize(np.clip(i, 0, 255), (W, H), interpolation=cv2.INTER_AREA)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
cv2.imwrite(OUT, o.round().astype(np.uint8)[..., ::-1])
