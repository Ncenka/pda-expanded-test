"""Picture of an unknown task giver in Better Tasklist: a hooded stalker whose face is lost in shadow, with a question mark.
Same method as the 01 pictures: render of a game model (first: blender.exe --background --python tools/render_people.py --
unknown_giver), blurred game location behind it, painted look, then scanlines. Run: python tools/make_unknown_giver.py
Drawn at 4:3, the shape portraits have on a 16:9 screen, then squeezed to a square texture (the UI stretches it back).
Preview next to a portrait from the game: reports/unknown-giver.png"""
import os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compose as C  # changes the current folder to the work folder
from compose import Image, ImageDraw, ImageFont, cv2, np
from style import paint

H, CUT_W = C.H, 500          # picture size, 4:3 part of the 664 wide render
SCALE = .92                  # size of the figure, standing on the lower edge
FACE = [(334, 108), (360, 116), (384, 145), (393, 185), (389, 226), (368, 258),  # opening of the hood in the render
        (336, 273), (308, 260), (289, 235), (282, 190), (291, 148), (310, 117)]
FACE = [(C.W / 2 + (x - C.W / 2) * SCALE, H + (y - H) * SCALE) for x, y in FACE]
PLACE = ("zaton", .5, .5, .8)   # location picture, centre, width
SHADOW = .93                 # how dark the face gets
MARK, MARK_SIZE, MARK_ALPHA = (226, 222, 204), 138, .92
PAINT = .5                   # share of the painted version, the rest is the plain render
SCANLINES, SATURATION = .06, .85     # as the portraits (tools/scanlines.py), a little weaker

def picture():
    C.MASK[0] = None
    bg = C.tone(C.loc(*PLACE, 5), 1.25, 1.15, 1.)
    im = C.over(bg, "unknown_giver", scale=SCALE, expo=.95, sat=.85)
    hole = np.zeros((H, C.W), np.uint8)
    cv2.fillPoly(hole, [np.int32(FACE)], 255)
    hole = C.blur(hole, 5)[..., None] / 255
    im = im * (1 - hole * SHADOW) + np.array((16, 13, 11), np.float32) * hole * SHADOW
    painted = paint(np.clip(im, 0, 255).astype(np.uint8), np.clip(bg, 0, 255).astype(np.uint8), C.MASK[0], tint=.2, pop=1.2, brush=3, ink=.2)
    im = C.blur(painted, .6) * PAINT + im * (1 - PAINT)
    im = C.finish(im)
    # the mark: drawn after the painting, worn like stencilled paint, with a faint glow in the hood
    (x0, x1), (y0, y1) = [(min(v), max(v)) for v in zip(*FACE)]
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    S = 4
    big = Image.new("L", (C.W * S, H * S))
    font = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", MARK_SIZE * S)
    font.set_variation_by_axes([700, 90])
    ImageDraw.Draw(big).text((x * S, y * S), "?", font=font, fill=255, anchor="mm")
    m = np.array(big.resize((C.W, H), Image.LANCZOS)).astype(np.float32) / 255
    worn = np.clip((C.noise(5, ((14, 1), (6, .7), (3, .5))) - .12) * 6, .5, 1)
    col = np.array(MARK[::-1], np.float32)
    im = im + (C.blur(m, 14) * .22)[..., None] * col
    a = (m * worn * MARK_ALPHA)[..., None]
    im = im * (1 - a) + col * a
    x0 = (C.W - CUT_W) // 2
    im = im[:, x0:x0 + CUT_W]
    grey = im.mean(2, keepdims=True)
    return np.clip(grey + (im - grey) * SATURATION, 0, 255).astype(np.uint8)[..., ::-1]

def texture(im):
    t = np.array(Image.fromarray(im).resize((256, 256), Image.LANCZOS)).astype(np.float32)
    rows = np.sin(np.arange(256) / 256 * 43.5 * 2 * np.pi)[:, None, None]
    return Image.fromarray(np.clip(t * (1 + SCANLINES * rows), 0, 255).astype(np.uint8)).convert("RGBA")

def preview(im, tex):
    root = HERE.parent
    shot = Image.open(HERE / "taskboard_shot.png").convert("RGB")
    out = Image.new("RGB", (680, 560), (47, 49, 51))
    for i, box in enumerate(((118, 28, 320, 178), (114, 286, 316, 436), (110, 548, 312, 698))):
        out.paste(shot.crop(box), (10 + i * 220, 20))
    cell = tex.resize((202, 150), Image.LANCZOS)
    for f, c in (("tbif_npc_corner", (47, 49, 51)), ("tbif_npc_line", (140, 140, 140))):
        a = Image.open(root / f"src/04 Icon frames/gamedata/textures/ui/{f}.dds").convert("RGBA").resize((202, 150), Image.LANCZOS).getchannel("A")
        cell.paste(c + (255,), mask=a)
    out.paste(cell.convert("RGB"), (10, 200))
    out.paste(cell.convert("RGB").resize((120, 90), Image.LANCZOS), (10, 370))
    out.paste(Image.fromarray(im).resize((440, 331), Image.LANCZOS), (230, 200))
    out.save(root.parents[1] / "reports/unknown-giver.png")

if __name__ == "__main__":
    im = picture()
    tex = texture(im)
    tex.save(HERE.parent / "src/10 Better Tasklist/gamedata/textures/ui/ui_pdax_giver_unknown.dds")
    preview(im, tex)
