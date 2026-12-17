from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from preview_fe_pda_assets import preview

SCALE = 4
WORKSPACE = Path(__file__).resolve().parents[4]
OUT = WORKSPACE / "reports/fe-fomod-images"  # pictures of the retired FE Patches installer
RENDERS = WORKSPACE / "reports/fe-pda-renders"
LABELS = ("h1930", "h1945", "X51v", "Archer", "MilDEF", "GETAC", "Advantech", "Kulon")
INK = "#e8eee8"
MUTED = "#b6c4ba"
ACCENT = "#dfb875"
REGULAR = "C:/Windows/Fonts/segoeui.ttf"
BOLD = "C:/Windows/Fonts/segoeuib.ttf"


def model_sources():
    devices = []
    for i in range(len(LABELS)):
        name = "4-textured.png" if i == 4 else f"{i}.png"
        with Image.open(RENDERS / name) as source:
            devices.append(ImageEnhance.Brightness(source.convert("RGBA")).enhance(1.2))
    return devices


def badge_sources():
    badges = [(preview.dash(), (22, 10))]
    with Image.open(preview.GRIP) as source:
        grip = source.convert("RGBA")
    for column, top in ((34, 82), (32, 77), (30, 71)):
        left = column * 50 + 76
        badges.append((grip.crop((left, top, left + 20, 96)), (26, round((96 - top) * 26 / 20))))
    for shape in (preview.gold_arrows(4), preview.star(), preview.upgraded_star(), preview.vortex()):
        badges.append((shape, tuple(round(n * 2 / preview.SUPERSAMPLE) for n in shape.size)))
    return badges


def sprite(index, cells, cell, with_tiers=False):
    extent = cell * SCALE
    rotated = DEVICES[index].rotate({1: -36, 2: -90}[cells], Image.Resampling.BICUBIC, expand=True)
    art = rotated.crop(rotated.getbbox())
    width = extent * (cells - {1: .08, 2: .10}[cells])
    target_scale = min(width / art.width, extent * .92 / art.height)
    art = art.resize(tuple(round(n * target_scale) for n in art.size), Image.Resampling.LANCZOS)
    result = Image.new("RGBA", (extent * cells, extent))
    result.alpha_composite(art, ((result.width - art.width) // 2, (result.height - art.height) // 2))
    if with_tiers:
        source, game_size = BADGES[index]
        badge = source.resize(tuple(round(n * extent / 100) for n in game_size), Image.Resampling.LANCZOS)
        right_margin = round(extent * (.02 if cells == 1 else .08))
        bottom_margin = round(extent * (.04 if index >= 5 else .08))
        result.alpha_composite(badge, (result.width - badge.width - right_margin, result.height - badge.height - bottom_margin))
    return result


def coordinates(*values):
    return tuple(n * SCALE for n in values)


def label(draw, xy, value, size, color=INK, *, strong=False, anchor="lt"):
    font = ImageFont.truetype(BOLD if strong else REGULAR, size * SCALE)
    draw.text(coordinates(*xy), value, font=font, fill=color, anchor=anchor)


def board(height, heading, note=None):
    canvas = Image.new("RGBA", coordinates(480, height), "#202624")
    draw = ImageDraw.Draw(canvas)
    label(draw, (18, 15), heading, 23, strong=True)
    if note:
        label(draw, (462, 23), note, 14, MUTED, anchor="rt")
    return canvas, draw


def tile(canvas, draw, index, cells, cell, x, y, *, grid=False, with_tiers=False):
    width = cells * cell
    draw.rounded_rectangle(coordinates(x - 1, y - 1, x + width, y + cell), radius=5 * SCALE,
                           fill="#353e37", outline="#657467", width=SCALE)
    if grid and cells == 2:
        draw.line(coordinates(x + cell, y + 1, x + cell, y + cell - 1), fill="#58675b", width=SCALE)
    canvas.alpha_composite(sprite(index, cells, cell, with_tiers), coordinates(x, y))


def save(canvas, name):
    canvas.convert("RGB").save(OUT / (name + ".png"), optimize=True)


DEVICES = model_sources()
BADGES = badge_sources()
for with_tiers, name, heading in (
    (True, "tiers-on", "With tier badges"),
    (False, "tiers-off", "Without tier badges"),
):
    canvas, draw = board(276, heading, "1×1 examples")
    for index, name_label in enumerate(LABELS):
        x, y = 20 + (index % 4) * 114, 49 + (index // 4) * 111
        tile(canvas, draw, index, 1, 85, x, y, with_tiers=with_tiers)
        label(draw, (x + 42, y + 90), name_label, 15, MUTED, anchor="mt")
    save(canvas, name)

for cells, note in ((1, "One inventory cell"), (2, "Two inventory cells")):
    canvas, draw = board(162, f"{cells}×1 icon size", note)
    for column, index in enumerate((0, 4, 6)):
        cell = 70
        center = 82 + 158 * column
        tile(canvas, draw, index, cells, cell, center - cells * cell // 2, 52, grid=True)
        label(draw, (center, 132), LABELS[index], 17, MUTED, anchor="mt")
    save(canvas, f"size-{cells}x1")

canvas, draw = board(218, "Use model names")
label(draw, (70, 49), "CURRENT NAME", 12, MUTED, strong=True)
label(draw, (257, 49), "WITH THIS OPTION", 12, ACCENT, strong=True)
for row, (index, before, after) in enumerate((
    (0, "PDA (Version 0.1)", "HP iPAQ h1930"),
    (2, "PDA v2.0 KilTrak™", "Dell Axim X51v"),
    (3, "PDA v3.1 with KilTrak™", "Juniper Archer Field PC"),
)):
    y = 68 + row * 47
    draw.rounded_rectangle(coordinates(16, y, 463, y + 41), radius=5 * SCALE, fill="#2d3630")
    canvas.alpha_composite(sprite(index, 1, 36), coordinates(23, y + 3))
    label(draw, (70, y + 12), before, 15, MUTED)
    label(draw, (236, y + 11), "→", 16, ACCENT)
    label(draw, (257, y + 11), after, 16, strong=True)
save(canvas, "model-names")
