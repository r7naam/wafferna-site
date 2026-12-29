#!/usr/bin/env python3
"""Let Google show the big cover of every page in the site root (see wf_lib.allow_large_image). Idempotent.
Run from the repo root after adding a page:  python3 tools/image_preview.py
  --check   change nothing; list the pages without the line, exit 1 if any
Pages with noindex keep their own robots line. Pages under offers/ are the bot's and are never touched (their product
pictures are 720 px wide, below the 1200 px Google asks for).
"""
import sys
from wf_lib import ROOT, allow_large_image

LF = chr(10)  # keep the repo's LF line endings when this runs on Windows


def pages_without():
    """Names of the root pages that Google may only show with a small picture."""
    return [p.name for p in sorted(ROOT.glob("*.html")) if allow_large_image(t := p.read_text("utf-8")) != t]


def main():
    names = pages_without()
    if "--check" in sys.argv:
        for name in names:
            print(f"{name}: no max-image-preview line")
        print(f"image_preview --check: {len(names)} page(s) to update")
        return 1 if names else 0
    for name in names:
        p = ROOT / name
        p.write_text(allow_large_image(p.read_text("utf-8")), "utf-8", newline=LF)
    print(f"image_preview: {len(names)} page(s) updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
