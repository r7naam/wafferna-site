#!/usr/bin/env python3
"""Put style.css inside every page in the site root (see wf_lib.inline_site_css). Idempotent.
Run from the repo root after editing style.css:  python3 tools/inline_css.py
  --check   change nothing; list the pages that still load style.css as a file or carry an older copy, exit 1 if any
Pages under offers/ are the bot's and are never touched (they keep loading /style.css).
"""
import sys
from wf_lib import ROOT, CSS_LINK_RX, CSS_BLOCK_RX, site_css, inline_site_css

LF = chr(10)  # keep the repo's LF line endings when this runs on Windows


def stale_pages(css=None):
    """(page, reason) for every root page whose style is not the current style.css inside the page."""
    css = site_css() if css is None else css
    out = []
    for p in sorted(ROOT.glob("*.html")):
        t = p.read_text("utf-8")
        if CSS_LINK_RX.search(t):
            out.append((p.name, "loads style.css as a file"))
        elif CSS_BLOCK_RX.search(t) and inline_site_css(t, css) != t:
            out.append((p.name, "carries an older copy of style.css"))
    return out


def main():
    css = site_css()
    if "--check" in sys.argv:
        bad = stale_pages(css)
        for name, why in bad:
            print(f"{name}: {why}")
        print(f"inline_css --check: {len(bad)} page(s) to update")
        return 1 if bad else 0
    changed = 0
    for p in sorted(ROOT.glob("*.html")):
        t = p.read_text("utf-8")
        new = inline_site_css(t, css)
        if new != t:
            p.write_text(new, "utf-8", newline=LF)
            changed += 1
    print(f"inline_css: {changed} page(s) updated, style.css inside the page is {len(css.encode())} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
