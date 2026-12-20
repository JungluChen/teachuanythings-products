#!/usr/bin/env python3
"""Generate the TeachUAnything SEO/GEO product hub (static HTML).

Usage: python3 generate.py
Add a product: append an entry to data/products.json (slug, name, price_usd,
pain_point, type, links[{platform,url}]), optionally drop a compressed cover at
assets/covers/<slug>.jpg, then re-run. Commit and push; GitHub Pages redeploys.
Content is server-rendered HTML (crawlers/AI read it without JS); the small
inline script only powers the category filter + search on the index.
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
CATS = {"tool": ("Small Tools", "小工具", "🧰"), "notion": ("Notion Templates", "Notion 模板", "🗂️"),
        "taiwan-exam": ("Taiwan Exam Drills", "台灣教材", "🇹🇼"), "global-exam": ("AP / IB / SAT Drills", "全球教材", "🌍")}
CAT_DESC = {"tool": "One pain point, one ready-to-use tool, tutorial included. 開箱即用，附教學。",
            "notion": "Complete build blueprints + CSV seed imports, honestly labelled. 建置藍圖＋種子匯入。",
            "taiwan-exam": "原創模擬互動題庫：即時批改、計時模考、錯題本。非官方教材。",
            "global-exam": "Original practice questions, timed mocks, wrong-question notebook. Unofficial."}
SUB = [
    ("gsat", "學測"), ("fintech", "證照"), ("osh", "證照"),
    ("police", "國考・公職"), ("post-office", "國考・公職"), ("teacher", "教甄"),
    ("ap-", "AP"), ("ib-", "IB"), ("sat", "SAT"), ("act", "ACT"),
    ("invoice", "Freelance"), ("rate", "Freelance"), ("scope", "Freelance"), ("quote-follow", "Freelance"),
    ("tax", "Freelance"), ("brand-deal", "Creators"), ("podcast", "Creators"), ("creator", "Creators"),
    ("shopify", "E-commerce"), ("etsy", "E-commerce"), ("stockout", "E-commerce"), ("wholesale", "E-commerce"), ("ad-", "E-commerce"),
    ("airbnb", "Local Business"), ("cleaning", "Local Business"), ("menu", "Local Business"), ("cake", "Local Business"),
    ("craft", "Local Business"), ("booth", "Local Business"), ("no-show", "Local Business"), ("review", "Local Business"),
    ("load", "Operations"), ("landlord", "Operations"), ("wedding", "Operations"), ("pet", "Operations"),
    ("grant", "Operations"), ("subcontractor", "Operations"), ("renovation", "Operations"), ("lesson", "Education"),
    ("polyglot", "Education"), ("ai-implementation", "AI Consulting"),
]
def subcategory(p):
    for k, v in SUB:
        if k in p["slug"]: return v
    return CATS[category(p)][0]
def short(p): return re.split(r"\s[—｜|]\s", p["name"])[0].strip()
def tagline(p):
    parts = re.split(r"\s[—｜|]\s", p["name"], maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""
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

CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{font-family:system-ui,-apple-system,'Segoe UI','Noto Sans TC',sans-serif;margin:0;color:#111;background:#fff;line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:#111;text-decoration:none}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}
header.top{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.92);backdrop-filter:blur(10px);border-bottom:1px solid #111}
header.top .wrap{display:flex;align-items:center;gap:14px;padding-top:14px;padding-bottom:14px;flex-wrap:wrap}
.logo{font-weight:800;letter-spacing:-.02em;font-size:1.05rem;color:#111}.logo span{font-weight:400;color:#777}
header.top nav{display:flex;gap:2px;flex-wrap:wrap;margin-left:auto}
header.top nav a{color:#444;font-size:.9rem;padding:6px 12px;border-radius:999px;transition:background .2s,color .2s}
header.top nav a:hover{background:#111;color:#fff}
.hero{border-bottom:1px solid #111;padding:64px 0 52px;background:#fff;color:#111}
.hero h1{font-size:clamp(2.1rem,5.5vw,3.6rem);line-height:1.08;letter-spacing:-.03em;font-weight:800;margin:0 0 18px;animation:rise .7s ease both}
.hero p{max-width:720px;color:#555;margin:0 0 8px;font-size:1.02rem;animation:rise .7s .12s ease both}
.stats{display:flex;gap:0;flex-wrap:wrap;margin-top:36px;border-top:1px solid #e3e3e3;animation:rise .7s .24s ease both}
.stats div{padding:16px 28px 4px 0;margin-right:28px}
.stats b{font-size:1.65rem;display:block;line-height:1.15;letter-spacing:-.02em}.stats span{color:#888;font-size:.8rem;text-transform:uppercase;letter-spacing:.08em}
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.toolbar{padding:22px 0 4px}
.pills{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.pill{border:1px solid #111;background:#fff;color:#111;border-radius:999px;padding:8px 16px;font-size:.93rem;cursor:pointer;font-family:inherit;transition:background .2s,color .2s,transform .15s}
.pill:hover{transform:translateY(-1px)}.pill.on{background:#111;color:#fff;font-weight:700}
.search{margin-left:auto;border:1px solid #ccc;border-radius:999px;padding:9px 16px;font-size:.95rem;min-width:215px;background:#fff;font-family:inherit;transition:border-color .2s}
.search:focus{outline:none;border-color:#111}
section.cat{padding:34px 0 6px}
.cat-head{display:flex;align-items:center;gap:12px;flex-wrap:wrap;border-top:2px solid #111;padding-top:18px}
.cat-head h2{font-size:1.45rem;margin:0;letter-spacing:-.02em}.count{border:1px solid #111;border-radius:999px;padding:1px 11px;font-size:.82rem;font-weight:700}
.cat-desc{color:#666;margin:6px 0 20px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(252px,1fr));gap:18px}
.card{background:#fff;border:1px solid #ddd;border-radius:4px;overflow:hidden;display:flex;flex-direction:column;transition:transform .25s ease,border-color .25s ease,box-shadow .25s ease;animation:rise .55s ease both}
.card:hover{transform:translateY(-4px);border-color:#111;box-shadow:6px 6px 0 #111}
.card .thumb{display:block;aspect-ratio:16/9;overflow:hidden;background:#f2f2f2;border-bottom:1px solid #eee}
.card .thumb img{width:100%;height:100%;object-fit:cover;display:block;filter:grayscale(35%);transition:transform .45s ease,filter .45s ease}
.card:hover .thumb img{transform:scale(1.05);filter:grayscale(0)}
.card .body{padding:14px 16px 16px;display:flex;flex-direction:column;gap:7px;flex:1}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{font-size:.7rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;border:1px solid #111;border-radius:999px;padding:2px 9px;color:#111}
.chip.sub{border-color:#ccc;color:#666}
.card h3{margin:0;font-size:1.02rem;line-height:1.35;letter-spacing:-.01em}.card h3 a{color:#111}
.card .tag{color:#666;font-size:.9rem;margin:0;flex:1}
.card .row{display:flex;align-items:center;justify-content:space-between;margin-top:8px;border-top:1px solid #eee;padding-top:10px}
.price{font-weight:800;font-size:1.1rem}.view{font-weight:700;font-size:.9rem}
.view:hover{text-decoration:underline;text-underline-offset:3px}
.empty{display:none;text-align:center;color:#666;padding:44px 0}
footer{margin-top:60px;background:#111;color:#aaa;padding:36px 0;font-size:.92rem}
footer a{color:#fff;text-decoration:underline;text-underline-offset:3px}
.crumbs{color:#777;font-size:.9rem;padding:20px 0 4px}.crumbs a{text-decoration:underline;text-underline-offset:3px}
.p-hero{display:grid;grid-template-columns:1.15fr 1fr;gap:36px;padding:16px 0 8px;align-items:start;animation:rise .6s ease both}
.p-hero img.cover{width:100%;border-radius:4px;border:1px solid #111;box-shadow:8px 8px 0 #111}
.p-hero h1{font-size:clamp(1.5rem,3vw,2.15rem);line-height:1.25;letter-spacing:-.02em;margin:12px 0}
.p-price{font-size:1.7rem;font-weight:800;margin:16px 0 4px}
.buy{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0}
.buy a{background:#111;color:#fff;font-weight:700;padding:12px 22px;border-radius:999px;transition:transform .15s,background .2s}
.buy a:hover{transform:translateY(-2px)}
.buy a.alt{background:#fff;color:#111;border:1.5px solid #111}
.note{background:#f6f6f6;border:1px solid #ddd;border-left:3px solid #111;border-radius:4px;padding:12px 16px;font-size:.92rem}
details{background:#fff;border:1px solid #ddd;border-radius:4px;padding:14px 18px;margin:10px 0;transition:border-color .2s}
details:hover{border-color:#111}
details summary{font-weight:700;cursor:pointer}details p{color:#444;margin:8px 0 2px}
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:18px;margin:18px 0 8px}
.gallery figure{margin:0;border:1px solid #ddd;border-radius:4px;overflow:hidden;background:#fff;transition:transform .25s ease,border-color .25s ease,box-shadow .25s ease;animation:rise .55s ease both}
.gallery figure:hover{transform:translateY(-4px);border-color:#111;box-shadow:6px 6px 0 #111}
.gallery img{width:100%;display:block;aspect-ratio:16/10;object-fit:cover;object-position:top}
.gallery figcaption{padding:9px 13px;font-size:.83rem;color:#555;border-top:1px solid #eee}
@media(max-width:820px){.p-hero{grid-template-columns:1fr}.search{margin-left:0;width:100%}.grid{grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:12px}.hero{padding:44px 0 38px}}
.grid .card:nth-child(1){animation-delay:0.04s}
.grid .card:nth-child(2){animation-delay:0.08s}
.grid .card:nth-child(3){animation-delay:0.12s}
.grid .card:nth-child(4){animation-delay:0.16s}
.grid .card:nth-child(5){animation-delay:0.20s}
.grid .card:nth-child(6){animation-delay:0.24s}
.grid .card:nth-child(7){animation-delay:0.28s}
.grid .card:nth-child(8){animation-delay:0.32s}
.grid .card:nth-child(9){animation-delay:0.36s}
.grid .card:nth-child(10){animation-delay:0.40s}
.grid .card:nth-child(11){animation-delay:0.44s}
.grid .card:nth-child(12){animation-delay:0.48s}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

def header():
    links = "".join(f'<a href="{BASE}/#{cat}">{CATS[cat][2]} {CATS[cat][0]}</a>' for cat in CATS)
    return (f'<header class="top"><div class="wrap"><a class="logo" href="{BASE}/">TeachU<span>Anything</span></a>'
            f'<nav>{links}</nav></div></header>')

def footer():
    return ('<footer><div class="wrap">TeachUAnything — small ready-to-use tools, Notion blueprints and original exam drills. '
            'Exam drills are unofficial original practice material. Prices as listed on the store pages.<br>'
            'Stores: <a href="https://payhip.com/JungLuChen">Payhip</a> · <a href="https://ko-fi.com/jungluchen/shop">Ko-fi</a> · '
            '<a href="https://jungluchan.gumroad.com">Gumroad</a> · <a href="https://jungluchen.itch.io">itch.io</a></div></footer>')

def page(p):
    zh, cat, s = is_zh(p), category(p), short(p)
    url = f"{BASE}/products/{p['slug']}/"
    title = (s if len(s) <= 62 else s[:62]) + ("｜TeachUAnything" if zh else " | TeachUAnything")
    desc = meta(p); cover = f"{BASE}/assets/covers/{p['slug']}.jpg"
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": desc,
          "image": cover, "brand": {"@type": "Brand", "name": "TeachUAnything"}, "category": CATS[cat][0],
          "offers": {"@type": "Offer", "price": p["price_usd"], "priceCurrency": "USD",
                     "availability": "https://schema.org/InStock", "url": url}}
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs(p)]}
    buy = "".join(f'<a href="{esc(l["url"])}" rel="noopener" class="{"alt" if i else ""}">{"購買於" if zh else "Buy on"} {esc(l["platform"])}</a>'
                  for i, l in enumerate(p["links"]))
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs(p))
    shot_dir = ROOT / "assets" / "screenshots" / p["slug"]
    shot_files = sorted(shot_dir.glob("*.jpg")) if shot_dir.is_dir() else []
    def cap(f):
        if f.name.startswith("n8n-"): return "n8n workflow diagram 流程圖 — " + f.stem[4:].replace("-", " ")
        return ("介面截圖" if zh else "Screenshot") + " — " + f.stem.replace("-", " ")
    gallery = ""
    if shot_files:
        figs = "".join(f'<figure><a href="../../assets/screenshots/{p["slug"]}/{f.name}"><img loading="lazy" src="../../assets/screenshots/{p["slug"]}/{f.name}" alt="{esc(s)} {esc(cap(f))}"></a><figcaption>{esc(cap(f))}</figcaption></figure>' for f in shot_files)
        gallery = f'<h2>{"截圖與流程圖" if zh else "Screenshots"}</h2><div class="gallery">{figs}</div>' 
    pain = esc(p.get("pain_point") or "")
    disclaimer = ('<p class="note">非官方教材：題目為依公開考綱撰寫的原創模擬，與考試主辦單位無關。</p>' if zh and cat.endswith("exam")
                  else '<p class="note">Unofficial practice material: original questions, not affiliated with or endorsed by any exam body.</p>' if cat == "global-exam" else "")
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
<body>{header()}
<main class="wrap">
<p class="crumbs"><a href="{BASE}/">Home</a> › <a href="{BASE}/#{cat}">{CATS[cat][2]} {CATS[cat][0]}（{CATS[cat][1]}）</a> › {esc(subcategory(p))}</p>
<div class="p-hero">
<img class="cover" src="../../assets/covers/{p['slug']}.jpg" alt="{esc(s)} cover">
<div>
<div class="chips"><span class="chip">{CATS[cat][2]} {CATS[cat][0]}</span><span class="chip sub">{esc(subcategory(p))}</span></div>
<h1>{esc(p['name'])}</h1>
<p>{esc(desc)}</p><p>{pain}</p>{disclaimer}
<p class="p-price">{esc(price_str(p, zh))}</p>
<p class="buy">{buy}</p>
<p style="color:#5c5c74;font-size:.9rem">{'電子檔案即時交付，附教學。' if zh else 'Instant digital download, tutorial included. One-time payment, no subscription.'}</p>
</div></div>
{gallery}
<h2>{'常見問題' if zh else 'FAQ'}</h2>{faq_html}
</main>{footer()}</body></html>"""

