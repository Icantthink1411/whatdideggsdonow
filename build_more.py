"""
Weekly recap pages, articles, and the static homepage price cards.
Called from build_pages.main(); not meant to be run on its own.

  data/weekly/<sunday>.json   one snapshot of the site's prices per week (kept forever)
  content/notes/<sunday>.md   optional note from Joel shown at the top of that week's recap
  content/articles/*.md       articles (front matter: title, description, date; then markdown)

Writes weekly/<sunday>.html, weekly/index.html, articles/<slug>.html, articles/index.html,
and fills the <!--STATIC-...--> blocks in index.html so the prices are in the page itself.
"""
import glob
import hashlib
import json
import os
import re
from datetime import date, datetime, timedelta

import build_pages as bp
from build_pages import ROOT, SITE_URL, e, page, pct, trend, write

AUTHOR, AUTHOR_URL = "Joel Calvin", "https://www.jcalvincreative.com"
WEEKLY_DATA = os.path.join(ROOT, "data", "weekly")
NOTES_DIR   = os.path.join(ROOT, "content", "notes")
ARTICLE_DIR = os.path.join(ROOT, "content", "articles")
KEEP        = ["id", "name", "unit", "emoji", "current", "previous", "snark"]
FUEL        = {"gas", "diesel"}

EXTRA_CSS = """
  <style>
    .byline { font-size:14px; color:var(--light); margin:-20px 0 28px; }
    .byline a { color:var(--mid); }
    .note { background:var(--yolk-light); border-left:4px solid var(--yolk); border-radius:0 12px 12px 0;
            padding:20px 24px; margin:0 0 28px; }
    .note h2 { margin:0 0 8px; font-size:20px; }
    .note p { color:var(--dark); margin-bottom:10px; }
    .short { margin:0 0 16px 20px; } .short li { font-size:15px; color:var(--mid); line-height:1.8; }
    blockquote { border-left:3px solid var(--yolk); padding-left:14px; margin:0 0 16px; font-style:italic; }
    blockquote p { margin-bottom:6px; }
    .pager { display:flex; justify-content:space-between; gap:12px; margin-top:40px; flex-wrap:wrap; }
    .list-item { display:block; text-decoration:none; padding:16px 0; border-bottom:1px solid var(--border); }
    .list-item .t { font-size:17px; font-weight:700; color:var(--dark); }
    .list-item .d { font-size:14px; color:var(--mid); font-weight:400; margin-top:4px; }
    .list-item .m { font-size:12px; color:var(--light); font-weight:500; margin-top:4px; }
    article h2 { font-size:24px; } article ul { margin:0 0 16px 20px; }
    article li { font-size:15px; color:var(--mid); line-height:1.8; margin-bottom:6px; }
  </style>
</head>"""


def styled(html):
    """Add the extra styles used by recap and article pages."""
    return html.replace("</head>", EXTRA_CSS, 1)


def long_date(iso):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return f"{d:%B} {d.day}, {d.year}"


def pick(options, key):
    """Choose a phrasing that varies by week but never changes for the same week."""
    return options[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(options)]


def fmt_pct(v):
    return f"{'+' if v >= 0 else ''}{v:.1f}%"


