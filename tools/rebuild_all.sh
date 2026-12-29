#!/usr/bin/env bash
# Rebuild everything that is generated from data/offers.json (used by the workflows).
set -euo pipefail
# drop offers from stores the site no longer carries (Noon) before anything is built from data/offers.json
# writing instructions the bot's caption model left at the start of a title ("يبدأ بالفائدة: ...") come off everywhere
python3 tools/fix_leaked_titles.py
python3 tools/drop_stores.py
# Pillow first: the homepage shelves cut the white background off the product pictures (tools/product_cutouts.py)
pip install --quiet pillow
python3 tools/build_home_cards.py 20
python3 tools/build_store_pages.py
# "offers under the customs limit" box of the customs calculator (was a server job that stopped in Nov 2026)
python3 tools/build_customs_deals.py
# explained Amazon product pages link to each other (they had 1-2 internal links, Search Console Dec 2026)
python3 tools/link_amazon_picks.py
# every offer page (and Amazon product page) links its store's guide hub; side menu gets the two hubs (Dec 2026)
python3 tools/link_offer_guides.py
python3 tools/seo_postprocess.py
# ended Amazon offers stay in Google as product guides, without the old price (before fix_product_schema)
python3 tools/amazon_evergreen.py
# offer pages without a price must not carry Product markup (Search Console needs offers/review/aggregateRating)
python3 tools/fix_product_schema.py
# offer pages the bot wrote but never added to data/offers.json: noindex them like expired offers
python3 tools/fix_orphan_offers.py
# noindex offer pages listed outside the bot's OFFERS block (e.g. re-added by hand, then archived by the bot again)
python3 tools/prune_sitemap_noindex.py
# the bot still writes offer pages in the old terracotta palette: repaint them green (owner's decision 28 Dec 2026)
python3 tools/green_theme.py
# ...and with the older header images: give them the homepage's logo (owner's request 28 Dec 2026)
python3 tools/unify_logo.py
# root pages let Google show their 1200 px cover large; new amazon-*.html pages get the line here (29 Dec 2026)
python3 tools/image_preview.py
# root pages carry style.css inside the page (owner's decision 10 Dec 2026); last, so it covers every page rebuilt above
python3 tools/inline_css.py
