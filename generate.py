#!/usr/bin/env python3
"""Generate the TeachUAnything SEO/GEO product hub (static HTML, no JS rendering).

Usage: python3 generate.py
Add a product: append an entry to data/products.json (slug, name, price_usd,
pain_point, type, links[{platform,url}]), optionally drop a compressed cover at
assets/covers/<slug>.jpg, then re-run. Commit and push; GitHub Pages redeploys.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent
BASE = "https://jungluchen.github.io/teachuanythings-products"
PRODUCTS = json.loads((ROOT / "data/products.json").read_text())

def is_zh(p): return bool(re.search(r"[\u4e00-\u9fff]", p["name"]))
def category(p):
    n = p["name"]
    if p.get("type") == "exam-question-bank" or "題庫" in n:
        return "global-exam" if re.search(r"\b(AP|IB|SAT|ACT)\b", n) else "taiwan-exam"
    if "Notion" in n or p.get("type") == "notion-template": return "notion"
    return "tool"
CATS = {"tool": ("Small Tools", "小工具"), "notion": ("Notion Templates", "Notion 模板"),
        "taiwan-exam": ("Taiwan Exam Drills", "台灣教材"), "global-exam": ("AP / IB / SAT Drills", "全球教材")}
def short(p): return re.split(r"\s[—｜|]\s", p["name"])[0].strip()
def price_str(p, zh):
    if zh and p.get("price_twd"): return f"NT${p['price_twd']}（US${p['price_usd']}）"
    return f"US${p['price_usd']}"
def meta(p):
    zh = is_zh(p); s = short(p)
    if zh: return f"{s}：原創模擬互動題庫，即時批改、計時模考與錯題本，離線檔案下載，{price_str(p,True)}。非官方教材。"
    kind = {"tool": "a ready-to-use digital tool", "notion": "a Notion blueprint template",
            "global-exam": "an original-question exam drill with timed mock and wrong-question notebook"}[category(p)]
    return f"{s} is {kind}, delivered as an instant digital download for {price_str(p,False)}. Includes a step-by-step tutorial."
def faqs(p):
    zh, cat = is_zh(p), category(p)
    if zh:
        return [("這是官方考題嗎？", "不是。全部為依公開考綱撰寫的原創模擬題，非官方出版或背書，答案附詳解供練習參考。"),
                ("可以離線使用嗎？", "可以。購買後下載離線 HTML 檔案，用瀏覽器開啟即可作答，含即時批改、計時模考與錯題本，不需安裝軟體。"),
                ("有免費試讀嗎？", "教材附免費試讀單元，可先確認題型與介面再購買完整版；試讀入口見商店頁說明。"),
                ("價格與交付方式？", f"售價 {price_str(p,True)}，透過下方商店結帳後以電子檔案交付，無實體寄送。")]
    if cat == "global-exam":
        return [("Are these official exam questions?", "No. Every question is original practice material written for this drill. It is not affiliated with or endorsed by the College Board, IB, or any exam body; AP, SAT and IB names are used descriptively only."),
                ("How do I use it?", "Download the offline HTML file and open it in any modern browser. It includes instant grading, a timed mock, a wrong-question notebook and progress stats. No account or installation needed."),
                ("Is there a free trial?", "Yes, a free trial unit is included so you can check the question style and interface before buying the full version."),
                ("What does it cost?", f"{price_str(p,False)} as a one-time digital download via the store links below. No subscription.")]
    if cat == "notion":
        return [("Is this a one-click Notion duplicate link?", "It is a complete build blueprint (databases, properties, relations, rollups, formulas, views) plus CSV seed imports and a tutorial, so you can rebuild and adapt it in your own workspace. It is honestly labelled as a blueprint, not a one-click link."),
                ("What do I need?", "A free Notion account and a spreadsheet app to open the CSV seed files. The tutorial walks through setup step by step with examples."),
                ("Will it be updated?", "The version you buy is yours to keep offline. Fixes and improvements are released as new versions on the store pages."),
                ("What does it cost?", f"{price_str(p,False)} as a one-time digital download via the store links below.")]
    return [("What format is it?", "An instant digital download (offline file plus tutorial with worked examples and FAQ). Open it and use it right away; no subscription."),
            ("What software do I need?", "A modern web browser for the tool file. Any example spreadsheets or CSVs open in Excel, Google Sheets or LibreOffice."),
            ("Who is it for?", (p.get("pain_point") or "Anyone facing this exact problem who wants a single-purpose tool instead of a bloated bundle.")[:300]),
            ("What does it cost?", f"{price_str(p,False)} as a one-time digital download via the store links below.")]
def esc(s): return html.escape(str(s), quote=True)

CSS = "body{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;max-width:880px;margin:0 auto;padding:24px;line-height:1.65;color:#1a1a2e;background:#fff}img.cover{width:100%;border-radius:12px}h1{line-height:1.3}.price{font-size:1.4em;font-weight:700}.buy a{display:inline-block;margin:6px 8px 6px 0;padding:10px 18px;background:#6c3ce9;color:#fff;border-radius:8px;text-decoration:none}nav a{margin-right:14px}.card{border:1px solid #e5e5ef;border-radius:12px;padding:16px;margin:12px 0}.card img{width:100%;border-radius:8px}footer{color:#666;font-size:.9em;margin-top:40px}"

def page(p):
    zh, cat, s = is_zh(p), category(p), short(p)
    url = f"{BASE}/products/{p['slug']}/"
    title = (s if len(s) <= 62 else s[:62]) + ("｜TeachUAnything" if zh else " | TeachUAnything")
    desc = meta(p); cover = f"{BASE}/assets/covers/{p['slug']}.jpg"
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": desc,
          "image": cover, "brand": {"@type": "Brand", "name": "TeachUAnything"},
          "offers": {"@type": "Offer", "price": p["price_usd"], "priceCurrency": "USD",
                     "availability": "https://schema.org/InStock", "url": url}}
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs(p)]}
    buy = "".join(f'<a href="{esc(l["url"])}" rel="noopener">{esc(l["platform"])}</a>' for l in p["links"])
    faq_html = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faqs(p))
    pain = esc(p.get("pain_point") or "")
    disclaimer = ("<p>非官方教材：題目為原創模擬，與考試主辦單位無關。</p>" if zh and cat.endswith("exam")
                  else "<p>Unofficial practice material: original questions, not affiliated with or endorsed by any exam body.</p>" if cat == "global-exam" else "")
    return f"""<!DOCTYPE html>
