#!/usr/bin/env python3
"""Shop-shelves palette (green + gold), chosen by the owner for the whole site on 28 Dec 2026.
The offers bot still writes offer pages with the old terracotta palette, so rebuild_all.sh runs this after it.
Swaps old colours for new ones in root pages and offers/*.html, and points offer pages at the current style.css.
Idempotent: no new colour is also an old one. Run from the repo root:  python3 tools/green_theme.py [--check]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VERSION = "35"  # raise it whenever style.css changes: offer pages load the file, root pages carry it inside
SKIP = {ROOT / "index.html", ROOT / "boba-bon.html"}  # the homepage has its own green design; boba-bon is another project

COLORS = {
    "#f4f3ee": "#EDF3DC", "#eeece2": "#EDF3DC",                                              # page
    "#423a33": "#20362A", "#3d3929": "#20362A", "#2b2620": "#20362A", "#2c2a1f": "#17523A",  # text
    "#c15f3c": "#1F6B4A", "#bd5d3a": "#1F6B4A",                                              # accent
    "#a44e30": "#17523A", "#9b4a2c": "#17523A", "#9a4a2e": "#17523A", "#a14c2e": "#17523A",  # accent, darker
    "#8f4326": "#124230", "#8f3f1f": "#124230",
    "#d6a62d": "#F1AE3D",                                                                    # gold
    "#e9dfc9": "#DCE8C3", "#e9dcc0": "#DCE8C3", "#d9eef2": "#DCE8C3", "#e8dfc8": "#E1ECC9", "#e2dccb": "#DCE8C3",
    "#f8f6ee": "#F9FCF1", "#fbfaf4": "#F9FCF1", "#f4efe1": "#F9FCF1", "#f3efe3": "#F9FCF1", "#f1efe2": "#F9FCF1",
    "#6f6a57": "#4F6556", "#5a5748": "#4F6556",                                              # quiet text
    "#d3d0c7": "#B9CB9C", "#e2dfd6": "#C9D8B0", "#e3dfd0": "#DCE8C3", "#b1ada1": "#9DB581",  # lines
    "#f3dfa8": "#FFE58F", "#f6e7bf": "#FFE58F", "#f6e7b8": "#FFE58F", "#6b4a0a": "#5E5421", "#5e4708": "#5E5421",
    "#f4ede4": "#E1ECC9",
}
RGB = {"66,58,51": "32,54,42", "244,243,238": "237,243,220", "243,239,227": "237,243,220", "193,95,60": "31,107,74",
       "164,78,48": "23,82,58", "214,166,45": "241,174,61", "20,18,10": "12,30,21"}
HEX_RX = re.compile("(?:" + "|".join(COLORS) + r")(?![0-9a-fA-F])", re.I)
RGB_RX = re.compile(r"(rgba?\()(" + "|".join(RGB) + r")(?=[,)])")
# a dark panel was the text brown; as a panel it becomes the awning's deep green, not the near-black text colour
PANEL_RX = re.compile(r"(background(?:-color)?:)\s*(?:#423a33|#3d3929)\b", re.I)
# "buy" buttons wore each store's black or red; the approved homepage paints them all green
BUY_RX = re.compile(r"(\.obtn(?:\.st-(?:amazon|aliexpress)|\[[^{}]*)\{background:)(?:#131921|#dc2a00)\b", re.I)
CSS_RX = re.compile(r"(style\.css\?v=)\d+")


def recolor(t):
    t = PANEL_RX.sub(r"\g<1>#17523A", t)
    t = BUY_RX.sub(r"\g<1>#1F6B4A", t)
    t = HEX_RX.sub(lambda m: COLORS[m[0].lower()], t)
    t = RGB_RX.sub(lambda m: m[1] + RGB[m[2]], t)
    return CSS_RX.sub(r"\g<1>" + CSS_VERSION, t)


def pages():
    return [p for p in sorted(ROOT.glob("*.html")) + sorted((ROOT / "offers").glob("*.html")) if p not in SKIP]


def main():
    n = 0
    for p in pages():
        t = p.read_text("utf-8")
        new = recolor(t)
        if new != t:
            n += 1
            if "--check" not in sys.argv:
                p.write_text(new, "utf-8", newline="\n")
    print(f"green_theme: {n} page(s) " + ("still in the old palette" if "--check" in sys.argv else "recoloured"))
    return 1 if n and "--check" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