# ── Tiny markdown (## headings, paragraphs, - lists, > quotes, **bold**, *italic*, [links](url)) ──
def inline(t):
    t = e(t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
               lambda m: (f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>'
                          if m.group(2).startswith("http") else f'<a href="{m.group(2)}">{m.group(1)}</a>'), t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*", r"<em>\1</em>", t)


def markdown(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l.rstrip() for l in block.strip().splitlines()]
        if lines[0].startswith("### "):
            out.append(f"<h3>{inline(lines[0][4:])}</h3>")
        elif lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:])}</h2>")
        elif all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "</ul>")
        elif all(l.startswith(">") for l in lines):
            out.append("<blockquote><p>" + inline(" ".join(l.lstrip("> ") for l in lines)) + "</p></blockquote>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n  ".join(out)


def read_front_matter(path):
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    meta, _, body = raw.partition("\n---\n")
    fields = dict(l.split(":", 1) for l in meta.strip().splitlines() if ":" in l)
    return {k.strip(): v.strip() for k, v in fields.items()}, body


# ── Weekly snapshots ───────────────────────────────────────────
def sunday_of(d):
    return d - timedelta(days=(d.weekday() + 1) % 7)


def save_snapshot(items, week):
    """Record this week's prices. The Sunday run sets the week's snapshot; a manual run later
    in the week only creates one if none exists, because by then EIA may have published the
    next week's fuel prices, which belong in next week's recap."""
    today = date.today()
    sunday = sunday_of(today).isoformat()
    path = os.path.join(WEEKLY_DATA, f"{sunday}.json")
    if os.path.exists(path) and today.isoformat() != sunday:
        return
    snap ={"week": sunday, "updated": week, "items": [{k: it[k] for k in KEEP} for it in items]}
    write(path, json.dumps(snap, indent=1, ensure_ascii=False) + "\n")


def load_snapshots():
    snaps = []
    for p in sorted(glob.glob(os.path.join(WEEKLY_DATA, "*.json"))):
        with open(p, encoding="utf-8") as f:
            snaps.append(json.load(f))
    return snaps


def week_changes(snap, prev):
    """Each item's price, the price shown a week earlier, and the % change."""
    before = {it["id"]: it["current"] for it in prev["items"]} if prev else {}
    rows = []
    for it in snap["items"]:
        was = before.get(it["id"], it["previous"])
        rows.append({**it, "was": was, "chg": pct(it["current"], was), "dir": trend(it["current"], was)})
    return rows


def fuel_context(item_id, cur, week, direction, history):
    """'the lowest since July 12' style phrase from the dated weekly history, or ''."""
    series = [(d, v) for d, v in history.get(item_id, []) if d <= week]
    if len(series) < 6 or direction == "flat":
        return ""
    earlier = series[:-1]
    if direction == "down":
        hits = [d for d, v in earlier if v <= cur]
        word = "lowest"
    else:
        hits = [d for d, v in earlier if v >= cur]
        word = "highest"
    if not hits:
        return f", the {word} in the {len(series)} weeks of data on this site"
    last = hits[-1]
    weeks_back = (datetime.strptime(week, "%Y-%m-%d") - datetime.strptime(last, "%Y-%m-%d")).days // 7
    if weeks_back < 4:
        return ""
    return f", the {word} since the week of {long_date(last)}"


def streak(snaps, idx, item_id):
    """How many weeks in a row this item has moved in the same direction."""
    count, direction = 0, None
    for j in range(idx, 0, -1):
        cur = next(i["current"] for i in snaps[j]["items"] if i["id"] == item_id)
        was = next((i["current"] for i in snaps[j - 1]["items"] if i["id"] == item_id), None)
        if was is None:
            break
        d = trend(cur, was)
        if d == "flat" or (direction and d != direction):
            break
        direction, count = d, count + 1
    return count, direction


def recap_headline(rows, key):
    top = max(rows, key=lambda r: abs(r["chg"]))
    if top["dir"] == "flat":
        return "Nothing Moved. Suspicious."
    verb = pick(["Jumps", "Climbs", "Rises"] if top["dir"] == "up" else ["Drops", "Falls", "Slides"], key)
    return f"{top['name']} {verb} {abs(top['chg']):.1f}%"


def recap_page(snaps, idx, history):
    snap = snaps[idx]
    prev = snaps[idx - 1] if idx > 0 else None
    nxt  = snaps[idx + 1] if idx + 1 < len(snaps) else None
    wk   = snap["week"]
    rows = week_changes(snap, prev)
    by   = {r["id"]: r for r in rows}
    basket_now, basket_was = sum(r["current"] for r in rows), sum(r["was"] for r in rows)
    bchg = pct(basket_now, basket_was)
    headline = recap_headline(rows, wk)
    ups   = sorted([r for r in rows if r["dir"] == "up"], key=lambda r: -r["chg"])
    downs = sorted([r for r in rows if r["dir"] == "down"], key=lambda r: r["chg"])

    # The short version
    short = []
    if ups:
        short.append(f"Biggest increase: {ups[0]['emoji']} {e(ups[0]['name'])}, {fmt_pct(ups[0]['chg'])} to ${ups[0]['current']:.2f}.")
    if downs:
        short.append(f"Biggest drop: {downs[0]['emoji']} {e(downs[0]['name'])}, {fmt_pct(downs[0]['chg'])} to ${downs[0]['current']:.2f}.")
    short.append(f"The full 11-item basket came to ${basket_now:.2f}, "
                 + (f"{fmt_pct(bchg)} from the week before." if prev else "the first week in this archive."))
    short.append(f"{len(ups)} item{'s' if len(ups) != 1 else ''} went up, {len(downs)} went down, "
                 f"and {len(rows) - len(ups) - len(downs)} held steady.")

    # Gas and diesel
    fuel_bits = []
    for fid in ("gas", "diesel"):
        r = by[fid]
        label = "Regular gas" if fid == "gas" else "Diesel"
        if r["dir"] == "flat":
            fuel_bits.append(f"{label} held at ${r['current']:.2f} a gallon.")
            continue
        verb = pick(["rose", "climbed", "went up"] if r["dir"] == "up" else ["fell", "dropped", "slipped"], wk + fid)
        ctx = fuel_context(fid, r["current"], wk, r["dir"], history)
        s = f"{label} {verb} {abs(r['chg']):.1f}% to ${r['current']:.2f} a gallon{ctx}."
        n, d = streak(snaps, idx, fid)
        if n >= 3:
            s += f" That's {n} weeks in a row {'up' if d == 'up' else 'down'}."
        fuel_bits.append(s)
    if by["gas"]["dir"] == "down" and by["diesel"]["dir"] == "down":
        fuel_bits.append(pick(["Good news for anyone with a commute, and eventually for grocery shelves, since nearly everything arrives by diesel truck.",
                               "Both fuels falling at once is the rare week where the pump is on your side.",
                               "Cheaper diesel takes a while to show up in food prices, but this is the direction you want."], wk + "fuel"))
    elif by["gas"]["dir"] == "up" and by["diesel"]["dir"] == "up":
        fuel_bits.append(pick(["Both fuels up at once. Your commute and the trucks that stock your grocery store feel it together.",
                               "When diesel climbs, shipping costs follow, and those costs have a way of landing in your cart later."], wk + "fuel"))

    # Groceries
    food = [r for r in rows if r["id"] not in FUEL]
    moved = sorted([r for r in food if r["dir"] != "flat"], key=lambda r: -abs(r["chg"]))
    if moved and prev:
        g = [pick(["New monthly grocery numbers from the Bureau of Labor Statistics landed this week.",
                   "This was a BLS release week, so the grocery prices finally moved.",
                   "Fresh monthly food prices from BLS arrived this week."], wk + "food")]
        for r in moved[:3]:
            g.append(f"{r['name']} {'rose' if r['dir'] == 'up' else 'fell'} {abs(r['chg']):.1f}% to ${r['current']:.2f}.")
        f_up = sum(1 for r in moved if r["dir"] == "up")
        g.append(f"Overall, {f_up} of the {len(food)} grocery items went up and {len(moved) - f_up} went down.")
    elif prev:
        g = [pick(["No new grocery numbers this week. BLS publishes food prices once a month, so eggs, milk and the rest held at last month's levels.",
                   "Grocery prices sat still this week because BLS only updates them monthly. Fuel was the only thing moving.",
                   "Between monthly BLS releases, so the grocery side of the receipt didn't change."], wk + "food")]
    else:
        g = ["This is the first week in the archive, so changes are shown against each item's previous reading."]

    # Table
    trows = "".join(
        f'<tr><td><a href="/prices/{r["id"]}" style="font-weight:600;">{r["emoji"]} {e(r["name"])}</a></td>'
        f'<td class="num">${r["current"]:.2f}</td><td class="num {r["dir"]}">'
        f'{"—" if r["dir"] == "flat" else fmt_pct(r["chg"])}</td></tr>' for r in rows)
    table = (f'<div class="panel"><table><thead><tr><th>Item</th><th class="num">Price</th>'
             f'<th class="num">vs last week</th></tr></thead><tbody>{trows}</tbody></table></div>')

    # Snark
    snark = ""
    if ups:
        snark += f"<p><strong>😈 Villain of the week: {e(ups[0]['name'])}.</strong></p><blockquote><p>{e(ups[0]['snark'])}</p></blockquote>"
    if downs:
        snark += f"<p><strong>💚 Budget pick: {e(downs[0]['name'])}.</strong></p><blockquote><p>{e(downs[0]['snark'])}</p></blockquote>"

    # Joel's note
    note_html = ""
    note_path = os.path.join(NOTES_DIR, f"{wk}.md")
    if os.path.exists(note_path):
        with open(note_path, encoding="utf-8") as f:
            note_html = f'<div class="note"><h2>Joel\'s take</h2>{markdown(f.read())}</div>'

    pager = '<div class="pager">'
    pager += (f'<a href="/weekly/{prev["week"]}">← Week of {long_date(prev["week"])}</a>' if prev else "<span></span>")
    pager += (f'<a href="/weekly/{nxt["week"]}">Week of {long_date(nxt["week"])} →</a>' if nxt else "")
    pager += "</div>"

    body = f"""  <nav class="crumbs"><a href="/">Home</a> › <a href="/weekly/">Weekly Recaps</a> › Week of {long_date(wk)}</nav>
  <h1 class="page-title">{e(headline)}</h1>
  <p class="page-subtitle">Grocery and gas prices for the week of {long_date(wk)}.</p>
  {note_html}
  <h2 style="margin-top:0;">The short version</h2>
  <ul class="short">{"".join(f"<li>{s}</li>" for s in short)}</ul>

  <h2>Gas and diesel</h2>
  <p>{e(" ".join(fuel_bits))}</p>

  <h2>Groceries</h2>
  <p>{e(" ".join(g))}</p>

  <h2>All 11 prices this week</h2>
  {table}
  <p class="asof" style="margin-top:10px;">U.S. average retail prices. Food from the Bureau of Labor Statistics (monthly), fuel from the
     Energy Information Administration (weekly), via FRED. Click any item for its full price history.</p>
  {f"<h2>The snark report</h2>{snark}" if snark else ""}
  {pager}"""
    desc = (f"Week of {long_date(wk)}: {headline}. Gas ${by['gas']['current']:.2f}, diesel ${by['diesel']['current']:.2f}, "
            f"eggs ${by['eggs']['current']:.2f}. The full 11-item basket was ${basket_now:.2f}.")
    out = page(f"{headline} — Week of {long_date(wk)} | What Did Eggs Do Now?", desc, f"/weekly/{wk}", body)
    write(os.path.join(ROOT, "weekly", f"{wk}.html"), styled(out))
    return {"week": wk, "headline": headline, "desc": desc, "basket": basket_now, "short": short}


def weekly_index(entries):
    items = "".join(
        f'<a class="list-item" href="/weekly/{x["week"]}"><div class="t">Week of {long_date(x["week"])}: {e(x["headline"])}</div>'
        f'<div class="d">Full basket: ${x["basket"]:.2f}</div></a>' for x in reversed(entries))
    body = f"""  <nav class="crumbs"><a href="/">Home</a> › Weekly Recaps</nav>
  <h1 class="page-title">Weekly Recaps</h1>
  <p class="page-subtitle">Every Sunday's prices, kept on the record. What moved, what didn't, and who the villain was.</p>
  {items}"""
    out = page("Weekly Grocery & Gas Price Recaps | What Did Eggs Do Now?",
               "An archive of every week's U.S. average grocery and gas prices: what went up, what went down, and the full basket total.",
               "/weekly/", body)
    write(os.path.join(ROOT, "weekly", "index.html"), styled(out))


# ── Articles ───────────────────────────────────────────────────
def article_pages():
    arts = []
    for p in glob.glob(os.path.join(ARTICLE_DIR, "*.md")):
        meta, body = read_front_matter(p)
        show_all = os.environ.get("SHOW_DRAFTS")
        if meta.get("status", "").lower() == "draft" and not show_all:
            continue  # drafts are skipped until "status: draft" is removed
        if meta.get("publish"):
            # scheduled: appears on the first build on or after its publish date (the Sunday job)
            if meta["publish"] > date.today().isoformat() and not show_all:
                continue
            meta["date"] = meta["publish"]
        slug = os.path.splitext(os.path.basename(p))[0]
        arts.append({**meta, "slug": slug, "body": body})
    arts.sort(key=lambda a: a["date"], reverse=True)
    for a in arts:
        updated = a.get("updated", a["date"])
        html_body = f"""  <nav class="crumbs"><a href="/">Home</a> › <a href="/articles/">Articles</a></nav>
  <article>
  <h1 class="page-title">{e(a['title'])}</h1>
  <p class="byline">By <a href="/about#who">{AUTHOR}</a> · {long_date(a['date'])}{f" · Updated {long_date(updated)}" if updated != a['date'] else ""}</p>
  {markdown(a['body'])}
  </article>
  <h2>Keep reading</h2>
  <div class="others">{"".join(f'<a class="pill" href="/articles/{o["slug"]}">{e(o["title"])}</a>' for o in arts if o is not a)}
  <a class="pill" href="/prices/">This week's prices</a></div>"""
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"],
              "description": a["description"], "datePublished": a["date"], "dateModified": updated,
              "author": {"@type": "Person", "name": AUTHOR, "url": AUTHOR_URL},
              "publisher": {"@type": "Organization", "name": "What Did Eggs Do Now?", "url": SITE_URL},
              "mainEntityOfPage": f"{SITE_URL}/articles/{a['slug']}"}
        out = page(f"{a['title']} | What Did Eggs Do Now?", a["description"], f"/articles/{a['slug']}",
                   html_body, json_ld=ld)
        write(os.path.join(ROOT, "articles", f"{a['slug']}.html"), styled(out))
    items = "".join(
        f'<a class="list-item" href="/articles/{a["slug"]}"><div class="t">{e(a["title"])}</div>'
        f'<div class="d">{e(a["description"])}</div><div class="m">By {AUTHOR} · {long_date(a["date"])}</div></a>' for a in arts)
    body = f"""  <nav class="crumbs"><a href="/">Home</a> › Articles</nav>
  <h1 class="page-title">Articles</h1>
  <p class="page-subtitle">The longer story behind the numbers: why prices move, how they're measured, and what you can do about it.</p>
  {items}"""
    out = page("Articles on Grocery & Gas Prices | What Did Eggs Do Now?",
               "Plain-English explainers on egg, beef, gas and grocery prices: what drives them, how they're measured, and how to spend less.",
               "/articles/", body)
    write(os.path.join(ROOT, "articles", "index.html"), styled(out))
    return arts