<html lang="{'zh-Hant' if zh else 'en'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="product"><meta property="og:title" content="{esc(s)}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{cover}">
<meta property="og:url" content="{url}"><style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script></head>
<body><nav><a href="{BASE}/">TeachUAnything Products</a></nav>
<h1>{esc(p['name'])}</h1>
<img class="cover" src="../../assets/covers/{p['slug']}.jpg" alt="{esc(s)} cover">
<p class="price">{esc(price_str(p, zh))}</p><p>{esc(desc)}</p><p>{pain}</p>{disclaimer}
<p class="buy">{buy}</p>
<h2>{'常見問題' if zh else 'FAQ'}</h2>{faq_html}
<footer>TeachUAnything — small ready-to-use tools, Notion blueprints and original exam drills. Prices as listed on the store pages.</footer>
</body></html>"""

def main():
    for p in PRODUCTS:
        d = ROOT / "products" / p["slug"]; d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(p))
    sections = ""
    for cat, (en, zhname) in CATS.items():
        items = [p for p in PRODUCTS if category(p) == cat]
        cards = "".join(f'<div class="card"><a href="products/{p["slug"]}/"><img src="assets/covers/{p["slug"]}.jpg" alt="{esc(short(p))} cover"></a>'
                        f'<h3><a href="products/{p["slug"]}/">{esc(p["name"])}</a></h3><p>{esc(meta(p))}</p></div>' for p in items)
        sections += f"<h2>{en}（{zhname}）</h2>{cards}"
    index = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TeachUAnything Products — Tools, Notion Templates, Exam Drills</title>
<meta name="description" content="Small ready-to-use digital tools, Notion blueprint templates and original interactive exam drills (Taiwan exams, AP, IB, SAT) by TeachUAnything. Instant digital downloads from US$9.">
<link rel="canonical" href="{BASE}/"><meta property="og:type" content="website">
<meta property="og:title" content="TeachUAnything Products"><meta property="og:url" content="{BASE}/">
<meta property="og:description" content="Ready-to-use tools, Notion blueprints and original exam drills. Instant downloads from US$9.">
<style>{CSS}</style></head><body>
<h1>TeachUAnything Products</h1>
<p>Small ready-to-use digital tools, Notion blueprint templates, and original interactive exam drills for Taiwan exams and AP / IB / SAT. Every product is a one-time digital download with a tutorial; exam drills are unofficial original practice questions with instant grading, timed mocks and a wrong-question notebook.</p>
<p>開箱即用的小工具、Notion 建置藍圖模板、台灣與 AP/IB/SAT 原創互動題庫，電子檔案下載，附教學。</p>
{sections}
<footer>Stores: <a href="https://payhip.com/JungLuChen">Payhip</a> · <a href="https://ko-fi.com/jungluchen/shop">Ko-fi</a> · <a href="https://jungluchan.gumroad.com">Gumroad</a> · <a href="https://jungluchen.itch.io">itch.io</a></footer>
</body></html>"""
    (ROOT / "index.html").write_text(index)
    urls = [BASE + "/"] + [f"{BASE}/products/{p['slug']}/" for p in PRODUCTS]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"<url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n")
    bots = ["Googlebot", "Bingbot", "OAI-SearchBot", "PerplexityBot", "Claude-SearchBot", "*"]
    (ROOT / "robots.txt").write_text("".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {BASE}/sitemap.xml\n")
    llms = ["# TeachUAnything Products", "",
            "Small ready-to-use digital tools, Notion blueprint templates and original interactive exam drills (Taiwan exams, AP, IB, SAT). One-time digital downloads, mostly US$9-15, sold via Payhip, Ko-fi, Gumroad, itch.io and Shopee. Exam drills are unofficial original practice questions.", "", "## Products"]
    llms += [f"- [{p['name']}]({BASE}/products/{p['slug']}/): {meta(p)}" for p in PRODUCTS]
    (ROOT / "llms.txt").write_text("\n".join(llms) + "\n")
    print(f"generated {len(PRODUCTS)} product pages + index/sitemap/robots/llms")

if __name__ == "__main__": main()
