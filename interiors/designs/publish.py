"""Copy designer outputs into the website as web-ready derivatives.

Run with system python3 (needs Pillow):  python3 publish.py
- renders/*.png  -> website-v3/public/assets/designs/*.webp (and a 720px -sm.webp for small screens)
- exports/*.glb + meta/*.json -> website-v3/public/assets/designs/
"""
import shutil
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
DEST = HERE.parent.parent / 'website-v3' / 'public' / 'assets' / 'designs'
DEST.mkdir(parents=True, exist_ok=True)

total_in = total_out = 0
for png in sorted((HERE / 'renders').glob('*.png')):
    im = Image.open(png)
    if im.mode == 'RGBA':  # overhead shots render on transparent film; lay them on the site's paper tone
        bg = Image.new('RGBA', im.size, (238, 240, 238, 255)); bg.alpha_composite(im); im = bg
    im = im.convert('RGB')
    plan = png.stem.endswith(('-plan', '-iso'))
    for suffix, width in (('', 1440 if not plan else 1100), ('-sm', 720)):
        out = DEST / f'{png.stem}{suffix}.webp'
        w = min(width, im.width)
        im2 = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im2.save(out, 'WEBP', quality=84 if plan else 80, method=6)
        total_out += out.stat().st_size
    total_in += png.stat().st_size
    print(f'{png.name:44s} {png.stat().st_size // 1024:6d} KB -> {(DEST / (png.stem + ".webp")).stat().st_size // 1024:5d} KB')

for glb in sorted((HERE / 'exports').glob('*.glb')):
    shutil.copy2(glb, DEST / glb.name)
    meta = HERE / 'meta' / (glb.stem + '.json')
    if meta.exists(): shutil.copy2(meta, DEST / meta.name)
print(f'renders {total_in // 1024} KB png -> {total_out // 1024} KB webp (both sizes)')