# ── Homepage static blocks ─────────────────────────────────────
def fill_block(html, name, content):
    start, end = f"<!--STATIC-{name}-->", f"<!--/STATIC-{name}-->"
    pat = re.compile(re.escape(start) + r"[\s\S]*?" + re.escape(end))
    assert pat.search(html), f"marker {start} missing from index.html"
    return pat.sub(lambda m: start + content + end, html, count=1)


def homepage(items, week, latest_recap, arts):
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8", newline="") as f:
        html = f.read()
    cards = ""
    for it in items:
        t = trend(it["current"], it["previous"])
        chg = pct(it["current"], it["previous"])
        arrow = {"up": "↑", "down": "↓", "flat": "→"}[t]
        yoy = (f'vs. a year ago: <strong>${it["yearAgo"]:.2f}</strong> ({fmt_pct(pct(it["current"], it["yearAgo"]))} YoY)'
               if it.get("yearAgo") is not None else "vs. a year ago: <strong>not available</strong>")
        cards += f"""
      <div class="price-card trend-{t}"><div class="card-top"><div class="card-item"><span class="card-emoji">{it['emoji']}</span>
        <div><div class="card-name">{e(it['name'])}</div><div class="card-unit">{e(it['unit'])}</div></div></div>
        <div class="change-badge {t}">{arrow} {fmt_pct(chg)}</div></div>
        <div class="price-row"><span class="current-price">${it['current']:.2f}</span><span class="prev-price">${it['previous']:.2f}</span></div>
        <div class="year-ago">{yoy}</div><div class="snark">{e(it['snark'])}</div>
        <div class="card-share"><a href="/prices/{it['id']}" class="card-share-btn">📈 Price history</a></div></div>"""
    html = fill_block(html, "CARDS", cards + "\n    ")
    html = fill_block(html, "UPDATED", e(week))
    r = latest_recap
    recap = f"""
  <div class="recap-card">
    <div>
      <div class="recap-eyebrow">This week, in words · Week of {long_date(r['week'])}</div>
      <div class="recap-title">{e(r['headline'])}</div>
      <ul>{"".join(f"<li>{s}</li>" for s in r['short'][:3])}</ul>
    </div>
    <div class="recap-actions">
      <a class="recap-btn" href="/weekly/{r['week']}">Read this week's recap →</a>
      <a class="recap-past" href="/weekly/">Browse every past week</a>
    </div>
  </div>
  """
    html = fill_block(html, "RECAP", recap)
    cards = "".join(
        f'\n      <a class="article-card" href="/articles/{a["slug"]}"><div class="t">{e(a["title"])}</div>'
        f'<div class="d">{e(a["description"])}</div><div class="r">Read the article →</div></a>' for a in arts[:4])
    articles = (f"""
  <div class="articles-block">
    <div class="articles-head"><h2>The story behind the prices</h2><a href="/articles/">All articles →</a></div>
    <div class="article-grid">{cards}
    </div>
  </div>
  """ if arts else "")
    html = fill_block(html, "ARTICLES", articles)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(html)


