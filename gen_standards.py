"""Static strength-standards pages (crawlable, no JavaScript), generated from the same tables as the calculator.

docs/standards/index.html and docs/standards/{powerlifting,weightlifting}/{men,women}/{class}/index.html, plus
docs/sitemap.xml. A class that's gone leads to the nearest one. Run after build.py and build_wl.py.
"""
import json, math, os, html, datetime
from pctlib import quantile

SITE = 'https://strengthpercentile.com'
LB = 0.45359237
PCTS = [10, 25, 50, 75, 90, 95, 99]
SPORTS = {
    'powerlifting': {'file': 'docs/data.json', 'lifts': [('squat', 'Squat'), ('bench', 'Bench press'), ('deadlift', 'Deadlift'), ('total', 'Total')],
                     'round': 2.5, 'who': 'raw, drug-tested powerlifters', 'param': '',
                     'classes': {'M': [59, 66, 74, 83, 93, 105, 120, '120+'], 'F': [47, 52, 57, 63, 69, 76, 84, '84+']},
                     'plus_bw': {'M': 135, 'F': 100}},
    'weightlifting': {'file': 'docs/wl/data.json', 'lifts': [('snatch', 'Snatch'), ('cleanjerk', 'Clean & jerk'), ('total', 'Total')],
                      'round': 1, 'who': 'competitive weightlifters', 'param': 'sp=wl&',
                      'classes': {'M': [60, 65, 70, 75, 85, 95, 110, '110+'], 'F': [49, 53, 57, 61, 69, 77, 86, '86+']},  # the IWF's since 1 August 2026
                      'gone': {'M': {71: 70, 79: 75, 88: 85, 94: 95}, 'F': {48: 49, 58: 57, 63: 61}},  # a class before that: the nearest one now
                      'plus_bw': {'M': 125, 'F': 100}},
}
SEX = {'M': ('men', 'Men'), 'F': ('women', 'Women')}


def rnd(x, step): return round(x / step) * step
def kg(x): return f'{x:g}'
def lb(x): return f'{round(x / LB / 5) * 5:,.0f}'

CSS = """.crumb{font-size:.92rem;color:var(--mut);margin-bottom:8px}.crumb a{text-decoration:none}
.std{margin:0 0 26px;overflow-x:auto}
.std table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;min-width:560px}
.std th,.std td{white-space:nowrap;text-align:right;padding:14px 8px;border-bottom:1px solid var(--line)}.std th:first-child,.std td:first-child{text-align:left;padding-left:0}.std th:last-child,.std td:last-child{padding-right:0}
.std tr:last-child td{border-bottom:0}.std thead th{font-size:.9rem;font-weight:500;color:var(--mut);padding:8px}
.std td b{font-weight:600}.std td small{color:var(--mut);display:block;font-size:.82rem}
.cta{display:inline-block;color:var(--acc);text-decoration:none;font-weight:600;font-size:1.05rem;padding:8px 0}
.sec{padding:22px 0;border-top:1px solid var(--line)}.sec h2{font-size:1.15rem;font-weight:600;letter-spacing:-.01em;margin:0 0 12px}.sec p{margin:0;color:var(--mut);max-width:68ch}
.classes{display:flex;flex-wrap:wrap;gap:8px;padding:0;margin:0;list-style:none}
.classes a{display:block;padding:9px 14px;border-radius:10px;background:var(--soft);text-decoration:none;font-weight:500}
.classes a.on{background:var(--ink);color:var(--bg)}"""

# Header and footer come from the calculator page, so every page shares them exactly.
_INDEX = open('docs/index.html').read()
def _between(a, b): return _INDEX[_INDEX.index(a) + len(a):_INDEX.index(b)]
HEADER = _between('<!--header-->', '<!--/header-->').replace('<a href="/" class="on">', '<a href="/">').replace('<a href="/standards/">', '<a href="/standards/" class="on">')
FOOTER_TMPL = _between('<!--footer-->', '<!--/footer-->')

def page(title, desc, path, body, snap):
    footer = FOOTER_TMPL.replace('<span id="snap">2026</span>', snap)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:image" content="{SITE}/og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme:light)"><meta name="theme-color" content="#000000" media="(prefers-color-scheme:dark)"><link rel="stylesheet" href="/site.css"><style>{CSS}</style></head><body>
{HEADER}
<div class="wrap">{body}
{footer}
</div><script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "472b7ce3b3a14314816f2c2c47df804c"}}'></script></body></html>"""

def cls_label(c): return f'{c} kg' 
def cls_slug(c): return f'{c.rstrip("+")}plus-kg' if isinstance(c, str) else f'{c}kg'

