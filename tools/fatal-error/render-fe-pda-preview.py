from pathlib import Path
import struct

import numpy as np
from PIL import Image

ROOT = Path('F:/GAMMA/mods/Fatal Error v1.7.9.6 by Ncenka/gamedata')
OUT = Path('reports/fe-pda-renders')
OUT.mkdir(exist_ok=True)
EXTRACTED = Path('reports/fe-pda-source-textures/textures')
MESH = ROOT / 'meshes/dynamics/devices/dev_pda'
MODELS = ('0', '1', '2', '3', 'black_hud', 'getac_hud', 'milspec', 'new_hud')


def chunks(data):
    offset = 0
    while offset + 8 <= len(data):
        kind, size = struct.unpack_from('<II', data, offset)
        offset += 8
        yield kind, data[offset:offset+size]
        offset += size


def load_mesh(key):
    contents = dict(chunks((MESH / f'dev_pda_{key}.ogf').read_bytes()))
    parts = []
    for _, stream in chunks(contents[9]):
        part = dict(chunks(stream))
        tex_name, shader = (s.decode().replace('\\', '/') for s in part[2].split(b'\0')[:2])
        fmt, count = struct.unpack_from('<II', part[3])
        links = 2 if fmt == 2 else 1
        stride = 64 if links == 2 else 60
        xyz = np.ndarray((count, 3), '<f4', part[3], 8 + (4 if links == 2 else 0), (stride, 4))
        normals = np.ndarray((count, 3), '<f4', part[3], 8 + (16 if links == 2 else 12), (stride, 4))
        uv = np.ndarray((count, 2), '<f4', part[3], 8 + (56 if links == 2 else 48), (stride, 4))
        triangles = np.frombuffer(part[4], '<u2', offset=4).reshape(-1, 3)
        texture_path = ROOT / 'textures' / (tex_name + '.dds')
        if not texture_path.is_file():
            texture_path = EXTRACTED / (tex_name + '.dds')
        screen = shader == 'pda_screen' or shader.startswith('pda_overlay')
        if shader.startswith('pda_overlay'):
            continue
        # Some HUD meshes include an extra partial glass surface outside the chassis.
        if screen and key in ('black_hud', 'new_hud'):
            xyz = xyz.copy()
            xyz[:, 0] = np.clip(xyz[:, 0], -.035, .035)
            xyz[:, 1] = np.clip(xyz[:, 1], None, .018 if key == 'black_hud' else .014)
        tex = np.asarray(Image.open(texture_path).convert('RGB'), dtype=np.float32) if not screen and texture_path.exists() else None
        parts.append((xyz, normals, uv, triangles, tex_name, tex, screen))
    return parts


def render(parts):
    size = 500
    normal = np.array([.12, 1., -.21]); normal /= np.linalg.norm(normal)
    right = np.cross(normal, [0., 0., 1.]); right /= np.linalg.norm(right)
    up = np.cross(right, normal)
    basis = np.column_stack((right, up, normal))
    points = np.vstack([xyz for xyz, *_ in parts]) @ basis
    mid = (points.max(0) + points.min(0)) / 2
    scale = (size - 26) / max(np.ptp(points[:, 0]), np.ptp(points[:, 1]))
    depth = np.full((size, size), -np.inf, dtype=np.float32)
    pixels = np.zeros((size, size, 4), dtype=np.uint8)
    light = np.array([-.45, .83, .31]); light /= np.linalg.norm(light)

    for xyz, normals, uv, triangles, name, tex, screen in parts:
        proj = (xyz @ basis - mid) * scale
        proj[:, 0] += size / 2
        proj[:, 1] = size / 2 - proj[:, 1]
        luminance = .62 + .42 * np.maximum(normals @ light, 0)
        for tri in triangles:
            a, b, c = proj[tri]
            x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a[:2], b[:2]), c[:2])).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a[:2], b[:2]), c[:2])).astype(int) + 1, size)
            if x1 <= x0 or y1 <= y0:
                continue
            cross = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
            if abs(cross) < 1e-6:
                continue
            y, x = np.ogrid[y0:y1, x0:x1]
            dx, dy = x + .5 - a[0], y + .5 - a[1]
            b_weight = (dx*(c[1]-a[1]) - dy*(c[0]-a[0])) / cross
            c_weight = ((b[0]-a[0])*dy - (b[1]-a[1])*dx) / cross
            a_weight = 1 - b_weight - c_weight
            z = a[2]*a_weight + b[2]*b_weight + c[2]*c_weight
            tile_depth = depth[y0:y1, x0:x1]
            hit = (np.minimum(np.minimum(a_weight, b_weight), c_weight) >= -1e-7) & (z > tile_depth)
            if not hit.any():
                continue
            weights = np.column_stack((a_weight[hit], b_weight[hit], c_weight[hit]))
            shade = weights @ luminance[tri]
            if screen:
                xx, yy = np.broadcast_arrays(x, y)
                sheen = np.exp(-((xx[hit] * .9 + yy[hit] - size * .78) / (size * .32)) ** 2)
                colors = np.array([12, 16, 20]) + sheen[:, None] * np.array([11, 15, 19])
                shade = np.ones_like(shade)
            elif tex is not None:
                coords = (weights @ uv[tri]) % 1
                tx = coords[:, 0] * (tex.shape[1] - 1)
                ty = coords[:, 1] * (tex.shape[0] - 1)
                ix, iy = tx.astype(int), ty.astype(int)
                fx, fy = (tx - ix)[:, None], (ty - iy)[:, None]
                colors = ((1-fx)*(1-fy)*tex[iy, ix] + fx*(1-fy)*tex[iy, ix+1]
                          + (1-fx)*fy*tex[iy+1, ix] + fx*fy*tex[iy+1, ix+1])
            else:
                colors = np.array([42, 45, 43]) if 'label' not in name else np.array([128, 133, 122])
            tile_depth[hit] = z[hit]
            target = pixels[y0:y1, x0:x1]
            target[hit, :3] = np.clip(colors * shade[:, None], 0, 255).astype('u1')
            target[hit, 3] = 255
    image = Image.fromarray(pixels)
    return image.crop(image.getbbox())


if __name__ == '__main__':
    for index, model in enumerate(MODELS):
        img = render(load_mesh(model))
        img.save(OUT / f'{index}.png')
