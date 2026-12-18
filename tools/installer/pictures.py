"""Draws the installer's demonstration pictures into src/fomod/images: python tools/installer/pictures.py
Layouts are redrawn from the mod's own XML and textures; stat_shot.png and ../taskboard_shot.png are game screenshots.
Pictures with words are made once per installer language (_en / _ru)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

Image.MAX_IMAGE_PIXELS = None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
SRC = os.path.join(ROOT, 'src')
OUT = os.path.join(SRC, 'fomod', 'images')
GAMMA = 'F:/GAMMA/mods'
BG, PANEL, LINE = (24, 27, 28), (34, 38, 40), (84, 92, 94)
TEXT, DIM, GREEN, AMBER, RED = (222, 226, 224), (150, 158, 158), (120, 200, 110), (226, 178, 70), (214, 84, 72)
W, H = 1000, 600


def font(size, bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if bold else 'segoeui.ttf'), size)


def canvas(title=None, h=H):
    im = Image.new('RGB', (W, h), BG)
    d = ImageDraw.Draw(im)
    if title:
        d.text((30, 18), title, TEXT, font(32, True))
    return im, d


def panel(d, box, fill=PANEL, line=LINE):
    d.rounded_rectangle(box, 6, fill, line, 2)


def fit(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def save(im, name):
    im.convert('RGB').save(os.path.join(OUT, name + '.jpg'), quality=91)


def dds(path):
    return Image.open(path).convert('RGBA')


def button(d, box, text, on=False, size=19):
    panel(d, box, (58, 74, 66) if on else (44, 49, 51))
    d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), text, TEXT, font(size), anchor='mm')


def pair(title, left, right, a, b, name, h=H):
    """two pictures side by side with captions"""
    im, d = canvas(title, h)
    for i, (pic, cap) in enumerate(((left, a), (right, b))):
        x = 30 + i * 480
        d.text((x, 76), cap, DIM if i == 0 else GREEN, font(24, True))
        im.paste(fit(pic.convert('RGB'), 460, h - 150), (x, 116))
    save(im, name)


shot = Image.open(os.path.join(HERE, '..', 'taskboard_shot.png')).convert('RGB')
ROWS = [27, 288, 549, 811]
stat = Image.open(os.path.join(HERE, 'stat_shot.png')).convert('RGB')
emblem = stat.crop((628, 390, 728, 466))


def face(i):
    return shot.crop((126, ROWS[i] + 5, 310, ROWS[i] + 136))


def language():
    for code, word, sub in (('en', 'English', 'The installer continues in English'),
                            ('ru', 'Русский', 'Дальше установщик будет на русском')):
        im, d = canvas()
        d.text((W / 2, 170), 'PDA EXPANDED', AMBER, font(54, True), anchor='mm')
        panel(d, (250, 260, 750, 400))
        d.text((W / 2, 330), word, TEXT, font(64, True), anchor='mm')
        d.text((W / 2, 450), sub, DIM, font(26), anchor='mm')
        save(im, 'lang_' + code)


def sounds(l, r):
    im, d = canvas('Expanded Notification Sounds')
    for x, t in zip((46, 400, 680), r(['Notification', 'Sound', 'Volume'], ['Уведомление', 'Звук', 'Громкость'])):
        d.text((x, 78), t, DIM, font(20))
    rows = r([('New task', 'Default', 100), ('Task completed', 'Double chirp', 80), ('Stash coordinates', 'Attention', 100),
              ('NPC message', 'Vibration 1', 60), ('Zone news', 'Off', 0), ('Map discovery', 'Custom 1', 120)],
             [('Новое задание', 'По умолчанию', 100), ('Задание выполнено', 'Двойной писк', 80), ('Координаты тайника', 'Внимание', 100),
              ('Сообщение NPC', 'Вибрация 1', 60), ('Новости Зоны', 'Выключен', 0), ('Новое место', 'Свой 1', 120)])
    for i, (a, b, v) in enumerate(rows):
        y = 112 + i * 76
        panel(d, (30, y, 970, y + 64))
        d.text((46, y + 32), a, TEXT, font(23), anchor='lm')
        panel(d, (400, y + 12, 640, y + 52), (20, 23, 24))
        d.text((414, y + 32), b, AMBER if v else RED, font(20), anchor='lm')
        end = 680 + v * 1.2
        d.rounded_rectangle((680, y + 28, 860, y + 36), 4, (60, 66, 68))
        if v:
            d.rounded_rectangle((680, y + 28, end, y + 36), 4, GREEN)
        d.ellipse((end - 10, y + 22, end + 10, y + 42), TEXT)
        d.polygon([(905, y + 18), (905, y + 46), (930, y + 32)], TEXT if v else LINE)
    save(im, 'sounds_' + l)


MAPS = SRC + '/71 HD Map Sharp/gamedata/textures/map/'


def pins(l, r):
    im, d = canvas(r('Waypoint and Map Pins', 'Путевая точка и метки'))
    m = Image.new('RGBA', (2048, 4096), (0, 0, 0, 255))
    m.alpha_composite(dds(MAPS + 'map_l05_bar.dds'))
    cx, cy = m.width // 2, m.height // 2
    im.paste(fit(m.crop((cx - 470, cy - 247, cx + 470, cy + 247)).convert('RGB'), 940, 494), (30, 76))
    icons = dds(SRC + '/65 Waypoint and Map Pins/gamedata/textures/ui/paw/ui_icons_paw.dds')
    for i, (x, y) in enumerate(((210, 190), (330, 420), (800, 250))):
        pin = icons.crop(((i + 2) * 32, 0, (i + 3) * 32, 32)).resize((64, 64), Image.LANCZOS)
        im.paste(pin, (x, y), pin)
    panel(d, (470, 200, 790, 392), (30, 34, 36))
    for i, t in enumerate(r(['Set waypoint', 'Add pin to map here', 'Rename this pin', 'Remove this pin'],
                            ['Поставить путевую точку', 'Добавить метку здесь', 'Переименовать метку', 'Удалить метку'])):
        button(d, (480, 208 + i * 45, 780, 248 + i * 45), t, i == 1)
    save(im, 'pins_' + l)


def ground(m, x=.34, y=.48, s=.14):
    return m.crop((int(m.width * x), int(m.height * y), int(m.width * (x + s)), int(m.height * (y + s)))).convert('RGB')


def map_none(l, r):
    im, d = canvas(r('Your maps stay', 'Карты не меняются'))
    im.paste(fit(ground(dds(OLD + 'map/map_l07_military.dds')), 940, 450), (30, 116))
    d.text((30, 76), r('GAMMA map', 'Карта GAMMA'), DIM, font(24, True))
    save(im, 'map_none_' + l)


def map_res(l, r):
    def cut(folder):
        return ground(Image.open(SRC + '/' + folder + '/gamedata/textures/map/map_l07_military.dds'), .39, .53, .05)
    pair(r('HD maps, zoomed in', 'HD карты, приближение'), cut('72 HD Map Light Clouds'), cut('74 HD Map Sharp Clouds'),
         r('Default resolution', 'Обычное разрешение'), r('Upscaled resolution', 'Увеличенное разрешение'), 'map_res_' + l)


def meadow(l, r):
    def mid(folder):
        m = dds(SRC + '/' + folder + '/gamedata/textures/map/map_y04_pole.dds')
        base = Image.new('RGBA', m.size, (20, 20, 20, 255))
        base.alpha_composite(m)
        return ground(base, .48, .2, .24)
    pair(r('Meadow (Pole) level', 'Локация «Поляна»'), mid('78 HD Map Sharp Meadow'), mid('79 HD Map Sharp Meadow Redux X'),
         r('Default GAMMA', 'Обычная GAMMA'), 'Redux X Meadow', 'meadow_' + l)


def clouds(l, r):
    def whole(folder):
        return Image.open(SRC + '/' + folder + '/gamedata/textures/ui/ui_global_map.dds').convert('RGB')
    a, b = whole('74 HD Map Sharp Clouds'), whole('75 HD Map Sharp Clear')
    # the part of the Zone where the two differ most
    diff = np.abs(np.asarray(a.resize((256, 512)), np.int16) - np.asarray(b.resize((256, 512)), np.int16)).sum(2).astype(float)
    w, h = 80, 96
    y, x = max(((y, x) for y in range(0, 512 - h, 8) for x in range(0, 256 - w, 8)), key=lambda p: diff[p[0]:p[0] + h, p[1]:p[1] + w].sum())
    box = tuple(v * a.width // 256 for v in (x, y, x + w, y + h))
    pair(r('Clouds on the maps', 'Облака на картах'), a.crop(box), b.crop(box),
         r('With clouds', 'С облаками'), r('Without clouds', 'Без облаков'), 'clouds_' + l)


def npcfix(l, r):
    pair(r('NPC portraits fix', 'Исправление портретов NPC'), emblem, face(3), r('Before: faction emblem', 'Было: эмблема группировки'),
         r('After: a face', 'Стало: лицо'), 'npc_portraits_' + l)


def portraits(l, r):
    im, d = canvas(r('Larger portraits in PDA messages', 'Крупные портреты в сообщениях КПК'))
    caps = ((r('Before', 'Было'), 125, 71), (r('After (size is set in MCM)', 'Стало (размер настраивается в MCM)'), 250, 142))
    for i, (cap, w, h) in enumerate(caps):
        y = 80 + i * 250
        d.text((30, y), cap, GREEN if i else DIM, font(22, True))
        panel(d, (30, y + 36, 970, y + 202))
        im.paste(fit(face(0), w, h), (44, y + 48))
        d.text((60 + w, y + 46), r('Fanat', 'Фанат'), AMBER, font(22, True))
        d.text((60 + w, y + 80), r('Mutants came out of the Meadow again.\nBe careful there, stalker.',
                                   'С Поляны опять лезут мутанты.\nОсторожнее там, сталкер.'), TEXT, font(21))
    save(im, 'portraits_' + l)


def choice(l, r):
    cards = (('skip', r('No Fatal Error', 'Без Fatal Error'), r('The Fatal Error pages are skipped', 'Страницы Fatal Error пропускаются')),
             ('keep', r('Keep my current icons', 'Оставить мои иконки'), r('PDA item icons are not changed', 'Иконки КПК не меняются')))
    for key, title, sub in cards:
        im, d = canvas()
        d.ellipse((430, 130, 570, 270), outline=DIM, width=10)
        d.line((452, 248, 548, 152), DIM, 10)
        d.text((W / 2, 340), title, TEXT, font(46, True), anchor='mm')
        d.text((W / 2, 410), sub, DIM, font(26), anchor='mm')
        save(im, key + '_' + l)


def milspec(l, r):
    models = ['HP iPAQ h1930', 'HP iPAQ h1945 Pocket PC', 'Dell Axim X51v', 'Juniper Archer Field PC', 'MilDEF DB6M',
              'Advantech P37B', 'GETAC PS535E', r('MT-55 Kulon', 'МТ-55 Кулон')]
    im, d = canvas(r('Names in Milspec PDA settings (MCM)', 'Названия в настройках Milspec PDA (MCM)'))
    for i, m in enumerate(models):
        x, y = 30 + i % 2 * 480, 100 + i // 2 * 115
        panel(d, (x, y, x + 460, y + 95))
        d.text((x + 22, y + 47), m, TEXT, font(28, True), anchor='lm')
    save(im, 'milspec_' + l)


def tiers(l, r):
    im, d = canvas(r('What a PDA can do', 'Что умеет КПК'))
    d.text((560, 100), 'HP iPAQ h1930', TEXT, font(24, True), anchor='mm')
    d.text((830, 100), r('h1945 and higher', 'h1945 и выше'), TEXT, font(24, True), anchor='mm')
    rows = r(['Turn in tasks from the PDA', 'RF receiver app', 'Artefact Almanac'], ['Сдача заданий из КПК', 'Радиоприёмник', 'Artefact Almanac'])
    for i, t in enumerate(rows):
        y = 140 + i * 130
        panel(d, (30, y, 970, y + 110))
        d.text((50, y + 55), t, TEXT, font(26), anchor='lm')
        d.line((540, y + 35, 580, y + 75), RED, 9)
        d.line((580, y + 35, 540, y + 75), RED, 9)
        d.line((808, y + 56, 824, y + 74, 856, y + 36), GREEN, 9, joint='curve')
    save(im, 'tiers_limit_' + l)


def resolution(l, r):
    for key, folder, px in (('hd', '81 FE 1x1 No Tier', 100), ('nonhd', '92 FE 1x1 No Tier Non-HD', 50)):
        sheet = dds(SRC + '/' + folder + '/gamedata/textures/ui/actor_items/expand_fe_pda_hd.dds')
        im, d = canvas(r('%d px icons', 'Иконки %d px') % px)
        for i in range(8):
            c = sheet.crop((i * px, 0, i * px + px, px)).resize((220, 220), Image.NEAREST)
            x, y = 30 + i % 4 * 240, 90 + i // 4 * 245
            panel(d, (x, y, x + 220, y + 220))
            im.paste(c, (x, y), c)
        save(im, 'icons_%s_%s' % (key, l))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        language()
    for lang in ('en', 'ru'):
        tr = (lambda en, ru: ru) if lang == 'ru' else (lambda en, ru: en)
        for draw in (sounds, pins, map_none, map_res, meadow, clouds, npcfix, portraits, choice, milspec, tiers, resolution):
            if len(sys.argv) < 2 or draw.__name__ in sys.argv[1:]:   # names of pictures to draw, all by default
                draw(lang, tr)
