#!/usr/bin/env python3
"""Strip writing instructions that leaked into offer titles (wf_lib.clean_title), everywhere they show.

The offers bot's caption model sometimes starts a title with its own instruction ("يبدأ بالفائدة: حذاء ...").
The title then shows on the offer cards of the homepage, the store pages, the "عروض أخرى" lists of every
offer page, image alt texts and posts.json. This tool finds such titles in data/offers.json and removes the
leaked prefix in every file it appears in, by exact text (prefix + the start of the real title), so nothing
else on the pages changes. Runs first in tools/rebuild_all.sh, so a title the bot sends again is fixed too.
Run from the repo root:  python3 tools/fix_leaked_titles.py
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wf_lib import LEAKED_TITLE_PREFIX, clean_title

ROOT = Path(__file__).resolve().parent.parent
ANCHOR = 24  # characters of the real title kept with the prefix, so the match is that offer's title only

def replacements(titles):
    """[(leaked text, clean text)] for every title that starts with a leaked instruction."""
    out = {}
    for t in titles:
        new = clean_title(t)
        if new != t:
            prefix = t[: len(t) - len(new)]
            head = new[:ANCHOR]
            out[prefix + head] = head
            stripped = prefix.strip()  # the same prefix where spacing differs (cards, alt texts)
            out.setdefault(stripped + " " + head, head)
    return sorted(out.items(), key=lambda kv: -len(kv[0]))

def files():
    yield ROOT / "data/offers.json"
    yield ROOT / "posts.json"
    yield from sorted(ROOT.glob("*.html"))
    yield from sorted((ROOT / "offers").glob("*.html"))

def main():
    offers = json.loads((ROOT / "data/offers.json").read_text("utf-8"))
    reps = replacements(o.get("title", "") for o in offers)
    if not reps:
        print("fix_leaked_titles: no leaked titles")
        return
    changed = 0
    for p in files():
        if not p.exists():
            continue
        t = p.read_text("utf-8")
        new = t
        for old, good in reps:
            new = new.replace(old, good)
        if new != t:
            p.write_text(new, "utf-8")
            changed += 1
    print(f"fix_leaked_titles: {len({g for _, g in reps})} titles cleaned in {changed} files")
    left = [o["id"] for o in json.loads((ROOT / "data/offers.json").read_text("utf-8"))
            if LEAKED_TITLE_PREFIX.match(o.get("title", "")) and clean_title(o["title"]) != o["title"]]
    if left:
        print("fix_leaked_titles: still leaked (check by hand):", ", ".join(left))

if __name__ == "__main__":
    main()
