"""
Build the site's generated pages from the latest prices.

Run after update_prices.py (the Sunday GitHub workflow does this):
    python build_pages.py

Reads:
  index.html          FALLBACK_ITEMS / FALLBACK_WEEK (this week's prices + snark)
  data/history.json   dated readings saved by update_prices.py
  site_content.py     hand-written text for each item page

Writes:
  prices/<id>.html    one page per item (price, history table, chart, write-up)
  prices/index.html   hub page listing every item
  share/og-<id>.png   social preview image per item
  sitemap.xml         every public page, with this week's date on the price pages
"""
import html
import json
import os
import re
import textwrap
from datetime import date, datetime

from PIL import Image, ImageDraw, ImageFont

from site_content import CONTENT

SITE_URL  = "https://whatdideggsdonow.com"
ROOT      = os.path.dirname(os.path.abspath(__file__))
PRICES    = os.path.join(ROOT, "prices")
SHARE     = os.path.join(ROOT, "share")
ADSENSE   = "ca-pub-1909404035899560"
GA_ID     = "G-4MFGPQD2MM"
TODAY     = date.today().isoformat()
e         = html.escape

# ── Colors ─────────────────────────────────────────────────────
BG      = "#FFFEF5"
YOLK    = "#F4C430"
YOLK_DK = "#D4A820"
DARK    = "#1A1A1A"
MID     = "#555555"
UP      = "#E53935"
DOWN    = "#2E7D32"
FLAT    = "#888888"

# ── Fonts (DejaVu on Linux/GitHub runner, Windows fallbacks) ───
def _font(*candidates):
    for c in candidates:
        if os.path.exists(c):
            return c
    raise FileNotFoundError(f"None of these fonts found: {candidates}")

_WIN    = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
BOLD    = _font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  os.path.join(_WIN, "arialbd.ttf"))
REG     = _font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",       os.path.join(_WIN, "arial.ttf"))
SERIF_B = _font("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", os.path.join(_WIN, "georgiab.ttf"))


# ── Data ───────────────────────────────────────────────────────
def load_site_data(path=os.path.join(ROOT, "index.html")):
    """Return (items, week_string) from the FALLBACK data in index.html."""
    with open(path, encoding="utf-8") as f:
        return parse_site_html(f.read())


def parse_site_html(page):
    """Return (items, week_string) from the FALLBACK data in a copy of index.html."""
    week  = re.search(r'const FALLBACK_WEEK = "([^"]+)";', page).group(1)
    block = re.search(r"const FALLBACK_ITEMS = (\[[\s\S]+?\]);", page).group(1)
    # JS object literal -> JSON: quote bare keys (not inside strings), drop trailing commas
    STR   = r'"(?:\\.|[^"\\])*"'
    block = re.sub(STR + r'|([A-Za-z_]+)(?=\s*:)',
                   lambda m: f'"{m.group(1)}"' if m.group(1) else m.group(0), block)
    block = re.sub(STR + r'|,(\s*[\]}])',
                   lambda m: m.group(1) if m.group(1) is not None else m.group(0), block)
    return json.loads(block), week


def load_history(path=os.path.join(ROOT, "data", "history.json")):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def pct(a, b):
    return (a - b) / b * 100 if b else 0.0


def trend(a, b):
    d = a - b
    return "flat" if abs(d) < 0.005 else ("up" if d > 0 else "down")


def weekly(item_id):
    return CONTENT[item_id]["source"] == "EIA"


def fmt_date(iso, is_weekly):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return f"{d:%b} {d.day}, {d.year}" if is_weekly else f"{d:%B %Y}"


def period_word(item_id):
    return "last week" if weekly(item_id) else "last month"


