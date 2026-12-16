"""Draws the PDA launcher icon (notepad) as a 2x2 atlas: idle, hover, pressed, disabled."""
import pathlib
from PIL import Image, ImageDraw

S, K = 256, 4  # cell size, supersampling
# the greys of Fatal Error's own launcher icons (taskboard_app.dds, settings.dds)
STATES = {"e": (66, 65, 66), "h": (132, 130, 132), "t": (255, 255, 255), "d": (66, 65, 66)}

def cell(ink):
    im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box = lambda *v: [x * K for x in v]
    d.rounded_rectangle(box(52, 32, 204, 232), 18 * K, fill=(22, 28, 29, 230), outline=ink + (255,), width=10 * K)
    for x in (88, 128, 168):  # binding rings
        d.rounded_rectangle(box(x - 8, 14, x + 8, 58), 8 * K, fill=ink + (255,))
    for y, right in ((92, 176), (128, 176), (164, 176), (198, 140)):
        d.rounded_rectangle(box(80, y - 6, right, y + 6), 6 * K, fill=ink + (255,))
    return im.resize((S, S), Image.LANCZOS)

atlas = Image.new("RGBA", (S * 2, S * 2), (0, 0, 0, 0))
for i, state in enumerate("ehtd"):
    atlas.paste(cell(STATES[state]), ((i % 2) * S, (i // 2) * S))
root = pathlib.Path(__file__).resolve().parents[1]
atlas.save(root / "src/40 PDA Notes/gamedata/textures/ui/ui_expand_pda_notes.dds")
out = root.parents[1] / "reports"
bg = Image.new("RGBA", atlas.size, (50, 54, 53, 255))
bg.alpha_composite(atlas)
bg.save(out / "pda-notes-icon.png")
