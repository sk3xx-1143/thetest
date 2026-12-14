#!/usr/bin/env python3
"""Build the static site into docs/ from data/*.json and data/guides/*.html.

Run: python3 scripts/build.py
"""
import html
import json
import pathlib
import urllib.parse
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "docs"

cfg = json.loads((DATA / "config.json").read_text())
appliances = json.loads((DATA / "appliances.json").read_text())
CUR = cfg["currency"]
PRICE = cfg["default_price_per_kwh"]
BASE = cfg["base_url"].rstrip("/")
esc = html.escape


def amazon_link(query):
    params = {"k": query}
    if cfg["amazon_tag"]:
        params["tag"] = cfg["amazon_tag"]
    return f"https://{cfg['amazon_domain']}/s?{urllib.parse.urlencode(params)}"


def analytics():
    code = cfg["goatcounter_code"]
    if not code:
        return ""
    return (f'<script data-goatcounter="https://{esc(code)}.goatcounter.com/count" '
            'async src="//gc.zgo.at/count.js"></script>')


def page(path, title, desc, body, depth, head=""):
    up = "../" * depth
    canonical = f"{BASE}/{path}".replace("/index.html", "/")
    doc = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<link rel="stylesheet" href="{up}style.css">
{analytics()}
{'<meta name="google-site-verification" content="' + esc(cfg["google_site_verification"]) + '">' if path == "index.html" and cfg.get("google_site_verification") else ""}
{head}
</head>
<body>
<header class="top"><a class="brand" href="{up}index.html">{esc(cfg['site_name'])}</a>
<nav><a href="{up}index.html#all">Appliances</a><a href="{up}compare.html">Compare</a><a href="{up}guides/index.html">Guides</a><a href="{up}about.html">About</a></nav></header>
<main>
{body}
</main>
<footer>
<p>Figures are estimates: real usage varies by model, settings and how long things actually run. Check your own bill for your unit rate.</p>
<p><a href="{up}about.html#disclosure">Affiliate disclosure</a> · <a href="{up}privacy.html">Privacy</a> · <a href="{up}legal.html">Legal</a></p>
</footer>
<script src="{up}app.js"></script>
</body>
</html>
"""
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc)
    return path


def calculator(watts="", hours="", heading="Running cost calculator"):
    return f"""<section class="calc" data-calc>
{f"<h2>{esc(heading)}</h2>" if heading else ""}
<div class="fields">
<label>Power (watts)<input type="number" min="0" step="any" name="watts" value="{watts}" inputmode="decimal"></label>
<label>Hours used per day<input type="number" min="0" step="any" name="hours" value="{hours}" inputmode="decimal"></label>
<label>Price per kWh ({CUR})<input type="number" min="0" step="0.001" name="price" value="{PRICE}" inputmode="decimal"></label>
</div>
<table class="result"><tbody>
<tr><th>Per hour</th><td data-out="hour">–</td></tr>
<tr><th>Per day</th><td data-out="day">–</td></tr>
<tr><th>Per month</th><td data-out="month">–</td></tr>
<tr><th>Per year</th><td data-out="year">–</td></tr>
</tbody></table>
<p class="note">{esc(cfg['price_note'])}</p>
</section>"""


def money(x):
    return f"{CUR}{x:,.2f}" if x >= 0.995 else f"{x * 100:.1f}p"


def affiliate_box(query, label):
    return f"""<aside class="aff">
