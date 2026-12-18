"""Tileable finish textures for the designer fit-outs (numpy + Pillow, seeded)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
OUT = Path(__file__).parent / 'textures'
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(72)

def noise(n, falloff=2.0, aspect=(1, 1), seed=None):
    """Periodic 1/f noise in [0,1]; aspect stretches features along x/y."""
    r = np.random.default_rng(seed) if seed is not None else rng
    fy = np.fft.fftfreq(n)[:, None] * aspect[1]
    fx = np.fft.fftfreq(n)[None, :] * aspect[0]
    f = np.sqrt(fx ** 2 + fy ** 2); f[0, 0] = 1
    spec = (r.normal(size=(n, n)) + 1j * r.normal(size=(n, n))) / f ** falloff
    spec[0, 0] = 0
    v = np.real(np.fft.ifft2(spec))
    return (v - v.min()) / (v.max() - v.min())

def rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255

def mix(a, b, t):
    return a[None, None] * (1 - t[..., None]) + b[None, None] * t[..., None]

def save(name, arr, size=None):
    im = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8))
    if size: im = im.resize((size, size), Image.LANCZOS)
    im.save(OUT / (name + '.jpg'), quality=88)

def grain(n, light, dark, rings=30, seed=0):
    """Long wood grain along x."""
    base = noise(n, 1.6, (0.12, 2.6), seed)
    fine = noise(n, 1.0, (0.05, 6), seed + 1)
    y = np.linspace(0, 1, n, endpoint=False)[:, None]
    ring = (np.sin((y * rings + base * 1.3) * 2 * np.pi) * .5 + .5) ** 4
    streak = noise(n, 1.1, (0.02, 4), seed + 2)
    t = np.clip(.1 + .45 * base + .14 * ring + .3 * streak + .1 * fine, 0, 1)
    return mix(rgb(light), rgb(dark), t)

def planks(name, light, dark, n=1024, rows=6, length=2):
    img = np.zeros((n, n, 3)); h = n // rows
    for r in range(rows):
        off = int(rng.integers(0, n))
        g = np.roll(grain(n, light, dark, 22, seed=r * 7), off, axis=1)[:h]
        g *= (0.93 + 0.1 * rng.random())
        img[r * h:(r + 1) * h] = g
        img[r * h:r * h + 2] *= .72
        for k in range(length):  # end joints, staggered
            x = (off + k * n // length) % n
            img[r * h:(r + 1) * h, x:x + 2] *= .7
    save(name, img)

def herringbone(name, light, dark, n=1024, w=64, l=256):
    img = np.zeros((n, n, 3))
    g = grain(n, light, dark, 18, seed=3)
    yy, xx = np.mgrid[0:n, 0:n]
    u = (xx + yy) % n; v = (xx - yy) % n
    band = (u // w) % 2
    cell = np.where(band == 0, (v // l), (v // l) + 1000)
    tone = (np.sin(cell * 12.9898) * 43758.5453) % 1
    src_u = np.where(band == 0, v, u) % n
    src_v = np.where(band == 0, u, v) % n
    img = g[src_v % n, src_u % n] * (0.88 + 0.16 * tone[..., None])
    edge = ((u % w) < 2) | ((v % l) < 2)
    img[edge] *= .7
    save(name, img)

def terrazzo(name, base, chips, n=1024):
    img = mix(rgb(base), rgb(base) * .92, noise(n, 1.2))
    pil = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(pil)
    for _ in range(2600):
        c = chips[int(rng.integers(len(chips)))]; x, y = rng.integers(0, n, 2); r = rng.uniform(2, 11)
        pts = [(x + r * np.cos(a) * rng.uniform(.6, 1.2), y + r * np.sin(a) * rng.uniform(.6, 1.2)) for a in np.linspace(0, 2 * np.pi, 7)[:-1]]
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                d.polygon([(px + dx, py + dy) for px, py in pts], fill=tuple(int(v * 255) for v in rgb(c)))
    pil.save(OUT / (name + '.jpg'), quality=90)

def stone(name, base, vein, n=1024, veins=0.0, bands=False):
    nz = noise(n, 1.8)
    t = .35 * nz
    if bands:
        y = np.linspace(0, 1, n, endpoint=False)[:, None]
        t = t + .35 * (np.sin((y * 9 + nz * 1.4) * 2 * np.pi) * .5 + .5) ** 2
        t = t + .4 * (noise(n, 0.6) > .82)  # travertine pores
    if veins:
        v = noise(n, 2.2); line = np.exp(-((v - .5) / .012) ** 2)
        t = t * (1 - veins) + line * veins * 2.2
    save(name, mix(rgb(base), rgb(vein), np.clip(t, 0, 1)))

def flat(name, color, n=512, amount=.05, falloff=1.0, aspect=(1, 1)):
    t = noise(n, falloff, aspect); c = rgb(color)
    save(name, c[None, None] * (1 - amount + 2 * amount * t[..., None]))

def boucle(name, color, n=512):
    t = noise(n, 0.35); loops = noise(n, 0.9)
    c = rgb(color); save(name, c[None, None] * (.82 + .3 * (t * .6 + loops * .4))[..., None])

def tiles(name, color, n=512, k=8):
    img = flat_arr = rgb(color)[None, None] * (0.9 + 0.2 * noise(n, 1.0)[..., None])
    s = n // k
    for i in range(k):
        for j in range(k):
            img[i * s:(i + 1) * s, j * s:(j + 1) * s] *= 0.9 + 0.18 * rng.random()
    img[::s] = img[::s] * 0 + .85; img[:, ::s] = .85
    save(name, img)

def rug(name, field, accents, style, n=1024):
    img = rgb(field)[None, None] * (0.9 + 0.12 * noise(n, 0.4)[..., None]) * np.ones((n, n, 3))
    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(pil)
    col = [tuple(int(v * 255) for v in rgb(a)) for a in accents]
    if style == 'border':
        for i, m in enumerate([40, 64, 72]):
            d.rectangle([m, m, n - m, n - m], outline=col[i % len(col)], width=6 if i != 1 else 14)
    elif style == 'geo':
        s = n // 8
        for i in range(8):
            for j in range(8):
                if (i + j) % 2 == 0: d.polygon([(i * s, j * s), ((i + 1) * s, j * s), (i * s, (j + 1) * s)], fill=col[(i * 3 + j) % len(col)])
        d.rectangle([0, 0, n - 1, n - 1], outline=col[0], width=50)
    else:
        for c, box in zip(col, [(0, 0, .55, .6), (.45, .35, 1, 1), (.1, .7, .4, 1)]):
            d.rounded_rectangle([box[0] * n, box[1] * n, box[2] * n, box[3] * n], radius=n // 9, fill=c)
    pil = pil.filter(ImageFilter.GaussianBlur(1.2))
    arr = np.asarray(pil).astype(float) / 255 * (0.88 + 0.2 * noise(n, 0.2)[..., None])
    save(name, arr)

def art(name, palette, kind, n=768):
    bg = rgb(palette[0])
    pil = Image.new('RGB', (n, int(n * 1.3)), tuple(int(v * 255) for v in bg)); d = ImageDraw.Draw(pil)
    W, H = pil.size; c = [tuple(int(v * 255) for v in rgb(p)) for p in palette[1:]]
    if kind == 0:
        d.ellipse([W * .18, H * .12, W * .82, H * .62], fill=c[0]); d.rectangle([0, H * .55, W, H], fill=c[1]); d.ellipse([W * .5, H * .5, W * .9, H * .82], fill=c[2])
    elif kind == 1:
        for i in range(7): d.arc([W * .1 - i * 30, H * .2 - i * 30, W * .9 + i * 30, H * 1.0 + i * 30], 180, 360, fill=c[i % 3], width=26)
    elif kind == 2:
        d.rectangle([W * .1, H * .1, W * .55, H * .9], fill=c[0]); d.rectangle([W * .45, H * .3, W * .9, H * .7], fill=c[1]); d.ellipse([W * .3, H * .62, W * .55, H * .82], fill=c[2])
    else:
        for i in range(60):
            x, y = rng.uniform(0, W), rng.uniform(0, H); r = rng.uniform(20, 90)
            d.ellipse([x - r, y - r * .3, x + r, y + r * .3], fill=c[i % 3])
    arr = np.asarray(pil).astype(float) / 255
    arr *= 0.92 + 0.12 * noise(arr.shape[1], 0.5)[:arr.shape[0], :, None] if arr.shape[0] <= arr.shape[1] else 1
    Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).save(OUT / (name + '.jpg'), quality=90)

if __name__ == '__main__':
    planks('floor_oak', '#d7b98f', '#a87e52')
    herringbone('floor_herringbone', '#b5875a', '#6e4a2c')
    terrazzo('floor_terrazzo', '#d9d4cc', ['#8f8a83', '#f4f1ea', '#c56d4a', '#5d7287', '#2f2d2b', '#e1b66b'])
    save('wood_oak', grain(512, '#d8bc95', '#a98157', 26, 11))
    save('wood_walnut', grain(512, '#7a5236', '#3a2416', 24, 12))
    save('wood_ash', grain(512, '#e6d6bd', '#bca280', 30, 13))
    stone('stone_travertine', '#e8dcc8', '#bfa98a', bands=True)
    stone('stone_marble', '#2b2a29', '#d9d2c4', veins=.55)
    stone('stone_terrazzo_light', '#ece8e1', '#cfc8bd')
    flat('plaster_warm', '#efe9df', amount=.035, falloff=1.3)
    flat('plaster_greige', '#d8d0c3', amount=.04, falloff=1.3)
    flat('plaster_white', '#f3f2ee', amount=.03, falloff=1.3)
    boucle('fabric_boucle', '#e9e2d6')
    flat('fabric_velvet', '#2f4a3c', amount=.12, falloff=.7)
    flat('fabric_blue', '#3e5c7a', amount=.1, falloff=.4)
    flat('fabric_linen', '#d6cbbb', amount=.1, falloff=.3, aspect=(.2, 3))
    flat('felt_ochre', '#c8923a', amount=.08, falloff=.4)
    tiles('tile_zellige', '#9fb3a6')
    rug('rug_atelier', '#e8dfd0', ['#b65f3a', '#7c8a6c', '#b65f3a'], 'border')
    rug('rug_club', '#253244', ['#9b4a2c', '#c9a46a', '#3d5a49'], 'geo')
    rug('rug_commons', '#e7e2d7', ['#3e5c7a', '#c8923a', '#c56d4a'], 'blocks')
    for i, (pal, k) in enumerate([(['#efe6d6', '#c56d4a', '#7c8a6c', '#2f2d2b'], 0), (['#f1ece2', '#b65f3a', '#d9b27c', '#7c8a6c'], 1),
                                  (['#1f2a33', '#c9a46a', '#9b4a2c', '#e9e2d6'], 2), (['#2b3a2f', '#d9c7a3', '#8c5a3c', '#e9e2d6'], 0),
                                  (['#f3f0ea', '#3e5c7a', '#c8923a', '#c56d4a'], 3), (['#e7e2d7', '#c8923a', '#3e5c7a', '#2f2d2b'], 2)]):
        art('art_%d' % i, pal, k)
    print(sorted(p.name for p in OUT.iterdir()))
