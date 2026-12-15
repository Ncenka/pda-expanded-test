# Draws a poster with one picture of every type in the mod: python tools/poster.py -> reports/hpio-poster.png
import os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scanlines import style

ROOT = os.path.join(os.path.dirname(__file__), '..')
SRC = os.path.join(ROOT, 'src')
OUT = os.path.join(ROOT, '..', '..', 'reports', 'hpio-poster.png')
BG, TILE, TEXT, DIM, ACCENT = (22, 24, 25), (36, 39, 40), (228, 228, 222), (150, 152, 148), (214, 158, 62)
W, H, GAP, LABEL, COLS, PAD = 378, 214, 24, 40, 7, 48

def sheet(part, name, xml):
    base = os.path.join(SRC, part, 'gamedata')
    text = open(os.path.join(base, 'configs', 'ui', 'textures_descr', xml), encoding='cp1251').read()
    rects = {m[0]: tuple(map(int, m[1:])) for m in re.findall(
        r'id="([^"]+)"\s+x="(\d+)"\s+y="(\d+)"\s+width="(\d+)"\s+height="(\d+)"', text)}
    img = Image.open(os.path.join(base, 'textures', 'ui', name)).convert('RGBA')
    def get(key):
        x, y, w, h = rects[key]
        return img.crop((x, y, x + w, y + h))
    return get

hd = sheet('01 HD pictures', 'ui_hdpni_icons.dds', 'zzzz_hdpni_icons.xml')
qip = sheet('02 Quest item pictures', 'ui_qip_icons.dds', 'zzzz_qip_icons.xml')

# the add-on effects, taken from the taskboard screenshot the installer demos use
shot = Image.open(os.path.join(os.path.dirname(__file__), 'taskboard_shot.png')).convert('RGBA')
scope = Image.open(os.path.join(SRC, '06 Kill target crosshair', 'gamedata', 'textures', 'ui', 'qip_scope.dds')).convert('RGBA')
scope.putalpha(scope.getchannel('A').point(lambda v: round(v * .6)))  # the default opacity
FRAMED = (400, 29, 679, 178)  # a task picture with its frame
TARGET = (400, 811, 678, 959)  # a kill-target picture

framed = shot.crop(FRAMED)
gray = shot.crop(TARGET).convert('L').convert('RGBA')
cross = shot.crop(TARGET)
cross.alpha_composite(scope.resize(cross.size, Image.LANCZOS))

def scanlined(img):
    styled = style(np.asarray(img.convert('RGB'), float), img.height)
    return Image.fromarray(styled.round().astype(np.uint8)).convert('RGBA')

def row(get, prefix, items):
    return [(get(prefix + key), label) for key, label in items]