urls = [('/', '1.0'), ('/standards/', '0.9')]
SNAP = datetime.date.fromisoformat(json.load(open('docs/data.json'))['meta']['latest_meet'][:10]).strftime('%B %Y')
index_parts = []
for sport, cfg in SPORTS.items():
    D = json.load(open(cfg['file']))
    for sex in ['M', 'F']:
        word, Word = SEX[sex]
        classes = cfg['classes'][sex]
        links = []
        for c in classes:
            links.append((c, f'/standards/{sport}/{word}/{cls_slug(c)}/'))
        index_parts.append(f'<div class="sec"><h2>{Word}: {sport}</h2><ul class="classes">' + ''.join(f'<li><a href="{u}">{cls_label(c)}</a></li>' for c, u in links) + '</ul></div>')
        for c, url in links:
            bw = cfg['plus_bw'][sex] if isinstance(c, str) else c
            bw_txt = f'{cls_label(c)} class' + (f' (about {bw} kg / {round(bw / LB)} lb)' if isinstance(c, str) else f' ({round(bw / LB)} lb)')
            rows = []
            summary = {}
            for lift, name in cfg['lifts']:
                vals = [rnd(quantile(D, sex, lift, bw, p), cfg['round']) for p in PCTS]
                summary[lift] = vals
                rows.append(f'<tr><td><b>{html.escape(name)}</b></td>' + ''.join(f'<td>{kg(v)} kg<small>{lb(v)} lb</small></td>' for v in vals) + '</tr>')
            main_lifts = [l for l, _ in cfg['lifts'] if l != 'total']
            med = summary['total'][PCTS.index(50)]; p90 = summary['total'][PCTS.index(90)]
            title = f"Strength standards for {word} at {cls_label(c)}: {sport} percentiles"
            desc = (f"What's a good {'/'.join(n.lower() for _, n in cfg['lifts'][:-1])} for {word} weighing {cls_label(c)}? "
                    f"Median total {kg(med)} kg ({lb(med)} lb), 90th percentile {kg(p90)} kg, from real {cfg['who']}.")
            nav = '<ul class="classes">' + ''.join(f'<li><a href="{u}"{" class=on" if cc == c else ""}>{cls_label(cc)}</a></li>' for cc, u in links) + '</ul>'
            calc = f"/?{cfg['param']}s={sex}&u=kg&bw={bw}"
            body = f"""<div class="intro"><div class="crumb"><a href="/standards/">Strength standards</a> › {sport.title()} › {Word}</div>
<h1>{Word}, {cls_label(c)}: {sport} strength standards</h1>
<p>How {cfg['who']} in the {bw_txt} compare. Each number is the best lift at that percentile among {word} near this bodyweight: e.g. the <b>90th percentile</b> column is stronger than 90% of them. The median total here is <b>{kg(med)} kg ({lb(med)} lb)</b>.</p></div>
<div class="std"><table><thead><tr><th>Lift</th>{''.join(f'<th>{p}th</th>' if p != 50 else '<th>Median</th>' for p in PCTS)}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p><a class="cta" href="{calc}">Calculate your exact percentile →</a></p>
<div class="sec"><h2>Other weight classes</h2>{nav}</div>
<div class="sec"><h2>How these are calculated</h2>
<p>From OpenPowerlifting / OpenWeightlifting meet results{', raw and drug-tested only' if sport == 'powerlifting' else ''}. Each lifter counts once, at their best result, and lifters closer to {bw} kg bodyweight count more (a bell curve about ±3.5% wide). Percentiles are among people who compete, a strong crowd.{' The classes are the ones the International Weightlifting Federation has used since 1 August 2026.' if sport == 'weightlifting' else ''}</p></div>"""
            os.makedirs('docs' + url, exist_ok=True)
            open('docs' + url + 'index.html', 'w').write(page(title, desc, url, body, SNAP))
            urls.append((url, '0.7'))
        for old, new in cfg.get('gone', {}).get(sex, {}).items():
            to = f'/standards/{sport}/{word}/{cls_slug(new)}/'
            os.makedirs(f'docs/standards/{sport}/{word}/{cls_slug(old)}', exist_ok=True)
            open(f'docs/standards/{sport}/{word}/{cls_slug(old)}/index.html', 'w').write(
                f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{Word}, {cls_label(new)}: {sport} strength standards</title>'
                f'<link rel="canonical" href="{SITE}{to}"><meta http-equiv="refresh" content="0; url={to}"></head><body><a href="{to}">{Word}, {cls_label(new)}</a></body></html>')

body = ('<div class="intro"><h1>Strength standards by weight class</h1>'
        '<p>Squat, bench, deadlift, snatch and clean &amp; jerk percentiles for men and women in every weight class, from real meet results. '
        'Pick a class, or <a href="/" style="color:inherit">calculate your exact percentile</a>.</p></div>' + ''.join(index_parts))
os.makedirs('docs/standards', exist_ok=True)
open('docs/standards/index.html', 'w').write(page('Strength standards by weight class: powerlifting and weightlifting',
     'Squat, bench, deadlift, snatch and clean & jerk standards for men and women in every weight class, from real competition results.', '/standards/', body, SNAP))

today = datetime.date.today().isoformat()
open('docs/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><priority>{p}</priority></url>\n' for u, p in urls) + '</urlset>\n')
print(len(urls), 'urls')
