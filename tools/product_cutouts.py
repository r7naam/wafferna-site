#!/usr/bin/env python3
"""Product pictures for the homepage shelves: the product stands on the shelf without its white photo background.

ensure({key: source image path}) writes offers/img/cut/<key>.webp and records it in offers/img/cut/index.json:
  k = "cut"    transparent background, trimmed to the product
      "photo"  the photo has a real scene, or cutting it is risky: the whole picture, only made smaller
  w, h, v      size, and a short hash of the source picture. The hash is in the image URL, so when the bot sends
               a new picture for the same offer the browser and Cloudflare fetch the new file.
Only Pillow is needed (rebuild_all.sh installs it). Without Pillow, or if one picture fails, the homepage uses
the original JPG. Used by build_home_cards.py. To redo every picture: delete offers/img/cut and rebuild.
"""
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "offers/img/cut"
INDEX = OUT / "index.json"
SIZE = 380        # longest side: about twice the shelf height on a phone, sharp and light
WHITE = 247       # a pixel this light (all three channels) counts as background
EDGE_SHARE = .70  # share of the picture's border that must be white before the background is removed


def _cut(im):
    """(picture, kind) for one opened RGB image."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat
    r, g, b = im.split()
    light = ImageChops.darker(ImageChops.darker(r, g), b).point(lambda v: 255 if v >= WHITE else 0)
    w, h = im.size
    border = [light.crop(box) for box in ((0, 0, w, 3), (0, h - 3, w, h), (0, 0, 3, h), (w - 3, 0, w, h))]
    share = sum(ImageStat.Stat(x).sum[0] for x in border) / 255 / sum(x.width * x.height for x in border)
    if share < EDGE_SHARE:
        return im, "photo"
    # everything white that is connected to the border is background: flood it from a one-pixel white frame
    m = Image.new("L", (w + 2, h + 2), 255)
    m.paste(light, (1, 1))
    ImageDraw.floodfill(m, (0, 0), 128)
    # closed white holes (inside a handle or a ring): only when large and almost pure white
    px, gray = m.load(), im.convert("L")
    for y in range(4, h, 8):
        for x in range(4, w, 8):
            if px[x, y] != 255:
                continue
            ImageDraw.floodfill(m, (x, y), 60)
            hole = m.point(lambda v: 255 if v == 60 else 0).crop((1, 1, w + 1, h + 1))
            st = ImageStat.Stat(gray, hole)
            keep = st.count[0] > w * h * .0012 and st.mean[0] > 253.6
            m = m.point(lambda v, to=128 if keep else 1: to if v == 60 else v)
            px = m.load()
    alpha = m.crop((1, 1, w + 1, h + 1)).point(lambda v: 0 if v == 128 else 255)
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    box = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
    if not box or (box[2] - box[0]) * (box[3] - box[1]) < w * h * .04:
        return im, "photo"
    out = im.convert("RGBA")
    out.putalpha(alpha)
    return out.crop(box), "cut"


def load():
    try:
        return json.loads(INDEX.read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def ensure(sources):
    """Make the missing or outdated pictures for {key: Path} and return the whole index."""
    idx, new = load(), 0
    try:
        from PIL import Image
    except ImportError:
        print("cutouts: Pillow missing, the homepage keeps the original pictures")
        return idx
    for key, src in sources.items():
        try:
            v = hashlib.sha1(src.read_bytes()).hexdigest()[:8]
            if idx.get(key, {}).get("v") == v and (OUT / f"{key}.webp").exists():
                continue
            pic, kind = _cut(Image.open(src).convert("RGB"))
            pic.thumbnail((SIZE, SIZE), Image.LANCZOS)
            OUT.mkdir(parents=True, exist_ok=True)
            pic.save(OUT / f"{key}.webp", "WEBP", quality=78, method=4)
            idx[key] = {"k": kind, "w": pic.width, "h": pic.height, "v": v}
            new += 1
        except Exception as e:  # one bad picture must never stop the offers update
            print(f"cutouts: {key} kept as it is ({type(e).__name__}: {e})")
            idx.pop(key, None)
    if new:
        INDEX.write_text(json.dumps(idx, ensure_ascii=False, indent=0, sort_keys=True) + "\n", "utf-8", newline="\n")
    print(f"cutouts: {new} new")
    return idx
