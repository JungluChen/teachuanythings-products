# TeachUAnything Products — SEO/GEO hub

Static product catalog at https://jungluchen.github.io/teachuanythings-products/
One indexable HTML page per product (Product + FAQ JSON-LD, canonical, OG tags),
linking to Payhip / Ko-fi / Gumroad / itch.io / Shopee checkout. No JS rendering,
so search and AI crawlers read the full content directly.

## Add a new product (production line)

1. Append an entry to `data/products.json`:
   `{"slug": "...", "name": "...", "price_usd": 12, "pain_point": "...", "type": "small-tool|notion-template|exam-question-bank", "links": [{"platform": "Payhip", "url": "https://..."}]}`
   (Taiwan exam products may add `"price_twd": 349`.)
2. Drop a compressed cover at `assets/covers/<slug>.jpg` (about 1024px wide, JPEG).
3. Run `python3 generate.py` — regenerates every product page, `index.html`,
   `sitemap.xml`, `robots.txt`, `llms.txt`.
4. `git add -A && git commit -m "add <slug>" && git push` — GitHub Pages redeploys.

Rules: prices/links must match the live store pages; never add ratings, reviews
or sales counts that are not real; exam drills stay labelled unofficial/original.