<p><strong>{esc(label)}</strong></p>
<p><a rel="sponsored nofollow noopener" target="_blank" href="{esc(amazon_link(query))}">Browse {esc(query)} options on Amazon →</a></p>
<p class="small">Affiliate link: we may earn a commission at no extra cost to you.</p>
</aside>"""


BY_SLUG = {a["slug"]: a for a in appliances}


def expand_tokens(text):
    """{{COST:slug:hours}} -> cost of running slug for hours; {{W:slug}} -> watts; {{PRICE}} -> unit rate;
    {{KWHCOST:kwh}} -> cost of kwh; {{COSTAT:slug:hours:pence}} -> cost at a given rate."""
    import re
    text = text.replace("{{PRICE}}", f"{CUR}{PRICE:.2f}")
    text = re.sub(r"\{\{KWHCOST:([\d.]+)\}\}", lambda m: money(float(m[1]) * PRICE), text)
    text = re.sub(r"\{\{W:([\w-]+)\}\}", lambda m: f"{BY_SLUG[m[1]]['watts']:,} W", text)
    text = re.sub(r"\{\{COST:([\w-]+):([\d.]+)\}\}",
                  lambda m: money(BY_SLUG[m[1]]["watts"] / 1000 * float(m[2]) * PRICE), text)
    text = re.sub(r"\{\{COSTAT:([\w-]+):([\d.]+):([\d.]+)\}\}",
                  lambda m: money(BY_SLUG[m[1]]["watts"] / 1000 * float(m[2]) * float(m[3]) / 100), text)
    return text


PROD = cfg["product"]


def promo(up):
    if not PROD["buy_url"]:
        return ""
    return f"""<aside class="promo"><p><strong>Want the full picture for your home?</strong> The {esc(PROD['name'])} spreadsheet
works out every appliance's yearly cost, tracks your meter readings and shows what your savings plan is worth. {esc(PROD['price'])}, instant download.</p>
<p><a class="btn" href="{up}planner.html">See what's inside →</a></p></aside>"""


def guide_meta():
    """(stem, title, appliance slugs referenced via tokens) for each guide, used for related-guide links."""
    import re
    out = []
    for g in sorted((DATA / "guides").glob("*.html")):
        head, _, content = g.read_text().partition("\n")
        title = head.strip("<!-> ").split("|", 1)[0].strip()
        out.append((g.stem, title, set(re.findall(r"\{\{(?:W|COST|COSTAT):([\w-]+)", content))))
    return out


def related_guides(slug, meta):
    rel = [(s, t) for s, t, used in meta if slug in used]
    if not rel:  # every appliance page still gets one useful guide
        rel = [(s, t) for s, t, _ in meta if s == "plug-in-energy-monitors"]
    items = "".join(f'<li><a href="../guides/{s}.html">{esc(t)}</a></li>' for s, t in rel)
    return f'<h2>Related guides</h2><ul class="guides">{items}</ul>' if items else ""


