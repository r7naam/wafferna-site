#!/usr/bin/env python3
"""One logo on every page (owner's request, 28 Dec 2026): the same SVG files, order and sizes as the homepage.
The offers bot still writes offer pages with the older PNG header, so rebuild_all.sh runs this after it.
Touches the header and side-menu logo only; logo.png stays the file named in the structured data.
Idempotent. Run from the repo root:  python3 tools/unify_logo.py [--check]
"""
import re
import sys

from green_theme import pages

V = "?v=2"  # same as index.html; raise it in both places when the logo files change
MARK = f"/logo-mark.svg{V}"
WORD = f"/logo-word.svg{V}"
LIGHT = f"/logo-mark-light.svg{V}"

HEADER = (f'<img class="mk" src="{MARK}" alt="" width="59" height="38">'
          f'<img src="{WORD}" alt="Wafferna" width="177" height="30">')
DRAWER = (f'<img class="mk" src="{LIGHT}" alt="" width="50" height="32" loading="lazy">'
          '<img src="/wordmark-light.png?v=2" alt="" width="150" height="26" loading="lazy">')

HEADER_RX = re.compile(r'(<a class="sh-logo"[^>]*>).*?(</a>)', re.S)
DRAWER_RX = re.compile(r'(<a class="dr-lg"[^>]*>).*?(</a>)', re.S)


def unify(t):
    t = HEADER_RX.sub(lambda m: m[1] + HEADER + m[2], t)
    return DRAWER_RX.sub(lambda m: m[1] + DRAWER + m[2], t)


def main():
    check, n = "--check" in sys.argv, 0
    for p in pages():
        t = p.read_text("utf-8")
        new = unify(t)
        if new != t:
            n += 1
            if not check:
                p.write_text(new, "utf-8", newline="\n")
    print(f"unify_logo: {n} page(s) " + ("with an older logo" if check else "updated"))
    return 1 if n and check else 0


if __name__ == "__main__":
    sys.exit(main())
