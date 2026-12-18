"""Labelled demo of every sprite in ui_icons_paw.dds (green id = used in the mod, red = unused).
Usage: python tools/waypoints/paw_sheet_demo.py [out.png]"""
import re, sys, pathlib
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "65 Waypoint and Map Pins" / "gamedata"
TEXD = SRC / "configs/ui/textures_descr/ui_catsy_paw_texd.xml"
DDS = SRC / "textures/ui/paw/ui_icons_paw.dds"
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parents[1] / "reports/paw_icons_demo.png")
xml = TEXD.read_text(encoding="utf-8", errors="replace")
blk = re.search(r'<file name ="ui\\paw\\ui_icons_paw">(.*?)</file>', xml, re.S).group(1)
spr = [(m[0], *map(int, m[1:])) for m in re.findall(
    r'<texture id\s*=\s*"([^"]+)"\s+x="(\d+)"\s+y="(\d+)"\s+width="(\d+)"\s+height="(\d+)"', blk)]
text = ""
for p in list(SRC.rglob("*")) + [p for p in ROOT.rglob("*.py") if "waypoints" not in p.parts]:
    if p.is_file() and p != TEXD and p.suffix in (".xml", ".script", ".ltx"):
        text += p.read_text(encoding="utf-8", errors="replace") + "\n"
sheet = Image.open(DDS).convert("RGBA")
font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
big = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 15)
CW, CH, COLS = 250, 210, 6
rows = (len(spr) + COLS - 1) // COLS
img = Image.new("RGB", (CW * COLS, CH * rows + 40), (30, 30, 34))
d = ImageDraw.Draw(img)
nu = sum(1 for s in spr if s[0] in text)
d.text((10, 10), f"ui_icons_paw.dds: {len(spr)} sprites, {nu} used (green), {len(spr)-nu} unused (red); size shown in cell", font=big, fill=(230, 230, 230))
for i, (sid, x, y, w, h) in enumerate(spr):
    cx, cy = (i % COLS) * CW, (i // COLS) * CH + 40
    d.rectangle([cx + 2, cy + 2, cx + CW - 3, cy + CH - 3], outline=(70, 70, 76))
    s = sheet.crop((x, y, x + w, y + h))
    if max(w, h) > 128:
        r = 128 / max(w, h)
        s = s.resize((max(1, round(w * r)), max(1, round(h * r))), Image.LANCZOS)
    else:
        k = max(1, min(128 // max(w, h), 4))
        if k > 1: s = s.resize((w * k, h * k), Image.NEAREST)
    bx, by = cx + (CW - s.width) // 2, cy + 8 + (128 - s.height) // 2
    for yy in range(0, s.height, 8):
        for xx in range(0, s.width, 8):
            c = (90, 90, 96) if (xx // 8 + yy // 8) % 2 else (60, 60, 66)
            d.rectangle([bx + xx, by + yy, bx + xx + 7, by + yy + 7], fill=c)
    img.paste(s, (bx, by), s)
    col = (110, 220, 110) if sid in text else (240, 100, 100)
    name = sid.replace("ui_icons_paw_", "")
    lines = [name[j:j + 29] for j in range(0, len(name), 29)]
    for j, l in enumerate(lines[:2]):
        d.text((cx + 6, cy + 142 + j * 15), l, font=font, fill=col)
    d.text((cx + 6, cy + 178), f"#{i+1}  {w}x{h} @{x},{y}", font=font, fill=(160, 160, 170))
out.parent.mkdir(parents=True, exist_ok=True)
img.save(out)
print(out, len(spr), nu)
for sid, *_ in spr:
    if sid not in text: print("unused:", sid)