def build():
    pages = []
    gmeta = guide_meta()

    # Appliance pages
    for a in appliances:
        kw = a["watts"] / 1000
        per_hour = kw * PRICE
        per_day = per_hour * a["hours"]
        body = f"""<h1>How much does a {esc(a['name'].lower())} cost to run?</h1>
<p class="lede">A typical {esc(a['name'].lower())} draws about <strong>{a['watts']:,} W</strong>. At {CUR}{PRICE:.2f}/kWh that is roughly
<strong>{money(per_hour)} per hour</strong>. Used {a['hours']:g} hours a day, about <strong>{money(per_day)} a day</strong> or <strong>{money(per_day * 365)} a year</strong>.</p>
{calculator(a['watts'], a['hours'], 'Work out your own cost')}
<h2>How it's calculated</h2>
<p>Cost = (watts ÷ 1000) × hours × price per kWh. So {a['watts']:,} W ÷ 1000 = {kw:g} kWh per hour, × {CUR}{PRICE:.2f} = {money(per_hour)} per hour.
Check the rating plate on your own appliance for its wattage.</p>
<h2>Ways to cut the cost</h2>
<p>{esc(a['tip'])}</p>
{affiliate_box(a['product'], 'Want to measure your real usage or upgrade?')}
{related_guides(a['slug'], gmeta)}
{promo("../")}
<p><a href="../index.html#all">← All appliances</a></p>"""
        faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": f"How much does a {a['name'].lower()} cost to run per hour?",
             "acceptedAnswer": {"@type": "Answer", "text": f"A typical {a['name'].lower()} uses about {a['watts']:,} W, which costs roughly {money(per_hour)} per hour at {CUR}{PRICE:.2f} per kWh."}},
            {"@type": "Question", "name": f"How much does a {a['name'].lower()} cost to run per year?",
             "acceptedAnswer": {"@type": "Answer", "text": f"Used {a['hours']:g} hours a day, about {money(per_day * 365)} a year at {CUR}{PRICE:.2f} per kWh."}}]}
        head = f'<script type="application/ld+json">{json.dumps(faq)}</script>'
        pages.append(page(f"appliance/{a['slug']}.html",
                          f"How much does a {a['name'].lower()} cost to run? ({date.today().year} UK)",
                          f"{a['name']} running cost per hour, day and year at {CUR}{PRICE:.2f}/kWh, with a free calculator.",
                          body, 1, head))

    # Guides (hand-written HTML fragments in data/guides/*.html, first line = <!-- title | description -->)
    guide_links = []
    for g in sorted((DATA / "guides").glob("*.html")):
        raw = g.read_text()
        head, _, content = raw.partition("\n")
        title, desc = [s.strip() for s in head.strip("<!-> ").split("|", 1)]
        import re
        used = dict.fromkeys(re.findall(r"\{\{(?:W|COST|COSTAT):([\w-]+)|appliance/([\w-]+)\.html", content))
        slugs = [s for pair in used for s in pair if s in BY_SLUG]
        content = expand_tokens(content)
        if slugs:  # reverse internal links: guide -> appliance calculators it mentions
            content += ('<h2>Appliance cost calculators in this guide</h2><ul class="guides">'
                        + "".join(f'<li><a href="../appliance/{s}.html">{esc(BY_SLUG[s]["name"])} running cost</a></li>'
                                  for s in dict.fromkeys(slugs)) + "</ul>")
        content = content.replace("{{AMAZON:", "\x00").split("\x00")
        out = content[0]
        for chunk in content[1:]:  # {{AMAZON:query}} -> affiliate URL
            q, _, rest = chunk.partition("}}")
            out += esc(amazon_link(q)) + rest
        pages.append(page(f"guides/{g.stem}.html", title, desc, out, 1))
        guide_links.append((g.stem, title, desc))

    items = "".join(f'<li><a href="{s}.html">{esc(t)}</a><br><span class="small">{esc(d)}</span></li>'
                    for s, t, d in guide_links)
    pages.append(page("guides/index.html", "Energy saving guides", "Practical guides to cutting electricity costs at home.",
                      f"<h1>Guides</h1><ul class='guides'>{items}</ul>", 1))

    opts = "".join(f'<option value="{a["watts"]}|{a["hours"]}">{esc(a["name"])}</option>'
                   for a in sorted(appliances, key=lambda a: a["name"]))
    side = lambda n: f"""<div class="side"><label>Appliance {n}<select data-pick>{opts}</select></label>
{calculator("", "", "")}</div>"""
    pages.append(page("compare.html", "Compare appliance running costs side by side",
                      "Pick two appliances and compare what they cost to run per hour, day, month and year.",
                      f"""<h1>Compare two appliances</h1>
<p class="lede">Pick two appliances, adjust hours and wattage, and see which is cheaper to run.</p>
<div class="compare">{side("A")}{side("B")}</div>""", 0))

    buy = (f'<p><a class="btn" href="{esc(PROD["buy_url"])}" rel="noopener">Buy for {esc(PROD["price"])} →</a></p>'
           '<p class="small">Secure checkout and instant download via Polar. Works in Excel, Google Sheets, Numbers and LibreOffice.</p>'
           if PROD["buy_url"] else '<p><strong>Available soon.</strong></p>')
    pages.append(page("planner.html", f"{PROD['name']}: spreadsheet for your whole home",
                      "A ready-made spreadsheet that works out what every appliance costs you per year, tracks meter readings and plans savings.",
                      f"""<h1>{esc(PROD['name'])}</h1>
<p class="lede">The calculators on this site do one appliance at a time. This spreadsheet does your whole home, and keeps track month by month.</p>
{buy}
<h2>What's inside</h2>
<ul>
<li><strong>Appliances:</strong> {len(appliances)} common appliances pre-filled with typical wattages. Set what you own and how often you use it, and see each one's cost per year and share of your bill.</li>
<li><strong>Meter tracker:</strong> enter a reading each month; it works out kWh per day, cost including standing charge, and change vs last month.</li>
<li><strong>Savings plan:</strong> 11 practical actions with estimated yearly savings. Mark the ones you'll do and see the total.</li>
<li><strong>Tariff check:</strong> would a day/night tariff save you money? Enter your usage and rates and get a clear answer.</li>
</ul>
<p>Everything uses your own unit rate and standing charge. No sign-up, no app, no data leaves your computer.</p>
<p class="small">Figures are estimates based on typical appliance ratings; your real costs depend on your appliances and habits.</p>""", 0))

    pages.append(page("thanks.html", "Thank you for your purchase", "Purchase confirmation.", """<h1>Thank you!</h1>
<p class="lede">Your Home Energy Cost Planner is ready. You'll get an email from Polar with your download link, and you can also download it from the confirmation page.</p>
<p>Start on the <strong>Start here</strong> tab, then enter your unit rate on the <strong>Settings</strong> tab.</p>
<p>Any problem? Email the address on our <a href="legal.html">legal page</a>.</p>""", 0, '<meta name="robots" content="noindex">'))

    # Home
    rows = "".join(
        f'<tr><td><a href="appliance/{a["slug"]}.html">{esc(a["name"])}</a></td><td>{a["watts"]:,} W</td>'
        f'<td>{money(a["watts"] / 1000 * PRICE)}</td></tr>'
        for a in sorted(appliances, key=lambda a: a["name"]))
    home = f"""<h1>{esc(cfg['tagline'])}</h1>
<p class="lede">Free calculator for the running cost of any electrical appliance. Enter the wattage, how long you use it, and your unit rate.</p>
{calculator(1000, 1)}
<h2>Popular guides</h2>
<ul class="guides">{"".join(f'<li><a href="guides/{g}.html">{esc(t)}</a></li>' for g, t, _ in guide_links)}</ul>
<p><a href="compare.html">Compare two appliances side by side →</a></p>
{promo("")}
<h2 id="all">Running cost per hour by appliance</h2>
<p class="small">At {CUR}{PRICE:.2f}/kWh. Tap an appliance for daily and yearly figures.</p>
<table class="list"><thead><tr><th>Appliance</th><th>Typical power</th><th>Per hour</th></tr></thead><tbody>{rows}</tbody></table>"""
    pages.append(page("index.html", f"{cfg['site_name']}: appliance running cost calculator (UK)",
                      "Free calculator: how much does it cost to run a kettle, heater, tumble dryer and more? Per hour, day and year.",
                      home, 0))

    amazon_line = " As an Amazon Associate we earn from qualifying purchases." if cfg["amazon_tag"] else ""
    pages.append(page("about.html", f"About {cfg['site_name']}", "About this site and affiliate disclosure.", f"""<h1>About</h1>
<p>{esc(cfg['site_name'])} is a free set of calculators that estimate what household appliances cost to run. Figures use typical wattages and a default unit rate; your own costs depend on your appliance and tariff.</p>
<h2 id="disclosure">Affiliate disclosure</h2>
<p>Some links on this site may be affiliate links.{amazon_line} This costs you nothing extra. We don't accept payment for recommendations, and we don't claim to have tested products we link to.</p>""", 0))

    pages.append(page("privacy.html", "Privacy", "Privacy policy.", """<h1>Privacy</h1>
<p>No accounts, no forms, no cookies set by this site. Calculations run in your browser and are not sent anywhere.</p>
<p>We may use privacy-friendly, cookie-free page-view counting (GoatCounter) to see which pages are useful. Affiliate links take you to third-party sites with their own privacy policies.</p>""", 0))

    L = cfg["legal"]
    rows = [("Business", L["trade_name"]), ("KVK number", L["kvk_number"]), ("VAT (BTW) number", L["btw_id"]),
            ("Address", L["address"]), ("Email", L["contact_email"])]
    filled = "".join(f"<tr><th>{k}</th><td>{esc(v)}</td></tr>" for k, v in rows if v)
    legal = (f"<p>This website is operated by:</p><table>{filled}</table>" if filled
             else "<p>Operator details will be listed here.</p>")
    pages.append(page("legal.html", "Legal information", "Website operator details.",
                      f"<h1>Legal information</h1>{legal}", 0))

    # SEO files
    urls = "".join(f"<url><loc>{esc(BASE)}/{p.replace('index.html', '')}</loc></url>" for p in pages)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    (OUT / ".nojekyll").write_text("")
    print(f"Built {len(pages)} pages into {OUT}")


if __name__ == "__main__":
    build()
