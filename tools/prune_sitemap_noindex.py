#!/usr/bin/env python3
"""Drop offer pages that carry noindex from sitemap.xml, outside the bot's OFFERS block only.

The server bot owns the lines between <!-- OFFERS:START --> and <!-- OFFERS:END --> and already leaves
archived offers out of them. Offer URLs added elsewhere in the file (for example by a one-off script that
put expired offers back into the index) stay there after the bot archives them again, and Search Console
then reports "submitted URL marked noindex" (check_guards.py error 1). The bot's block is never touched
here, so this cannot conflict with the bot's merge. Safe to run repeatedly. Run from the repo root.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- OFFERS:START -->", "<!-- OFFERS:END -->"
ENTRY = re.compile(r'\n[ \t]*<url><loc>https://wafferna\.com/(offers/offer-[^<]+\.html)</loc>.*?</url>', re.S)


def is_noindex(rel):
    p = ROOT / rel
    return p.exists() and 'name="robots" content="noindex' in p.read_text("utf-8", "ignore")


def prune(text, noindex):
    """Return (new_text, removed_paths). Only the parts outside the OFFERS block are edited."""
    removed = []

    def drop(m):
        if noindex(m.group(1)):
            removed.append(m.group(1))
            return ""
        return m.group(0)

    if START in text and END in text:
        a, b = text.index(START), text.index(END) + len(END)
        return ENTRY.sub(drop, text[:a]) + text[a:b] + ENTRY.sub(drop, text[b:]), removed
    return ENTRY.sub(drop, text), removed


def main():
    p = ROOT / "sitemap.xml"
    t = p.read_text("utf-8")
    n, removed = prune(t, is_noindex)
    if removed:
        p.write_text(n, "utf-8")
    print(f"sitemap: removed {len(removed)} noindex offer URLs outside the bot block")


if __name__ == "__main__":
    main()