def card(p):
    cat = category(p)
    search = esc((p["name"] + " " + subcategory(p) + " " + CATS[cat][0] + " " + CATS[cat][1]).lower())
    return (f'<article class="card" data-cat="{cat}" data-search="{search}">'
            f'<a class="thumb" href="products/{p["slug"]}/"><img loading="lazy" src="assets/covers/{p["slug"]}.jpg" alt="{esc(short(p))} cover"></a>'
            f'<div class="body"><div class="chips"><span class="chip">{CATS[cat][2]} {CATS[cat][1]}</span>'
            f'<span class="chip sub">{esc(subcategory(p))}</span></div>'
            f'<h3><a href="products/{p["slug"]}/">{esc(short(p))}</a></h3>'
            f'<p class="tag">{esc(tagline(p) or meta(p))}</p>'
            f'<div class="row"><span class="price">{esc(price_str(p, is_zh(p)))}</span>'
            f'<a class="view" href="products/{p["slug"]}/">View →</a></div></div></article>')

def main():
    for p in PRODUCTS:
        d = ROOT / "products" / p["slug"]; d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(p))
    counts = {cat: sum(1 for p in PRODUCTS if category(p) == cat) for cat in CATS}
    pills = f'<button class="pill on" data-filter="all">All 全部 · {len(PRODUCTS)}</button>' + "".join(
        f'<button class="pill" data-filter="{cat}">{CATS[cat][2]} {CATS[cat][0]} {CATS[cat][1]} · {counts[cat]}</button>' for cat in CATS)
    sections = ""
    for cat, (en, zhname, icon) in CATS.items():
        items = [p for p in PRODUCTS if category(p) == cat]
        sections += (f'<section class="cat" id="{cat}" data-section="{cat}"><div class="cat-head">'
                     f'<h2>{icon} {en}（{zhname}）</h2><span class="count">{len(items)} products</span></div>'
                     f'<p class="cat-desc">{CAT_DESC[cat]}</p>'
                     f'<div class="grid">{"".join(card(p) for p in items)}</div></section>')
    index = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TeachUAnything Products — Tools, Notion Templates, Exam Drills</title>
