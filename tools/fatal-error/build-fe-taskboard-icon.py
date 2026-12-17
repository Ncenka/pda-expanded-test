"""Keys the black fill out of Fatal Error's Task Board launcher icon.

Usage: python build-fe-taskboard-icon.py <Fatal Error taskboard_app.dds> [preview.png]
Each 256 px state has one line colour on black: coverage = brightness / line brightness.
"""
import sys
from collections import Counter
from pathlib import Path
from PIL import Image

MOD = Path(__file__).resolve().parents[2]
OUT = MOD / 'src/99 FE Transparent Task Board Icon/gamedata/textures/ui/taskboard_app.dds'

src = Image.open(sys.argv[1]).convert('RGBA')
out = Image.new('RGBA', src.size)
for x0, y0 in ((0, 0), (256, 0), (0, 256), (256, 256)):
    pixels = list(src.crop((x0, y0, x0 + 256, y0 + 256)).getdata())
    line = Counter(p[:3] for p in pixels if p[3] > 200 and sum(p[:3]) > 90).most_common(1)[0][0]
    cell = Image.new('RGBA', (256, 256))
    cell.putdata([line + (round(p[3] * min(1.0, sum(p[:3]) / sum(line))),) for p in pixels])
    out.paste(cell, (x0, y0))
    print((x0, y0), 'line colour', line)
out.save(OUT)

if len(sys.argv) > 2:
    board = Image.new('RGBA', (1024, 512), (52, 52, 52, 255))
    board.alpha_composite(src, (0, 0))
    board.alpha_composite(out, (512, 0))
    board.convert('RGB').save(sys.argv[2])
