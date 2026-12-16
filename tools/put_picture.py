"""Puts one 664x376 picture into a finished sheet without rebuilding it (the work files of the full rebuild are not always there).
python tools/put_picture.py 01|02 <picture.png> <texture id> [more ids for the same picture]
A known id is replaced in place; a new one takes a free cell and is added to the description. Then run tools/scanlines.py."""
import os, re, sys, cv2, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'np': np}; s = open(HERE + '/pack.py', encoding='utf-8').read(); exec(s[s.index('def bc1'):s.index('if __name__')], ns)
part, png, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
D, name = {'01': ('01 HD pictures', 'hdpni_icons'), '02': ('02 Quest item pictures', 'qip_icons')}[part]
D = f'{HERE}/../src/{D}/gamedata/'; dds, xml = D + f'textures/ui/ui_{name}.dds', D + f'configs/ui/textures_descr/zzzz_{name}.xml'
t = open(xml, encoding='utf-8', newline='').read(); G, W, H, CW, CH = 2, 252, 143, 256, 152
rects = {m[0]: tuple(map(int, m[1:])) for m in re.findall(r'id="([^"]+)" x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"', t)}
w, h = Image.open(dds).size
if ids[0] in rects:
    assert rects[ids[0]][2:] == (W, H); x, y = rects[ids[0]][0] - G, rects[ids[0]][1] - G
else:
    x, y = next((x, y) for y in range(0, h - CH + 1, 4) for x in range(0, w - CW + 1, CW)
                if all(x + CW <= a - G or a + c + G <= x or y + CH <= b - G or b + d + G <= y for a, b, c, d in rects.values()))
p = cv2.copyMakeBorder(cv2.resize(cv2.imread(png), (W, H), interpolation=cv2.INTER_AREA), G, CH - H - G, G, CW - W - G, cv2.BORDER_REPLICATE)
new = np.frombuffer(ns['bc1'](p[..., ::-1].copy())[128:], np.uint8).reshape(CH // 4, CW // 4, 8)
raw = np.fromfile(dds, np.uint8); b = raw[128:128 + w * h // 2].reshape(h // 4, w // 4, 8)
b[y // 4:(y + CH) // 4, x // 4:(x + CW) // 4] = new; raw.tofile(dds)
add = ''.join(f'\t\t<texture id="{i}" x="{x+G}" y="{y+G}" width="{W}" height="{H}" />\r\n' for i in ids if i not in rects)
if add: open(xml, 'w', encoding='utf-8', newline='').write(t.replace('\t</file>', add.replace('\r\n', '\r\n' if '\r\n' in t else '\n') + '\t</file>'))
print(ids, 'at', x, y)