<meta name="description" content="Small ready-to-use digital tools, Notion blueprint templates and original interactive exam drills (Taiwan exams, AP, IB, SAT) by TeachUAnything. Instant digital downloads from US$9.">
<link rel="canonical" href="{BASE}/"><meta property="og:type" content="website">
<meta property="og:title" content="TeachUAnything Products"><meta property="og:url" content="{BASE}/">
<meta property="og:description" content="Ready-to-use tools, Notion blueprints and original exam drills. Instant downloads from US$9.">
<style>{CSS}</style></head><body>{header()}
<div class="hero"><div class="wrap">
<h1>Small tools. Honest templates.<br>Exam drills that grade themselves.</h1>
<p>開箱即用的小工具、Notion 建置藍圖、台灣與 AP/IB/SAT 原創互動題庫——電子檔案即時下載，附教學，一次買斷不訂閱。</p>
<p>Every product solves one concrete problem, ships with a tutorial, and is priced below the big-name alternatives.</p>
<div class="stats"><div><b>{len(PRODUCTS)}</b><span>products</span></div>
<div><b>{counts['tool']}</b><span>small tools</span></div>
<div><b>{counts['notion']}</b><span>Notion templates</span></div>
<div><b>{counts['taiwan-exam'] + counts['global-exam']}</b><span>exam drills</span></div>
<div><b>US$9+</b><span>one-time, no subscription</span></div></div>
</div></div>
<main class="wrap">
<div class="toolbar"><div class="pills">{pills}
<input class="search" id="q" type="search" placeholder="Search products… 搜尋產品" aria-label="Search products"></div></div>
{sections}
<p class="empty" id="empty">No products match. 找不到符合的產品，換個關鍵字試試。</p>
</main>{footer()}
<script>
const pills=[...document.querySelectorAll('.pill')],cards=[...document.querySelectorAll('.card')],
secs=[...document.querySelectorAll('section.cat')],q=document.getElementById('q');let f='all';
function apply(){{const s=q.value.trim().toLowerCase();let any=false;
cards.forEach(c=>{{const ok=(f==='all'||c.dataset.cat===f)&&(!s||c.dataset.search.includes(s));
c.style.display=ok?'':'none';if(ok)any=true}});
secs.forEach(sec=>{{sec.style.display=[...sec.querySelectorAll('.card')].some(c=>c.style.display!=='none')?'':'none'}});
document.getElementById('empty').style.display=any?'none':'block'}}
pills.forEach(b=>b.onclick=()=>{{pills.forEach(x=>x.classList.remove('on'));b.classList.add('on');f=b.dataset.filter;apply()}});
q.oninput=apply;
const h=location.hash.slice(1),hb=h&&document.querySelector('[data-filter="'+h+'"]');if(hb)hb.click();
</script></body></html>"""
    (ROOT / "index.html").write_text(index)
    urls = [BASE + "/"] + [f"{BASE}/products/{p['slug']}/" for p in PRODUCTS]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"<url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n")
    bots = ["Googlebot", "Bingbot", "OAI-SearchBot", "PerplexityBot", "Claude-SearchBot", "*"]
    (ROOT / "robots.txt").write_text("".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {BASE}/sitemap.xml\n")
    llms = ["# TeachUAnything Products", "",
            "Small ready-to-use digital tools, Notion blueprint templates and original interactive exam drills (Taiwan exams, AP, IB, SAT). One-time digital downloads, mostly US$9-15, sold via Payhip, Ko-fi, Gumroad, itch.io and Shopee. Exam drills are unofficial original practice questions.", ""]
    for cat, (en, zhname, icon) in CATS.items():
        llms += [f"## {en} ({zhname})", ""]
        llms += [f"- [{p['name']}]({BASE}/products/{p['slug']}/): {meta(p)}" for p in PRODUCTS if category(p) == cat]
        llms += [""]
    (ROOT / "llms.txt").write_text("\n".join(llms) + "\n")
    print(f"generated {len(PRODUCTS)} product pages + index/sitemap/robots/llms; counts={counts}")

if __name__ == "__main__": main()
