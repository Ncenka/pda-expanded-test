# Draws the installer's demo pictures into src/fomod/images: python tools/demo.py
# taskboard_shot.png is a game screenshot of the taskboard with the icon frames drawn on it; the black-and-white and
# crosshair demos apply the mod's own effect to its two kill-target pictures.
import os, re
import numpy as np
from PIL import Image, ImageDraw
from scanlines import style

ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'src', 'fomod', 'images')
QIP = os.path.join(ROOT, 'src', '02 Quest item pictures', 'gamedata')
SCOPE = os.path.join(ROOT, 'src', '06 Kill target crosshair', 'gamedata', 'textures', 'ui', 'qip_scope.dds')
BG = (30, 32, 33)

shot = Image.open(os.path.join(os.path.dirname(__file__), 'taskboard_shot.png')).convert('RGB')
for box in ((1140, 615, 1180, 664), (1152, 664, 1180, 690)):  # the mouse cursor
    ImageDraw.Draw(shot).rectangle(box, fill=shot.getpixel((1100, 725)))
TARGETS = [(400, 549, 678, 696), (400, 811, 678, 959)]  # kill-target pictures in the screenshot

def save(img, name):
    img.save(os.path.join(OUT, name + '.jpg'), quality=92)

def rows(img, top, bottom):
    return img.crop((0, top, 1180, bottom))

# Icon frames: a current 1920x1080 game screenshot (HD pictures), cropped to five cards; the mouse cursor is painted over
frames_shot = Image.open(os.path.join(os.path.dirname(__file__), 'frames_shot.png')).convert('RGB')
ImageDraw.Draw(frames_shot).rectangle((1150, 568, 1195, 612), fill=frames_shot.getpixel((1250, 600)))
save(frames_shot.crop((475, 160, 1445, 808)), 'frames')

gray = shot.copy()
for box in TARGETS:  # same weights as shaders/r3/hud_tbif_gray.ps (PIL's "L" is ITU-R 601)
    gray.paste(shot.crop(box).convert('L').convert('RGB'), box)
save(rows(gray, 525, 1000), 'gray')

cross = shot.convert('RGBA')
scope = Image.open(SCOPE).convert('RGBA')
scope.putalpha(scope.getchannel('A').point(lambda v: round(v * .6)))  # the default opacity
for x1, y1, x2, y2 in TARGETS:
    cross.alpha_composite(scope.resize((x2 - x1, y2 - y1), Image.LANCZOS), (x1, y1))
save(rows(cross.convert('RGB'), 525, 1000), 'crosshair')

# quest item pictures: a few of the mod's own pictures from its sheet
xml = open(os.path.join(QIP, 'configs', 'ui', 'textures_descr', 'zzzz_qip_icons.xml'), encoding='utf-8').read()
rect = {m[0]: tuple(map(int, m[1:])) for m in re.findall(
    r'id="qip_([^"]+)" x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"', xml)}
sheet = Image.open(os.path.join(QIP, 'textures', 'ui', 'ui_qip_icons.dds')).convert('RGBA')
PICKS = ['wpn_abakan_n', 'af_gold_fish', 'vodka', 'dolg_patch', 'mutant_part_boar_leg', 'glue_b',
         'hunt_bloodsucker', 'hunt_boar', 'hunt_pseudodog']
W, H, GAP = 378, 214, 10
grid = Image.new('RGB', (3 * W + 4 * GAP, 3 * H + 4 * GAP), BG)
for i, key in enumerate(PICKS):
    x, y, w, h = rect[key]
    pic = Image.new('RGBA', (w, h), BG + (255,))
    pic.alpha_composite(sheet.crop((x, y, x + w, y + h)))
    grid.paste(pic.convert('RGB').resize((W, H), Image.LANCZOS), (GAP + i % 3 * (W + GAP), GAP + i // 3 * (H + GAP)))
save(grid, 'quest_items')

# scanlines and softer colours: the same pictures without (left) and with (right) the option
LOOK = ['vodka', 'dolg_patch', 'hunt_boar', 'af_gold_fish']
pairs = Image.new('RGB', (2 * W + 3 * GAP, len(LOOK) * H + (len(LOOK) + 1) * GAP), BG)
for i, key in enumerate(LOOK):
    x, y, w, h = rect[key]
    pic = sheet.crop((x, y, x + w, y + h)).convert('RGB')
    styled = Image.fromarray(style(np.asarray(pic, float), h).round().astype(np.uint8))  # phase off by the gutter only
    for n, p in enumerate((pic, styled)):
        pairs.paste(p.resize((W, H), Image.LANCZOS), (GAP + n * (W + GAP), GAP + i * (H + GAP)))
save(pairs, 'scanlines')