def build_all(items, week, history):
    save_snapshot(items, week)
    snaps = load_snapshots()
    entries = [recap_page(snaps, i, history) for i in range(len(snaps))]
    weekly_index(entries)
    arts = article_pages()
    homepage(items, week, entries[-1], arts)
    print(f"  built {len(entries)} weekly recaps, {len(arts)} articles, homepage static prices")
    today = date.today().isoformat()
    extra = [("/weekly/", today, "weekly", "0.7")]
    extra += [(f"/weekly/{x['week']}", x["week"] if x is not entries[-1] else today, "monthly", "0.5") for x in entries]
    extra += [("/articles/", max((a.get("updated", a["date"]) for a in arts), default=today), "monthly", "0.7")]
    extra += [(f"/articles/{a['slug']}", a.get("updated", a["date"]), "monthly", "0.7") for a in arts]
    return extra


# ── Downloadable data (CSV) and citations ──────────────────────
DOWNLOADS = os.path.join(ROOT, "downloads")
CSV_START = "2000-01-01"


def series_config():
    import update_prices
    return {s["id"]: s for s in update_prices.SERIES}


def fetch_full_series(fred_id):
    """[(date, value or None)] since CSV_START. Uses the FRED API when FRED_API_KEY is set
    (the weekly GitHub job), otherwise FRED's keyless CSV link (slower, for local builds)."""
    import requests
    key = os.environ.get("FRED_API_KEY")
    for attempt in range(3):
        try:
            if key:
                r = requests.get("https://api.stlouisfed.org/fred/series/observations",
                                 params={"series_id": fred_id, "api_key": key, "file_type": "json",
                                         "observation_start": CSV_START}, timeout=60)
                r.raise_for_status()
                pairs = [(o["date"], o["value"]) for o in r.json()["observations"]]
            else:
                r = requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv",
                                 params={"id": fred_id, "cosd": CSV_START}, timeout=90)
                r.raise_for_status()
                pairs = [tuple(l.split(",", 1)) for l in r.text.strip().splitlines()[1:]]
            return [(d, float(v) if v.strip() not in ("", ".") else None) for d, v in pairs]
        except Exception:
            if attempt == 2:
                raise
            import time
            time.sleep(5)


def write_downloads(items):
    """Write downloads/<id>.csv with the full history since 2000.
    If FRED can't be reached, the previous file is kept."""
    import time
    cfg, info = series_config(), {}
    os.makedirs(DOWNLOADS, exist_ok=True)
    for it in items:
        s = cfg[it["id"]]
        mult = s.get("multiplier", 1)
        path = os.path.join(DOWNLOADS, f"{it['id']}.csv")
        try:
            rows = [f"{d},{round(v * mult, 3) if v is not None else ''}" for d, v in fetch_full_series(s["fred_id"])]
            assert len(rows) > 50, "too few rows"
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("date,price_usd\n" + "\n".join(rows) + "\n")
            time.sleep(0.5)
        except Exception as ex:
            print(f"  ! could not refresh {it['id']}.csv ({ex}); keeping the previous file")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                lines = f.read().strip().splitlines()[1:]
            info[it["id"]] = {"fred_id": s["fred_id"], "multiplier": mult, "rows": len(lines),
                              "first": lines[0].split(",")[0], "last": lines[-1].split(",")[0],
                              "missing": sum(1 for l in lines if l.endswith(","))}
    return info
