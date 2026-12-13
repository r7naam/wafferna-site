#!/usr/bin/env python3
"""Turn rendered 1200x630 PNGs into the site's cover files:
<name>.jpg (1200x630), <name>-600.webp, <name>-1000.webp (and <name>-800.webp when one already exists).
Usage: export.py <covers dir> a.png b.png ... [--sheet]"""
import sys
from pathlib import Path
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
out = Path(args[0])
pngs = [Path(p) for p in args[1:]]
for p in pngs:
    im = Image.open(p).convert("RGB")
    name = p.stem
    im.save(out / f"{name}.jpg", quality=86, optimize=True, progressive=True)
    widths = [600, 1000] + ([800] if (out / f"{name}-800.webp").exists() else [])
    for w in widths:
        im.resize((w, round(w * 630 / 1200)), Image.LANCZOS).save(out / f"{name}-{w}.webp", quality=82, method=6)
    print("  exported", name, "jpg +", ", ".join(f"{w}.webp" for w in widths))

if "--sheet" in sys.argv:
    cols = 2
    tiles = [Image.open(p).convert("RGB").resize((600, 315), Image.LANCZOS) for p in pngs]
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (600 * cols + 10 * (cols - 1), 315 * rows + 10 * (rows - 1)), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 610, (i // cols) * 325))
    dest = pngs[0].parent / "sheet.jpg"
    sheet.save(dest, quality=85)
    print("  sheet ->", dest)
