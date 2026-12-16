# Builds the white symbol atlas (cross, minus, plus, solid fill); the script tints it in game.
import os
from PIL import Image, ImageDraw

S, CELL = 8, 32
im = Image.new("RGBA", (CELL * 4 * S, CELL * S), (255, 255, 255, 0))
d = ImageDraw.Draw(im)
W = (255, 255, 255, 255)

def line(cell, a, b):
    d.line([((cell * CELL + a[0]) * S, a[1] * S), ((cell * CELL + b[0]) * S, b[1] * S)], fill=W, width=4 * S)

line(0, (8, 8), (24, 24))
line(0, (8, 24), (24, 8))
line(1, (7, 16), (25, 16))
line(2, (7, 16), (25, 16))
line(2, (16, 7), (16, 25))
d.rectangle([3 * CELL * S, 0, 4 * CELL * S - 1, CELL * S - 1], fill=W)

out = os.path.join(os.path.dirname(__file__), "..", "src", "35 PDA Relations Redesign", "gamedata", "textures", "ui", "xpr_relations")
os.makedirs(out, exist_ok=True)
im.resize((CELL * 4, CELL), Image.LANCZOS).save(os.path.join(out, "marks.dds"), pixel_format="DXT5")
