"""Abandonment on roads and concrete: grime, cracks, ragged edges and plants growing through, as on satellite pictures of
the Exclusion Zone. Works on a Lab strip of a map at global row y0, so strips join without seams."""
import numpy as np, cv2

STRENGTH = .5      # share of the weathered picture over the clean one (Expand: full was too much)


def smooth01(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(shape, cell, seed, y0):
    """value noise 0..1 with features of cell px, fixed to the map's coordinates"""
    h, w = shape
    cell = max(cell, 1.5)
    gy0 = int(y0 / cell)
    rows = int(h / cell) + 4
    g = np.stack([np.random.default_rng((seed, gy0 + r)).random(int(w / cell) + 4, dtype=np.float32) for r in range(rows)])
    m = np.float32([[1 / cell, 0, 0], [0, 1 / cell, y0 / cell - gy0]])
    return cv2.warpAffine(g, m, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)


def fractal(shape, cell, seed, y0):
    return (noise(shape, cell, seed, y0) * .55 + noise(shape, cell / 2.7, seed + 1, y0) * .3
            + noise(shape, cell / 7, seed + 2, y0) * .15)


def built(l, s):
    """0..1: road and concrete - neutral, fairly even, brighter than the land around"""
    L = l[..., 0]
    chroma = np.hypot(l[..., 1], l[..., 2])
    k = max(int(5 * s) | 1, 3)
    mean = cv2.blur(L, (k, k))
    std = np.sqrt(np.maximum(cv2.blur(L * L, (k, k)) - mean * mean, 0))
    wide = cv2.GaussianBlur(L, (0, 0), 40 * s)
    m = smooth01(mean, 33, 44) * smooth01(mean - wide, 2, 10) + smooth01(mean, 47, 58)
    m = np.clip(m, 0, 1) * (1 - smooth01(chroma, 9, 15)) * (1 - smooth01(std, 6, 11))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))     # lone bright grains are not paving
    return cv2.GaussianBlur(m, (0, 0), .8)


def tiled(tile, shape, y0, shift):
    t = np.concatenate([tile, tile[:, ::-1]], 1)
    t = np.concatenate([t, t[::-1]], 0)
    ys = (np.arange(shape[0]) + y0 + shift) % t.shape[0]
    xs = (np.arange(shape[1]) + shift) % t.shape[1]
    return t[ys[:, None], xs[None, :]]


def weather(l, y0, s, veg, keep=1):
    """l: Lab strip (changed copy returned), s: map px per px of a 4096 level map, veg: Lab tile of overgrown ground,
    keep: 0..1, where to leave the picture alone (clouds)"""
    shape = l.shape[:2]
    m = built(l, s) * keep
    if m.max() < .05:
        return l
    out = l.copy()
    L, a, b = out[..., 0], out[..., 1], out[..., 2]

    # dirt, sand and leaf litter over the paving; old paving is darker and browner
    dirt = smooth01(fractal(shape, 140 * s, 11, y0), .2, .85)
    fine = noise(shape, 3 * s, 17, y0) - .5
    L -= m * (L * (.22 + .10 * dirt) - fine * 7)
    a += m * (.3 + .5 * dirt)
    b += m * (1.5 + 2 * dirt)

    # cracks and slab joints: thin lines where two noise fields cross their middle
    wx = noise(shape, 9 * s, 23, y0) - .5
    crack = np.zeros(shape, np.float32)
    for cell, seed, width in ((46 * s, 31, .022), (17 * s, 37, .016)):
        f = noise(shape, cell, seed, y0) + wx * .16
        crack = np.maximum(crack, 1 - smooth01(np.abs(f - .5), width * .3, width * .8))
    crack *= smooth01(noise(shape, 60 * s, 41, y0), .3, .6)
    L -= m * crack * 9

    # plants: from the edges inwards, in seams and as separate bushes and young trees
    depth = cv2.distanceTransform((m > .4).astype(np.uint8), cv2.DIST_L2, 3) / s
    ragged = fractal(shape, 26 * s, 51, y0)
    edge = 1 - smooth01(depth - (ragged - .5) * 12, .5, 3.5)
    patch = smooth01(fractal(shape, 55 * s, 61, y0) + .25 * (noise(shape, 6 * s, 67, y0) - .5), .70, .80)
    seam = crack * smooth01(noise(shape, 30 * s, 71, y0), .5, .7)
    bush = smooth01(noise(shape, 9 * s, 81, y0) * .7 + noise(shape, 3.5 * s, 83, y0) * .3, .70, .78)
    bush *= smooth01(noise(shape, 80 * s, 87, y0), .3, .6)
    grow = np.clip(np.maximum.reduce([edge * smooth01(ragged, .2, .55), patch * .6, seam * .6, bush * .9]), 0, 1)
    near = smooth01(cv2.GaussianBlur(m, (0, 0), 1.5 * s), 0, .5)
    plants = tiled(veg, shape, y0, 0).copy()
    plants[..., 0] *= .75 + .5 * noise(shape, 3 * s, 91, y0)
    g = (grow * near)[..., None]
    out = out * (1 - g) + plants * g

    # shadow to the south east of the taller growth
    d = max(int(round(3 * s)), 1)
    tall = (bush * near).astype(np.float32)
    shade = np.clip(np.roll(tall, (d, d), (0, 1)) - tall, 0, 1)
    out[..., 0] *= 1 - .45 * shade
    return l + (out - l) * STRENGTH