# ── Social preview image ───────────────────────────────────────
def tint(hex_color, amount=0.13):
    """Light tint of hex_color over the background (RGB images ignore alpha)."""
    c  = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    bg = [int(BG[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(round(b + (x - b) * amount) for x, b in zip(c, bg))


def make_image(item):
    W, H = 1200, 630
    img  = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    t     = trend(item["current"], item["previous"])
    chg   = pct(item["current"], item["previous"])
    color = UP if t == "up" else (DOWN if t == "down" else FLAT)
    arrow = "UP" if t == "up" else ("DOWN" if t == "down" else "FLAT")
    sign  = "+" if chg >= 0 else ""

    draw.ellipse([880, -100, 1280, 300], fill=YOLK)
    draw.ellipse([960, -30, 1200, 210], fill="#FAD84A")
    draw.ellipse([-60, 400, 180, 660], fill=YOLK)

    name_font  = ImageFont.truetype(SERIF_B, 88)
    sub_font   = ImageFont.truetype(BOLD, 34)
    price_font = ImageFont.truetype(BOLD, 72)
    tag_font   = ImageFont.truetype(BOLD, 38)
    tiny_font  = ImageFont.truetype(REG, 26)

    draw.text((100, 80), item["name"], font=name_font, fill=DARK)
    draw.text((100, 185), item["unit"], font=sub_font, fill=MID)
    draw.rectangle([100, 230, 560, 234], fill=YOLK_DK)
    draw.text((100, 255), f"${item['current']:.2f}", font=price_font, fill=DARK)

    badge_txt = f"{arrow} {sign}{chg:.1f}% vs {period_word(item['id'])}"
    bbox = draw.textbbox((0, 0), badge_txt, font=tag_font)
    bx, by = 100, 348
    bw, bh = bbox[2] - bbox[0] + 24, bbox[3] - bbox[1] + 16
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10,
                           fill=tint(color), outline=color, width=2)
    draw.text((bx + 12 - bbox[0], by + 8 - bbox[1]), badge_txt, font=tag_font, fill=color)

    y = 430
    for line in textwrap.wrap(item["snark"], width=58)[:2]:
        draw.text((100, y), line, font=tiny_font, fill=MID)
        y += 34

    draw.text((100, 585), "whatdideggsdonow.com", font=tiny_font, fill="#BBBBBB")
    os.makedirs(SHARE, exist_ok=True)
    img.save(os.path.join(SHARE, f"og-{item['id']}.png"), "PNG", optimize=True)


# ── Shared page shell ──────────────────────────────────────────
FAVICON = ("data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22>"
           "<text y=%22.9em%22 font-size=%2290%22>🥚</text></svg>")

CSS = """
    :root { --yolk:#F4C430; --yolk-dark:#D4A820; --yolk-light:#FDF3C0; --bg:#FFFEF5; --card-bg:#FFFFFF;
            --dark:#1A1A1A; --mid:#555555; --light:#999999; --border:#EBEBEB; --radius:16px;
            --shadow:0 2px 16px rgba(0,0,0,0.07); --up:#E53935; --down:#2E7D32; --flat:#888888; }
    * { box-sizing:border-box; margin:0; padding:0; }
    body { font-family:'Inter',sans-serif; background:var(--bg); color:var(--dark); min-height:100vh; }
    .site-header { background:var(--dark); color:white; padding:0 24px; }
    .header-inner { max-width:1100px; margin:0 auto; padding:24px 0; display:flex; align-items:center;
                    justify-content:space-between; flex-wrap:wrap; gap:16px; }
    .logo-link { text-decoration:none; }
    .logo { font-family:'Chewy',sans-serif; font-size:clamp(20px,3vw,32px); font-weight:800; color:var(--yolk); }
    .top-nav { display:flex; gap:18px; flex-wrap:wrap; }
    .top-nav a { color:#aaa; font-size:14px; text-decoration:none; font-weight:500; }
    .top-nav a:hover { color:var(--yolk); }
    .back-link { color:#aaa; font-size:14px; text-decoration:none; font-weight:500; }
    .back-link:hover { color:var(--yolk); }
    .main { max-width:780px; margin:0 auto; padding:40px 24px 80px; }
    .crumbs { font-size:13px; color:var(--light); margin-bottom:20px; }
    .crumbs a { color:var(--light); font-weight:500; text-decoration:none; }
    .crumbs a:hover { color:var(--yolk-dark); }
    .page-title { font-family:'Chewy',sans-serif; font-size:clamp(32px,5vw,52px); font-weight:800;
                  margin-bottom:8px; line-height:1.15; }
    .page-subtitle { font-size:16px; color:var(--light); margin-bottom:32px; }
    h2 { font-family:'Chewy',sans-serif; font-size:24px; font-weight:800; margin:44px 0 14px; }
    p { font-size:15px; color:var(--mid); line-height:1.8; margin-bottom:16px; }
    a { color:var(--dark); font-weight:600; }
    a:hover { color:var(--yolk-dark); }
    ul.tips { margin:0 0 16px 20px; }
    .dl-btn { display:inline-block; background:var(--yolk); color:var(--dark); border-radius:100px; padding:10px 20px;
              font-weight:800; text-decoration:none; font-size:15px; margin:4px 0 10px; }
    .dl-btn:hover { background:var(--yolk-dark); }
    .cite { background:#f6f4ee; border:1px solid var(--border); border-radius:10px; padding:14px 16px; font-size:14px;
            line-height:1.6; color:var(--dark); margin:8px 0; word-break:break-word; }
    .cite-label { font-size:12px; font-weight:700; letter-spacing:.5px; text-transform:uppercase; color:var(--light); margin-top:14px; }
    .copy-btn { background:none; border:1px solid var(--border); border-radius:100px; padding:5px 12px; font-size:13px;
                cursor:pointer; color:var(--mid); font-family:inherit; }
    .copy-btn:hover { border-color:var(--yolk); }
    ul.tips li { font-size:15px; color:var(--mid); line-height:1.8; margin-bottom:6px; }
    .panel { background:var(--card-bg); border:1px solid var(--border); border-radius:var(--radius);
             box-shadow:var(--shadow); padding:28px; }
    .price-row { display:flex; align-items:baseline; gap:16px; flex-wrap:wrap; }
    .price { font-size:56px; font-weight:900; line-height:1; }
    .per { font-size:15px; color:var(--light); }
    .badge { display:inline-block; font-size:14px; font-weight:700; padding:6px 12px; border-radius:20px; }
    .badge.up { background:#FDECEA; color:var(--up); } .badge.down { background:#E8F5E9; color:var(--down); }
    .badge.flat { background:#F2F2F2; color:var(--flat); }
    .stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-top:22px; }
    .stat { background:var(--bg); border-radius:12px; padding:12px 14px; }
    .stat-label { font-size:12px; color:var(--light); text-transform:uppercase; letter-spacing:.4px; }
    .stat-value { font-size:18px; font-weight:700; margin-top:2px; }
    .snark { font-size:15px; color:var(--mid); line-height:1.6; font-style:italic; border-left:3px solid var(--yolk);
             padding-left:14px; margin:22px 0 0; }
    .asof { font-size:12px; color:var(--light); margin-top:16px; margin-bottom:0; }
    .chart { width:100%; height:auto; display:block; margin-top:8px; }
    table { width:100%; border-collapse:collapse; font-size:14px; margin-top:8px; }
    th, td { text-align:left; padding:10px 8px; border-bottom:1px solid var(--border); }
    th { font-size:12px; color:var(--light); text-transform:uppercase; letter-spacing:.4px; font-weight:600; }
    td.num, th.num { text-align:right; font-variant-numeric:tabular-nums; }
    td.up { color:var(--up); } td.down { color:var(--down); } td.flat { color:var(--flat); }
    .others { display:flex; flex-wrap:wrap; gap:10px; margin-top:12px; }
    .pill { background:var(--card-bg); border:1px solid var(--border); border-radius:100px; padding:6px 14px;
            font-size:14px; font-weight:600; text-decoration:none; box-shadow:var(--shadow); }
    .hub { display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); gap:16px; margin-top:8px; }
    .hub-card { display:block; text-decoration:none; background:var(--card-bg); border:1px solid var(--border);
                border-radius:var(--radius); box-shadow:var(--shadow); padding:20px; }
    .hub-card:hover { border-color:var(--yolk); }
    .hub-name { font-size:16px; font-weight:700; color:var(--dark); }
    .hub-price { font-size:28px; font-weight:900; color:var(--dark); margin:6px 0; }
    .site-footer { background:var(--dark); color:#666; padding:32px 24px; text-align:center; font-size:13px; line-height:1.7; }
    .footer-logo { font-family:'Chewy',sans-serif; font-size:18px; font-weight:800; color:var(--yolk); margin-bottom:8px; }
    .footer-nav { display:flex; gap:20px; justify-content:center; flex-wrap:wrap; margin:12px 0; }
    .footer-nav a { color:#777; font-size:13px; text-decoration:none; font-weight:500; }
    .footer-nav a:hover { color:var(--yolk); }
    .site-footer p { color:#666; font-size:13px; margin-bottom:4px; }
    .footer-copy { margin-top:8px; font-size:11px !important; color:#444 !important; }
    @media (max-width:600px) { .main { padding:28px 20px 60px; } .price { font-size:44px; } .panel { padding:20px; } }
"""


def page(title, description, path, body, og_title=None, og_desc=None, og_image=None, json_ld=None):
    url   = f"{SITE_URL}{path}"
    image = og_image or f"{SITE_URL}/og-image.png"
    ld    = (f'\n  <script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>'
             if json_ld else "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}" />
  <link rel="canonical" href="{url}" />
  <link rel="icon" href="{FAVICON}" />
  <meta property="og:title" content="{e(og_title or title)}" />
  <meta property="og:description" content="{e(og_desc or description)}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{image}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:site_name" content="What Did Eggs Do Now?" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(og_title or title)}" />
  <meta name="twitter:description" content="{e(og_desc or description)}" />
  <meta name="twitter:image" content="{image}" />{ld}
  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{GA_ID}');
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;900&family=Chewy&display=swap" rel="stylesheet" />
  <style>{CSS}  </style>
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}"
     crossorigin="anonymous"></script>
</head>
<body>
<header class="site-header">
  <div class="header-inner">
    <a href="/" class="logo-link"><div class="logo">🥚 What Did Eggs Do Now?</div></a>
    <nav class="top-nav"><a href="/">This Week</a><a href="/prices/">Prices</a><a href="/weekly/">Weekly Recaps</a><a href="/articles/">Articles</a><a href="/about">About</a></nav>
  </div>
</header>
<main class="main">
{body}
</main>
<footer class="site-footer">
  <div class="footer-logo">🥚 What Did Eggs Do Now?</div>
  <p>A weekly public service for people who gasp at their grocery receipts.</p>
  <nav class="footer-nav">
    <a href="/">Home</a>
    <a href="/prices/">All Prices</a>
    <a href="/weekly/">Weekly Recaps</a>
    <a href="/articles/">Articles</a>
    <a href="/about">About</a>
    <a href="/contact">Contact</a>
    <a href="/privacy">Privacy Policy</a>
  </nav>
  <p>Data: <a href="https://fred.stlouisfed.org" target="_blank" rel="noopener" style="color:#777;">FRED</a> · <a href="https://www.bls.gov/cpi/" target="_blank" rel="noopener" style="color:#777;">BLS CPI</a> · <a href="https://www.eia.gov" target="_blank" rel="noopener" style="color:#777;">EIA</a></p>
  <p class="footer-copy">© {date.today().year} What Did Eggs Do Now. All prices are national averages and approximate. Not financial advice. We're just sad about groceries.</p>
</footer>
</body>
</html>
"""


# ── Item page pieces ───────────────────────────────────────────
def chart_svg(series, is_weekly, label):
    """Simple line chart of the dated readings (oldest -> newest)."""
    if len(series) < 2:
        return ""
    W, H, L, R, T, B = 720, 240, 56, 16, 16, 34
    vals = [v for _, v in series]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.15 or 0.25
    lo, hi = lo - pad, hi + pad
    x = lambda i: L + i * (W - L - R) / (len(series) - 1)
    y = lambda v: T + (hi - v) * (H - T - B) / (hi - lo)
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, (_, v) in enumerate(series))
    area = f"{x(0):.1f},{H - B} {pts} {x(len(series) - 1):.1f},{H - B}"
    grid = ""
    for k in range(4):
        gv = lo + pad + k * (hi - lo - 2 * pad) / 3
        gy = y(gv)
        grid += (f'<line x1="{L}" x2="{W - R}" y1="{gy:.1f}" y2="{gy:.1f}" stroke="#EBEBEB"/>'
                 f'<text x="{L - 8}" y="{gy + 4:.1f}" text-anchor="end" font-size="12" fill="#999">${gv:.2f}</text>')
    first, last = fmt_date(series[0][0], is_weekly), fmt_date(series[-1][0], is_weekly)
    lx, ly = x(len(series) - 1), y(series[-1][1])
    return f"""<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="{e(label)}">
  {grid}
  <polygon points="{area}" fill="#FDF3C0" opacity="0.7"/>
  <polyline points="{pts}" fill="none" stroke="#D4A820" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>
  <circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" fill="#1A1A1A"/>
  <text x="{L}" y="{H - 10}" font-size="12" fill="#999">{e(first)}</text>
  <text x="{W - R}" y="{H - 10}" font-size="12" fill="#999" text-anchor="end">{e(last)}</text>
</svg>"""


def history_table(series, is_weekly, rows=13):
    recent = series[-(rows + 1):]
    max_gap = 10 if is_weekly else 45   # days between consecutive readings
    out = []
    for i in range(len(recent) - 1, 0, -1):
        d, v = recent[i]
        pd_, prev = recent[i - 1]
        gap = (datetime.strptime(d, "%Y-%m-%d") - datetime.strptime(pd_, "%Y-%m-%d")).days
        if gap > max_gap:
            # A period was skipped (e.g. no BLS data for October 2025): don't show a
            # multi-period change as if it were one period, and show the missing row.
            out.append(f'<tr><td>{e(fmt_date(d, is_weekly))}</td><td class="num">${v:.2f}</td>'
                       f'<td class="num flat">—</td></tr>')
            m = datetime.strptime(pd_, "%Y-%m-%d")
            missing = f"{m.year + (m.month // 12)}-{m.month % 12 + 1:02d}-01"
            if not is_weekly and missing < d:
                note = " (government shutdown)" if missing == "2025-10-01" else ""
                out.append(f'<tr><td>{e(fmt_date(missing, False))}</td>'
                           f'<td class="num flat" colspan="2">Not published{note}</td></tr>')
            continue
        ch = pct(v, prev)
        cls = trend(v, prev)
        out.append(f'<tr><td>{e(fmt_date(d, is_weekly))}</td><td class="num">${v:.2f}</td>'
                   f'<td class="num {cls}">{"+" if ch >= 0 else ""}{ch:.1f}%</td></tr>')
    head = "Week of" if is_weekly else "Month"
    return (f'<table><thead><tr><th>{head}</th><th class="num">Price</th><th class="num">Change</th></tr></thead>'
            f'<tbody>{"".join(out)}</tbody></table>')


def data_block(item, c, src, is_wk, dl):
    """'Download the data' and 'How to cite' section for an item page."""
    if not dl:
        return ""
    from datetime import date
    today = date.today()
    retrieved = f"{today:%B} {today.day}, {today.year}"
    iid, name = item["id"], item["name"]
    freq = "weekly" if is_wk else "monthly"
    adj = (f" Values are FRED's per-pound price multiplied by {dl['multiplier']:g} for a typical loaf, the same as on this page."
           if dl["multiplier"] != 1 else "")
    gaps = (f" {dl['missing']} {'week' if is_wk else 'month'}{'s' if dl['missing'] != 1 else ''} with no published price "
            f"{'is' if dl['missing'] == 1 else 'are'} left blank rather than filled in." if dl["missing"] else "")
    fred = f"https://fred.stlouisfed.org/series/{dl['fred_id']}"
    page_url = f"{SITE_URL}/prices/{iid}"
    apa = (f"What Did Eggs Do Now? ({today.year}). <em>{e(name)}: U.S. average retail price</em> [Data set]. "
           f"Retrieved {retrieved}, from {page_url}")
    source = (f"{src[0]}. <em>{e(name)}, U.S. city average</em> [{dl['fred_id']}]. Retrieved {retrieved}, "
              f"from FRED, Federal Reserve Bank of St. Louis: {fred}")
    return f"""
  <h2 id="data">Download the data</h2>
  <p>The full {freq} price history for {e(name.lower())} since {fmt_date(dl['first'], is_wk)}, {dl['rows']:,} rows,
     as a CSV file that opens in Excel, Google Sheets, R, or any stats software. Columns: <code>date</code> and
     <code>price_usd</code> ({e(item['unit'])}).{adj}{gaps} The file updates every Sunday. The data is U.S. government data and is free to use (public domain,
     <a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener">CC0</a>).</p>
  <a class="dl-btn" href="/downloads/{iid}.csv" download><span aria-hidden="true">↓</span> Download {e(name.lower())} prices (CSV)</a>
  <p class="asof">Original series: <a href="{fred}" target="_blank" rel="noopener">FRED {dl['fred_id']}</a>, from the {src[0]}.</p>

  <h2 id="cite">How to cite this</h2>
  <div class="cite-label">This page (APA)</div>
  <div class="cite" id="cite-site">{apa}</div>
  <button class="copy-btn" data-copy="cite-site">Copy citation</button>
  <div class="cite-label">The original government source (APA)</div>
  <div class="cite" id="cite-source">{source}</div>
  <button class="copy-btn" data-copy="cite-source">Copy citation</button>
  <script>
    document.querySelectorAll('.copy-btn').forEach(b => b.addEventListener('click', () => {{
      navigator.clipboard.writeText(document.getElementById(b.dataset.copy).innerText);
      b.textContent = 'Copied!'; setTimeout(() => b.textContent = 'Copy citation', 1500);
    }}));
  </script>
"""


def item_page(item, items, history, week, dl=None):
    iid   = item["id"]
    c     = CONTENT[iid]
    is_wk = weekly(iid)
    series = history.get(iid) or []
    t     = trend(item["current"], item["previous"])
    chg   = pct(item["current"], item["previous"])
    has_yoy = item.get("yearAgo") is not None
    yoy   = pct(item["current"], item["yearAgo"]) if has_yoy else 0.0
    arrow = {"up": "↑", "down": "↓", "flat": "→"}[t]
    sign  = "+" if chg >= 0 else ""
    ysign = "+" if yoy >= 0 else ""
    yoy_desc = f", {ysign}{yoy:.1f}% vs a year ago" if has_yoy else ""
    if has_yoy:
        yoy_stats = (f'<div class="stat"><div class="stat-label">A year ago</div><div class="stat-value">${item["yearAgo"]:.2f}</div></div>\n'
                     f'      <div class="stat"><div class="stat-label">vs a year ago</div><div class="stat-value">{ysign}{yoy:.1f}%</div></div>')
    else:
        yoy_stats = ('<div class="stat"><div class="stat-label">A year ago</div><div class="stat-value">Not available</div></div>')
    yoy_note = (f'\n    <p class="asof">Year-ago price: {e(item.get("yearAgoNote") or "no reading was published for that period.")}</p>'
                if not has_yoy else "")
    hi_v  = max((v for _, v in series), default=item["current"])
    lo_v  = min((v for _, v in series), default=item["current"])
    span  = (f"{len(series)} {'weeks' if is_wk else 'months'}") if series else ""
    asof  = fmt_date(series[-1][0], is_wk) if series else week
    src   = ("U.S. Bureau of Labor Statistics", "https://www.bls.gov/cpi/") if c["source"] == "BLS" \
            else ("U.S. Energy Information Administration", "https://www.eia.gov/petroleum/gasdiesel/")
    freq  = "weekly" if is_wk else "monthly"

    # Worded the way people search: "average price of eggs", "average cost of ground beef today"
    title = f"Average Price of {item['name']} Today: ${item['current']:.2f} {c['per']}"
    desc  = (f"The average price of {item['name'].lower()} in the U.S. is ${item['current']:.2f} {c['per']} "
             f"({sign}{chg:.1f}% vs {period_word(iid)}{yoy_desc}). "
             f"See the average cost of {item['name'].lower()} over time, what drives it, and download the data.")
    og_title = f"{item['emoji']} {item['name']} — ${item['current']:.2f} {c['per']} this week"
    ver   = f"{item['current']}-{item['previous']}".replace(".", "")

    chart = chart_svg(series, is_wk, f"{item['name']} price over the last {span}") if series else ""
    table = history_table(series, is_wk) if len(series) > 1 else ""
    history_block = ""
    if series:
        history_block = f"""
  <h2>{e(item['name'])} price history</h2>
  <p>Over the last {span}, the average price has ranged from ${lo_v:.2f} to ${hi_v:.2f} {e(c['per'])}.</p>
  <div class="panel">{chart}{table}</div>"""

    drivers = "".join(f"<p>{e(p)}</p>" for p in c["drivers"])
    tips    = "".join(f"<li>{e(tip)}</li>" for tip in c["tips"])
    others  = "".join(f'<a class="pill" href="/prices/{o["id"]}">{o["emoji"]} {e(o["name"])}</a>'
                      for o in items if o["id"] != iid)

    body = f"""  <nav class="crumbs"><a href="/">Home</a> › <a href="/prices/">Prices</a> › {e(item['name'])}</nav>
  <h1 class="page-title">{item['emoji']} Average Price of {e(item['name'])} Today</h1>
  <p class="page-subtitle">U.S. average retail price, {e(item['unit'])}. Updated {e(week)}.</p>

  <div class="panel">
    <div class="price-row">
      <span class="price">${item['current']:.2f}</span>
      <span class="per">{e(c['per'])}</span>
      <span class="badge {t}">{arrow} {sign}{chg:.1f}% vs {period_word(iid)}</span>
    </div>
    <div class="stats">
      <div class="stat"><div class="stat-label">{'Last week' if is_wk else 'Last month'}</div><div class="stat-value">${item['previous']:.2f}</div></div>
      {yoy_stats}
    </div>
    <p class="snark">{e(item['snark'])}</p>
    <p class="asof">Latest {freq} reading: {e(asof)}. Source: {src[0]} via FRED.</p>{yoy_note}
  </div>

  <p style="margin-top:28px;">{e(c['intro'])}</p>
{history_block}

  <h2>What drives {e(item['name'].lower())} prices?</h2>
  {drivers}

  <h2>When do {e(item['name'].lower())} prices usually change?</h2>
  <p>{e(c['seasonal'])}</p>

  <h2>How to spend less on {e(item['name'].lower())}</h2>
  <ul class="tips">{tips}</ul>

  <h2>About this number</h2>
  <p>{e(c['data_note'])} It is a national average, so prices at your local store may be higher or lower.
     See the <a href="{src[1]}" target="_blank" rel="noopener">{src[0]}</a> for the official release, or read
     more about our sources on the <a href="/about">About page</a>.</p>

{data_block(item, c, src, is_wk, dl)}
  <h2>Other prices we track</h2>
  <div class="others">{others}</div>"""

    json_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "Prices", "item": f"{SITE_URL}/prices/"},
            {"@type": "ListItem", "position": 3, "name": item["name"], "item": f"{SITE_URL}/prices/{iid}"},
        ],
    }
    if dl:
        # Dataset markup so the CSV can be found in Google Dataset Search
        site_org = {"@type": "Organization", "name": "What Did Eggs Do Now?", "url": f"{SITE_URL}/"}
        dataset = {
            "@context": "https://schema.org",
            "@type": "Dataset",
            "name": f"Average Price of {item['name']} in the U.S., {dl['first'][:4]} to present ({freq})",
            "description": (f"{'Weekly' if is_wk else 'Monthly'} U.S. average retail price of {item['name'].lower()} "
                            f"({item['unit']}) from {fmt_date(dl['first'], is_wk)} to {fmt_date(dl['last'], is_wk)}, "
                            f"{dl['rows']} observations. Source: {src[0]}, retrieved from FRED (Federal Reserve Bank "
                            f"of St. Louis) series {dl['fred_id']}."
                            + (f" Values are FRED's per-pound price multiplied by {dl['multiplier']:g}." if dl["multiplier"] != 1 else "")
                            + " Periods with no published price are left blank. Updated weekly."),
            "url": f"{SITE_URL}/prices/{iid}",
            "keywords": [f"{item['name'].lower()} prices", f"average price of {item['name'].lower()}",
                         "grocery prices" if not is_wk else "fuel prices", "inflation", "consumer prices",
                         "BLS" if c["source"] == "BLS" else "EIA", "FRED"],
            "creator": site_org,
            "publisher": site_org,
            "isBasedOn": f"https://fred.stlouisfed.org/series/{dl['fred_id']}",
            "isAccessibleForFree": True,
            "license": "https://creativecommons.org/publicdomain/zero/1.0/",
            "temporalCoverage": f"{dl['first']}/{dl['last']}",
            "spatialCoverage": {"@type": "Place", "name": "United States"},
            "variableMeasured": f"Average retail price in U.S. dollars, {item['unit']}",
            "dateModified": dl["last"],
            "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv",
                              "contentUrl": f"{SITE_URL}/downloads/{iid}.csv"}],
        }
        json_ld = [json_ld, dataset]
    out = page(title, desc, f"/prices/{iid}", body,
               og_title=og_title,
               og_desc=f"{sign}{chg:.1f}% vs {period_word(iid)}. {item['snark']}",
               og_image=f"{SITE_URL}/share/og-{iid}.png?v={ver}",
               json_ld=json_ld)
    write(os.path.join(PRICES, f"{iid}.html"), out)


def hub_page(items, week):
    cards = ""
    for it in items:
        t   = trend(it["current"], it["previous"])
        chg = pct(it["current"], it["previous"])
        arrow = {"up": "↑", "down": "↓", "flat": "→"}[t]
        cards += (f'<a class="hub-card" href="/prices/{it["id"]}">'
                  f'<div class="hub-name">{it["emoji"]} {e(it["name"])}</div>'
                  f'<div class="hub-price">${it["current"]:.2f}</div>'
                  f'<span class="badge {t}">{arrow} {"+" if chg >= 0 else ""}{chg:.1f}% vs {period_word(it["id"])}</span>'
                  f'<p style="font-size:13px;margin:10px 0 0;">{e(it["unit"])}</p></a>')
    body = f"""  <nav class="crumbs"><a href="/">Home</a> › Prices</nav>
  <h1 class="page-title">Average Grocery &amp; Gas Prices Today</h1>
  <p class="page-subtitle">U.S. average retail prices for {len(items)} everyday items. Updated {e(week)}.</p>
  <div class="hub">{cards}</div>
  <h2>How these prices work</h2>
  <p>Food prices come from the U.S. Bureau of Labor Statistics, which surveys stores across U.S. cities every
     month as part of the Consumer Price Index. Gas and diesel come from the U.S. Energy Information
     Administration's weekly survey of fuel stations. We pull both from FRED, the Federal Reserve Bank of
     St. Louis's public data service, every Sunday.</p>
  <p>Each item page shows the latest price, how it compares with the previous reading and a year ago, a price
     history chart, and a plain-English explanation of what moves that price. Pick an item above to dig in.</p>"""
    out = page("Average Grocery Prices Today: Eggs, Milk, Bread, Beef, Gas & More",
               f"This week's U.S. average prices for eggs, milk, butter, bread, ground beef, chicken, bacon, "
               f"coffee, orange juice, gas and diesel, with price history for each. Updated {week}.",
               "/prices/", body)
    write(os.path.join(PRICES, "index.html"), out)


def sitemap(items, extra=()):
    static = [("/", TODAY, "weekly", "1.0"), ("/prices/", TODAY, "weekly", "0.9")]
    static += [(f"/prices/{it['id']}", TODAY, "weekly", "0.8") for it in items]
    for path, fname in (("/about", "about.html"), ("/contact", "contact.html"), ("/privacy", "privacy.html")):
        static.append((path, file_date(fname), "yearly", "0.4"))
    static += list(extra)
    urls = "".join(f"""
  <url>
    <loc>{SITE_URL}{p}</loc>
    <lastmod>{d}</lastmod>
    <changefreq>{f}</changefreq>
    <priority>{pr}</priority>
  </url>""" for p, d, f, pr in static)
    write(os.path.join(ROOT, "sitemap.xml"),
          f'<?xml version="1.0" encoding="UTF-8"?>\n'
          f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}\n</urlset>\n')


def file_date(fname):
    """Date a static page last changed, read from its 'Last updated' meta tag if present."""
    try:
        with open(os.path.join(ROOT, fname), encoding="utf-8") as f:
            m = re.search(r'<meta name="last-updated" content="(\d{4}-\d{2}-\d{2})"', f.read())
        return m.group(1) if m else TODAY
    except FileNotFoundError:
        return TODAY


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    items, week = load_site_data()
    history = load_history()
    missing = [it["id"] for it in items if it["id"] not in CONTENT]
    if missing:
        raise SystemExit(f"Add content for these items to site_content.py: {missing}")
    import build_more
    downloads = build_more.write_downloads(items)
    for it in items:
        make_image(it)
        item_page(it, items, history, week, downloads.get(it["id"]))
        print(f"  built /prices/{it['id']}  (+ og image)")
    hub_page(items, week)
    extra = build_more.build_all(items, week, history)
    sitemap(items, extra)
    print(f"Done: {len(items)} item pages, /prices/ hub, sitemap.xml (week of {week})")


if __name__ == "__main__":
    main()