SECTIONS = [
    ('PDA NOTIFICATIONS', row(hd, 'ui_', [
        ('inGame2_Vibros', 'Emission'), ('inGame2_psi_storm', 'Psi-storm'), ('inGame2_Fallout_rad', 'Radiation fallout'),
        ('inGame2_Dengi_polucheni', 'Money received'), ('inGame2_Dengi_otdani', 'Money given'),
        ('inGame2_Predmet_poluchen', 'Item received'), ('inGame2_Predmet_otdan', 'Item given'),
        ('icon_news_trx_dolg', 'Duty message'), ('icon_news_trx_freedom', 'Freedom message'),
        ('icon_news_trx_monolith', 'Monolith message'), ('iconsNpc_barman', 'Barkeep'),
        ('iconsNpc_trader', 'Trader'), ('iconsNpc_doctor', 'Doctor'), ('inGame3_swiss_knife', 'Tool')])),
    ('TASKS AND TITLES', row(hd, 'ui_', [
        ('inGame2_Laboratoriya_X8', 'Story task'), ('inGame2_Put_na_plato', 'Route'),
        ('iconsTotal_find_item', 'Fetch task'), ('iconsTotal_defend_lager', 'Defend a camp'),
        ('iconsTotal_kill_stalker', 'Elimination'), ('icons_bloodsucker15', 'Mutant task'),
        ('icons_stash20', 'Stash'), ('inGame2_PD_Nauchniy_sotrudnik', 'Reputation'),
        ('inGame2_PD_Drug_Swobodi', 'Friend of a faction'), ('inGame2_Craft', 'Achievement'),
        ('inGame2_Disguise', 'Achievement'), ('inGame2_Iron_curtain', 'Achievement'),
        ('inGame2_Invictus', 'Achievement'), ('inGame2_Smash', 'Achievement')])),
    ('EXACT QUEST ITEMS AND TARGETS', row(qip, 'qip_', [
        ('wpn_abakan_n', 'Rifle'), ('wpn_spas12', 'Shotgun'), ('wpn_svd_m1', 'Sniper rifle'),
        ('af_gold_fish', 'Artefact'), ('af_night_star', 'Artefact'), ('af_medusa', 'Artefact'), ('af_fireball', 'Artefact'),
        ('vodka', 'Vodka'), ('tushonka', 'Food'), ('medkit', 'Medkit'), ('antirad', 'Medicine'),
        ('device_pda_1', 'Device'), ('detector_advanced', 'Detector'), ('equ_military_pack', 'Backpack'),
        ('itm_expertkit', 'Toolkit'), ('upgr_w_1_scope', 'Upgrade kit'), ('sewing_kit_a', 'Sewing kit'),
        ('dolg_patch', 'Faction patch'), ('mutant_part_boar_leg', 'Mutant part'), ('mutant_part_snork_mask', 'Mutant part'),
        ('hide_chimera', 'Mutant hide'),
        ('hunt_bloodsucker', 'Bloodsucker'), ('hunt_chimera', 'Chimera'), ('hunt_controller', 'Controller'),
        ('hunt_burer', 'Burer'), ('hunt_snork', 'Snork'), ('hunt_gigant', 'Pseudogiant'), ('hunt_boar', 'Boar')])),
    ('OPTIONS', [
        (framed, 'Icon frames'),
        (gray, 'Black and white target'),
        (cross, 'Target crosshair'),
        (scanlined(qip('qip_dolg_patch')), 'Scanlines and softer colours')]),
]

def font(size, bold=True):
    return ImageFont.truetype(r'C:\Windows\Fonts\bahnschrift.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf', size)

width = PAD * 2 + COLS * W + (COLS - 1) * GAP
rows = sum((len(tiles) + COLS - 1) // COLS for _, tiles in SECTIONS)
height = 190 + len(SECTIONS) * 62 + rows * (H + LABEL + GAP) + PAD
poster = Image.new('RGB', (width, height), BG)
draw = ImageDraw.Draw(poster)
draw.text((width // 2, 76), 'HD PDA ICONS OVERHAUL', font=font(84), fill=TEXT, anchor='mm')
draw.text((width // 2, 146), 'by Expand  ·  S.T.A.L.K.E.R. Anomaly G.A.M.M.A.', font=font(30, False), fill=DIM, anchor='mm')

y = 190
for title, tiles in SECTIONS:
    draw.text((PAD, y + 24), title, font=font(32), fill=ACCENT, anchor='lm')
    end = PAD + draw.textlength(title, font=font(32))
    draw.line((end + 20, y + 24, width - PAD, y + 24), fill=(80, 70, 50), width=2)
    y += 62
    for start in range(0, len(tiles), COLS):
        row = tiles[start:start + COLS]
        x = (width - len(row) * W - (len(row) - 1) * GAP) // 2
        for img, label in row:
            draw.rectangle((x, y, x + W - 1, y + H - 1), fill=TILE)
            scale = min(W / img.width, H / img.height)
            pic = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
            poster.paste(pic, (x + (W - pic.width) // 2, y + (H - pic.height) // 2), pic)
            draw.text((x + W // 2, y + H + 20), label, font=font(24, False), fill=TEXT, anchor='mm')
            x += W + GAP
        y += H + LABEL + GAP

os.makedirs(os.path.dirname(OUT), exist_ok=True)
poster.save(OUT)
print(OUT, poster.size)
