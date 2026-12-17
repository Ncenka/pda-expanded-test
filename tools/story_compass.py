"""The compass of storyline tasks (vanilla id ui_iconsTotal_storyline, until 2.1.6 the game's own 83x47 picture): an ivory dial in a steel
case lying on a map. Everything is drawn from coordinates on one plane and then seen in perspective.
python tools/story_compass.py -> reports/pda-hd/render/comp/ui_iconsTotal_storyline.png (664x376); then tools/put_picture.py."""
import os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE + '/../../../reports/pda-hd/render/comp/ui_iconsTotal_storyline.png'
MAP = HERE + '/../src/71 HD Map Sharp/gamedata/textures/map/map_marsh.dds'
N = 2400                      # plane, texels
C, R = N / 2, 560.            # centre and radius of the dial
NEEDLE = -62                  # degrees, as in the old picture: red end to the upper left
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
dist = np.hypot(xx - C, yy - C) / R
phi = np.arctan2(yy - C, xx - C)
lit = .5 + .5 * np.cos(phi + np.deg2rad(125))          # light from the upper left
px = 1.5 / R
band = lambda a, b: np.clip((dist - a) / px + .5, 0, 1) * np.clip((b - dist) / px + .5, 0, 1)

def mix(i, col, a):
    return i * (1 - a[..., None]) + np.asarray(col, np.float32) * a[..., None]

def draw(f, scale=2):
    im = Image.new('RGBA', (N * scale, N * scale), (0, 0, 0, 0)); f(ImageDraw.Draw(im), im, scale)
    a = np.asarray(im.resize((N, N), Image.BOX), np.float32); return a[..., :3], a[..., 3] / 255

def pt(deg, r, s):
    t = np.deg2rad(deg); return ((C + np.sin(t) * r * R) * s, (C - np.cos(t) * r * R) * s)

def card(d, im, s):
    ink, red = (44, 40, 36, 255), (178, 40, 34, 255)
    for k in range(72):
        big = k % 6 == 0
        d.line([pt(k * 5, .80 if big else .87, s), pt(k * 5, .94, s)], fill=ink, width=(13 if big else 6) * s)
    for r in (.96, .77):
        d.ellipse([(C - r * R) * s, (C - r * R) * s, (C + r * R) * s, (C + r * R) * s], outline=ink, width=5 * s)
    for k in range(8):                                                             # compass rose
        r, w = (.36, .075) if k % 2 == 0 else (.26, .055); a = k * 45
        d.polygon([pt(a, r, s), pt(a + 45, w, s), (C * s, C * s)], fill=(150, 136, 104, 255))
        d.polygon([pt(a, r, s), pt(a - 45, w, s), (C * s, C * s)], fill=(196, 182, 144, 255))
    f = ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', int(.25 * R * s))
    for k, t in enumerate('NESW'):
        x, y = pt(k * 90, .58, s); d.text((x, y), t, font=f, fill=red if k == 0 else ink, anchor='mm')

def needle(d, im, s):
    for h, a, b in ((0, (214, 52, 42), (146, 28, 24)), (180, (62, 80, 168), (32, 42, 104))):
        t = NEEDLE + h
        d.polygon([pt(t, .86, s), pt(t + 90, .085, s), (C * s, C * s)], fill=a + (255,))
        d.polygon([pt(t, .86, s), pt(t - 90, .085, s), (C * s, C * s)], fill=b + (255,))

rng = np.random.default_rng(7)
m = np.asarray(Image.open(MAP).convert('RGB'), np.float32); k = m.shape[1]
m = m[int(m.shape[0] * .3):, :][:int(k * .45), int(k * .25):int(k * .7)]
m = cv2.resize(m, (N, N), interpolation=cv2.INTER_CUBIC)
g = m.mean(2); g = np.clip((g - g.mean()) / (g.std() + 1e-3), -2.5, 2.5)
i = np.float32((122, 104, 74)) * (1 + .2 * g)[..., None]                           # brown paper map
for k in range(-12, 13):                                                           # its grid
    for q in (xx, yy): i = mix(i, (62, 50, 36), np.clip(2.5 - np.abs(q - C - k * 260 - 90), 0, 1) * .55)
shadow = np.clip(1.32 - np.hypot(xx - C - 90, yy - C - 110) / R, -.14, .1) / .24 + .58
i *= (1 - .75 * cv2.GaussianBlur(np.clip(shadow, 0, 1), (0, 0), 30))[..., None]
brush = 1 + .05 * np.sin(phi * 47) + .04 * np.sin(phi * 113 + 1) + .03 * np.sin(phi * 211)
i = mix(i, (18, 18, 20), band(0, 1.29))
i = i * (1 - band(1.05, 1.27))[..., None] + (np.float32((118, 116, 110)) * ((.35 + .95 * lit) * brush)[..., None]) * band(1.05, 1.27)[..., None]
i = i + (np.float32((225, 222, 212)) * lit[..., None] - i) * (band(1.235, 1.262) * .8)[..., None]
i = i + (np.float32((200, 198, 190)) * (1 - lit)[..., None] - i) * (band(1.05, 1.075) * .8)[..., None]
face = np.float32((228, 212, 160)) * (1.04 - .16 * np.clip(dist, 0, 1) ** 2 - .1 * (1 - lit))[..., None]
face += cv2.GaussianBlur(rng.standard_normal((N, N)).astype(np.float32), (0, 0), 3)[..., None] * 16
i = i * (1 - band(0, 1.0))[..., None] + face * band(0, 1.0)[..., None]
c, a = draw(card); i = mix(i, c, a * .92)
i *= (1 - .5 * np.clip((dist - .86) / .14, 0, 1) * (1 - np.clip(1 - lit, 0, 1)) * band(0, 1.02))[..., None]    # the case shades the dial's lit side
c, a = draw(needle); i *= (1 - .5 * cv2.GaussianBlur(np.roll(a, (26, 20), (0, 1)), (0, 0), 9))[..., None]; i = mix(i, c, a)
i = mix(i, (54, 50, 44), band(0, .085)); i = mix(i, (206, 176, 104), band(0, .07)); i = mix(i, (250, 236, 190), np.clip(1 - np.hypot(xx - C + 12, yy - C + 14) / 15, 0, 1))
glint = np.clip(1 - np.abs(np.hypot(xx - C - 150, yy - C - 190) / R - 1.13) / .1, 0, 1) * band(0, .97) * np.clip(lit * 2 - 1, 0, 1)
i = i + (255 - i) * (glint * .28)[..., None]

# the plane seen from the front, a little from above
W, H, S = 664, 376, 3
half, far = 1.02, .87                                                              # half picture height at the centre, size of the far edge
q = np.float32([(-1.3 * R, -1.3 * R), (1.3 * R, -1.3 * R), (1.3 * R, 1.3 * R), (-1.3 * R, 1.3 * R)])
u = H * .5 / half / R
dst = np.float32([(x * u * (far if y < 0 else 1.06), y * u * .86) for x, y in q]) + (W / 2, H * .5)
M = cv2.getPerspectiveTransform((q + C).astype(np.float32), (dst * S).astype(np.float32))
o = cv2.warpPerspective(np.clip(i, 0, 255).astype(np.uint8), M, (W * S, H * S), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
o = cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
o *= (1 - .38 * np.clip((x * x * 1.2 + y * y * .5) / 1.7, 0, 1) ** 1.3)[..., None]
cv2.imwrite(OUT, np.clip(o, 0, 255).round().astype(np.uint8)[..., ::-1])
