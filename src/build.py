#!/usr/bin/env python3
"""Сборка сайта beerhop.top в папку dist/.

  python3 src/build.py            — для сервера (ссылки вида /delivery/)
  python3 src/build.py --preview  — для просмотра файлами (ссылки на index.html)

Тексты — src/content.py, точки и контакты — src/site.json, стили и скрипты — assets/.
"""
import html
import json
import os
import random
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from content import T  # noqa: E402
from phone import phone_section  # noqa: E402
from sign import sign

SITE = json.loads((ROOT / "src" / "site.json").read_text(encoding="utf-8"))
DIST = ROOT / "dist"
PREVIEW = "--preview" in sys.argv
LANGS = ["uk", "ru", "en"]
PAGES = ["home", "delivery", "locations", "partners", "franchise", "careers", "faq"]
SLUG = {"home": "", "delivery": "delivery", "locations": "locations",
        "partners": "partners", "franchise": "franchise", "careers": "careers", "faq": "faq"}
VERSION = "44"

esc = html.escape
TV_FONTS = "&family=Handjet:wght@500&family=Press+Start+2P"  # шрифти телевізора, лише на головній


# ---------- адреса ----------

def parts(lang, key):
    p = [] if lang == "uk" else [lang]
    if SLUG[key]:
        p.append(SLUG[key])
    return p


def abs_url(lang, key):
    p = parts(lang, key)
    return SITE["base_url"] + "/" + ("/".join(p) + "/" if p else "")


class Ctx:
    def __init__(self, lang, key):
        self.lang, self.key = lang, key
        self.t = T[lang]
        self.depth = len(parts(lang, key))
        self.up = "../" * self.depth

    def href(self, key, lang=None, anchor=""):
        p = parts(lang or self.lang, key)
        path = "/".join(p) + "/" if p else ""
        if PREVIEW:
            path += "index.html"
        out = self.up + path
        return (out or "./") + anchor

    def asset(self, path):
        return f"{self.up}assets/{path}?v={VERSION}"


# ---------- иконки ----------

def icon(name, cls="ic"):
    paths = {
        "snow": '<path d="M12 2v20M4.9 6.5l14.2 11M4.9 17.5l14.2-11"/><path d="M9.5 3.8 12 6l2.5-2.2M9.5 20.2 12 18l2.5 2.2M3.6 9.9l3.2.7-.9 3.1M20.4 14.1l-3.2-.7.9-3.1M3.6 14.1l3.2-.7-.9-3.1M20.4 9.9l-3.2.7.9 3.1"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "tag": '<path d="M3 12.6V4a1 1 0 0 1 1-1h8.6a1 1 0 0 1 .7.3l7.4 7.4a1 1 0 0 1 0 1.4l-8.6 8.6a1 1 0 0 1-1.4 0l-7.4-7.4a1 1 0 0 1-.3-.7z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
        "drop": '<path d="M12 3s6 6.4 6 11a6 6 0 0 1-12 0c0-4.6 6-11 6-11z"/><path d="M9 14.5a3 3 0 0 0 3 3"/>',
        "door": '<path d="M5 21V4a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v17M3 21h18"/><circle cx="15" cy="12" r="1"/>',
        "pin": '<path d="M12 21s7-6.2 7-11.5a7 7 0 0 0-14 0C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "ext": '<path d="M7 17 17 7M9 7h8v8"/>',
        "insta": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6 8.5-6"/>',
        "menu": '<path d="M4 8h16M4 16h16"/>',
        "close": '<path d="M6 6l12 12M18 6 6 18"/>',
        "plus": '<path d="M12 5v14M5 12h14"/>',
        "fridge": '<rect x="6" y="2.5" width="12" height="19" rx="2"/><path d="M6 10h12M9 6v1.5M9 13v3"/>',
        "bag": '<path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
        "route": '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/>',
        "glass": '<path d="M6 3h12l-1.5 17a1 1 0 0 1-1 1h-7a1 1 0 0 1-1-1L6 3z"/><path d="M6.5 8h11"/>',
        "people": '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.5"/><path d="M15.5 14.2A5 5 0 0 1 21 19"/>',
        "ball": '<circle cx="12" cy="12" r="9"/><path d="m12 7.5 4 2.9-1.5 4.7h-5L8 10.4l4-2.9zM12 3v4.5M20.6 9.5l-4.6.9M17.3 19.3l-2.8-4.2M6.7 19.3l2.8-4.2M3.4 9.5l4.6.9"/>',
        "home": '<path d="M3 11 12 4l9 7M5 10v10h14V10"/><path d="M10 20v-5h4v5"/>',
        "car": '<path d="M4 16V12l2-5h12l2 5v4M4 16h16M4 16v2M20 16v2"/><circle cx="7.5" cy="13.5" r=".8"/><circle cx="16.5" cy="13.5" r=".8"/><path d="M3 21 21 3"/>',
        "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
        "keg": '<rect x="5" y="3" width="14" height="18" rx="3"/><path d="M5 8h14M5 16h14M10 3v2h4V3"/>',
        "apple": '<path d="M12 7c-1.5-1.3-6-1.6-6 4 0 4.5 3 9 6 8 3 1 6-3.5 6-8 0-5.6-4.5-5.3-6-4z"/><path d="M12 7c0-2 1-3.5 3-4"/>',
        "bottle": '<path d="M10 2h4v4l2 3v12a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V9l2-3V2z"/><path d="M8 13h8"/>',
        "snack": '<path d="M4 15c2-6 14-6 16 0l-2 5H6l-2-5z"/><path d="M9 11V5M12 10V4M15 11V5"/>',
        "store": '<path d="M4 9h16l-1-5H5L4 9zM5 9v11h14V9"/><path d="M10 20v-5h4v5"/>',
        "brew": '<path d="M5 21V10l7-6 7 6v11"/><path d="M9 21v-6h6v6M3 21h18"/>',
        "event": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
        "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M17 6l2 2M15 8l2 2"/>',
        "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
        "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5z"/><path d="M19 19v2H6"/>',
        "smile": '<circle cx="12" cy="12" r="9"/><path d="M8.5 14.5a4 4 0 0 0 7 0M9 9.5h.01M15 9.5h.01"/>',
    }
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>')


# ---------- общие части ----------

def head(c, title, desc, has_map=False):
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{abs_url(l, c.key)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{abs_url("uk", c.key)}">'
    ld = {
        "@context": "https://schema.org", "@type": "Organization", "name": "beerhop",
        "url": SITE["base_url"], "logo": SITE["base_url"] + "/assets/img/logo-round.svg",
        "sameAs": [SITE["instagram"]],
    }
    return f"""<!doctype html>
<html lang="{c.t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{abs_url(c.lang, c.key)}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="beerhop">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{abs_url(c.lang, c.key)}">
<meta property="og:locale" content="{c.t['og_locale']}">
<meta property="og:image" content="{SITE['base_url']}/assets/img/og.png">
<meta name="theme-color" content="#0b0b0a">
<link rel="icon" href="{c.asset('img/icon.svg')}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Onest:wght@400;500;600;700&family=Unbounded:wght@400;500;700;800{TV_FONTS if c.key == 'home' else ''}&display=swap">
{f'<link rel="stylesheet" href="{c.asset("vendor/leaflet/leaflet.css")}">' if has_map else ''}
<link rel="stylesheet" href="{c.asset('css/site.css')}">
{f'<link rel="stylesheet" href="{c.asset("css/phone.css")}">' if c.key == 'delivery' else ''}
{f'<link rel="stylesheet" href="{c.asset(f"css/{c.key}.css")}">' if c.key in ('delivery', 'locations') else ''}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>"""


def lang_switch(c, cls="lang"):
    items = []
    for l in LANGS:
        cur = ' aria-current="true"' if l == c.lang else ""
        items.append(f'<a href="{c.href(c.key, l)}" hreflang="{l}" lang="{l}"{cur}>{T[l]["lang_label"]}</a>')
    return f'<div class="{cls}" role="group" aria-label="Language">{"".join(items)}</div>'


def cur(k, c):
    return ' aria-current="page"' if k == c.key else ""


def header(c):
    links = "".join(
        f'<a href="{c.href(k)}"{cur(k, c)}>{c.t["nav"][k]}</a>'
        for k in PAGES)
    mlinks = "".join(
        f'<a href="{c.href(k)}"{cur(k, c)}>{c.t["nav"][k]}</a>'
        for k in PAGES)
    return f"""
<a class="skip" href="#main">{c.t['skip']}</a>
<header class="nav" id="nav">
  <div class="nav__in wrap">
    <a class="nav__logo" href="{c.href('home')}" aria-label="beerhop — {c.t['nav']['home']}">
      <img src="{c.asset('img/logo-text-white.svg')}" alt="beerhop" width="62" height="43">
    </a>
    <nav class="nav__links" aria-label="{c.t['menu']}">{links}</nav>
    <div class="nav__right">
      {lang_switch(c)}
      <button class="btn btn--sm {'tube' if c.key == 'locations' else 'btn--yellow'}" type="button" data-order>{c.t['order']}</button>
      <button class="nav__burger" type="button" aria-controls="mnav" aria-expanded="false" aria-label="{c.t['menu']}" data-burger>
        <span></span><span></span>
      </button>
    </div>
  </div>
  <div class="mnav" id="mnav">
    <nav class="mnav__links">{mlinks}</nav>
    <div class="mnav__foot">
      {lang_switch(c, 'lang lang--lg')}
      <button class="btn btn--yellow btn--block" type="button" data-order>{c.t['order']}</button>
    </div>
  </div>
</header>"""


def loc_name(loc, lang):
    return loc["name"][lang]


def footer(c):
    def loc_li(loc):
        addr = loc["address"][c.lang] if not loc["draft"] else c.t["loc"]["soon"]
        cls = ' class="is-draft"' if loc["draft"] else ""
        return f'<li{cls}><strong>{esc(loc_name(loc, c.lang))}</strong><span>{esc(addr)}</span></li>'

    online = "".join(loc_li(l) for l in SITE["locations"] if l["online"])
    classic = "".join(loc_li(l) for l in SITE["locations"] if not l["online"])
    nav = "".join(f'<li><a href="{c.href(k)}">{c.t["nav"][k]}</a></li>' for k in PAGES)
    f = c.t["footer"]
    phone = (f'<li><a href="tel:{SITE["phone"].replace(" ", "")}">{esc(SITE["phone"])}</a></li>'
             if SITE.get("phone") else "")
    return f"""
<footer class="foot">
  <div class="wrap">
    <div class="foot__grid">
      <div class="foot__col foot__col--locs">
        <h3><span class="dot dot--y"></span>{f['online_title']}</h3>
        <ul class="foot__locs">{online}</ul>
      </div>
      <div class="foot__col foot__col--locs">
        <h3><span class="dot"></span>{f['classic_title']}</h3>
        <ul class="foot__locs">{classic}</ul>
      </div>
      <div class="foot__col">
        <h3>{f['sections']}</h3>
        <ul class="foot__nav">{nav}</ul>
      </div>
      <div class="foot__col">
        <h3>{f['contacts']}</h3>
        <ul class="foot__nav">
          <li><a href="{SITE['instagram']}" target="_blank" rel="noopener">{icon('insta')} {SITE['instagram_handle']}</a></li>
          {phone}
        </ul>
      </div>
    </div>
    <div class="foot__bottom">
      <p class="foot__warn">{f['warning']} <span>{f['age']}</span></p>
      <div class="foot__meta"><span>{f['rights']}</span><span class="foot__sub">beerhop.top</span>{lang_switch(c, 'lang lang--light')}</div>
    </div>
  </div>
</footer>"""


def order_sheet(c):
    s, lo = c.t["sheet"], c.t["loc"]
    rows = []
    for loc in SITE["locations"]:
        if not loc["online"]:
            continue
        if loc["draft"] or not loc["order_url"]:
            sub = lo["soon"] if loc["draft"] else esc(loc["address"][c.lang])
            rows.append(f'''<li class="sheet__row is-draft"><span class="sheet__ic">{icon('pin')}</span>
              <span class="sheet__txt"><strong>{esc(loc_name(loc, c.lang))}</strong><span>{sub}</span></span>
              <span class="sheet__go">{lo['soon_btn']}</span></li>''')
        else:
            rows.append(f'''<li><a class="sheet__row" href="{esc(loc['order_url'])}"><span class="sheet__ic">{icon('pin')}</span>
              <span class="sheet__txt"><strong>{esc(loc_name(loc, c.lang))}</strong><span>{esc(loc['zone'][c.lang])}</span></span>
              <span class="sheet__go">{icon('arrow')}</span></a></li>''')
    return f"""
<dialog class="sheet" id="order" aria-labelledby="order-title">
  <div class="sheet__card">
    <button class="sheet__x" type="button" data-close aria-label="{c.t['close']}">{icon('close')}</button>
    <p class="eyebrow">{c.t['order']}</p>
    <h2 id="order-title">{s['title']}</h2>
    <p class="sheet__lead">{s['lead']}</p>
    <ul class="sheet__list">{''.join(rows)}</ul>
    <p class="sheet__note">{s['classic_note']} <a href="{c.href('locations')}">{s['all']} →</a></p>
  </div>
</dialog>"""


def age_gate(c):
    a = c.t["age"]
    return f"""
<div class="age" id="age" hidden>
  <div class="age__card" role="dialog" aria-modal="true" aria-labelledby="age-title">
    <img src="{c.asset('img/logo-round.svg')}" alt="" width="96" height="96">
    <h2 id="age-title">{a['title']}</h2>
    <p>{a['lead']}</p>
    <div class="age__btns">
      <button class="btn btn--yellow" type="button" data-age-yes>{a['yes']}</button>
      <button class="btn btn--ghost-dark" type="button" data-age-no>{a['no']}</button>
    </div>
    <p class="age__denied" hidden data-age-denied>{a['denied']}</p>
  </div>
</div>"""


def layout(c, title, desc, main, has_map=False):
    return f"""{head(c, title, desc, has_map)}
<body class="p-{c.key}">
<script>try{{if(localStorage.getItem('bh-age')!=='1')document.documentElement.classList.add('age-pending')}}catch(e){{}}</script>
{header(c)}
<main id="main">
{main}
</main>
{footer(c)}
{order_sheet(c)}
{age_gate(c)}
<script src="{c.asset('js/site.js')}" defer></script>
<script src="{c.asset('js/glow.js')}" defer></script>
<script src="{c.asset('js/who.js')}" defer></script>
{f'<script src="{c.asset("js/tv.js")}" defer></script>' if c.key == 'home' else ''}
{map_scripts(c) if has_map else ''}
{f'<script src="{c.asset("js/phone.js")}" defer></script>' if c.key == 'delivery' else ''}
{f'<script src="{c.asset("js/cat.js")}" defer></script>' if c.key == 'delivery' else ''}
{f'<script src="{c.asset("js/locations.js")}" defer></script>' if c.key == 'locations' else ''}
</body>
</html>
"""


# ---------- блоки ----------

# Жидкий свет (assets/js/glow.js). Лента: p — 4 точки кривой Безье (x, y в долях блока), r — толщина в начале и конце.
def rib(p, r):
    return {"p": p, "r": r}


def glow(ribs, small=None):
    """small — раскладка для экранов до 1080 px, чтобы свет не попадал на текст."""
    s = f" data-glow-s='{json.dumps(small)}'" if small else ""
    return f"<canvas class=\"glow\" aria-hidden=\"true\" data-glow='{json.dumps(ribs)}'{s}></canvas>"


GLOW_HERO = glow([rib([.72, -.2, .8, .3, 1.02, -.05, 1.03, .8], [.14, .19]), rib([-.08, .26, .1, .3, .04, .7, -.1, .84], [.1, .12])],
                 [rib([.42, -.1, .7, .06, .95, -.03, 1.14, .2], [.15, .18])])
GLOW_PAGE = glow([rib([.76, -.2, .84, .22, .98, -.08, 1.04, .62], [.13, .18])],
                 [rib([.6, -.12, .8, .02, .98, -.05, 1.14, .1], [.1, .13])])


def page_hero(eyebrow, title, lead, extra=""):
    return f"""
<section class="phero s-dark has-glow">{GLOW_PAGE}
  <div class="wrap">
    <p class="eyebrow reveal">{eyebrow}</p>
    <h1 class="display reveal">{title}</h1>
    <p class="lead reveal">{lead}</p>
    {extra}
  </div>
</section>"""


def sec_head(eyebrow, title, lead="", center=False):
    cls = " sec-head--center" if center else ""
    lead_html = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<div class="sec-head{cls} reveal"><p class="eyebrow">{eyebrow}</p><h2 class="h2">{title}</h2>{lead_html}</div>'


def silhouettes(c):
    """Фото: руки с бутылкой и бокалом против круга жёлтого света."""
    return f"""<div class="scene" aria-hidden="true">
    <img src="{c.asset('img/cheers.webp')}" width="1024" height="1024" alt="" loading="lazy" decoding="async">
  </div>"""


# слои подсветки чёрной кнопки .neon: огонёк, его ореол, жёлтый при наведении и нажатии
NEON = '<i class="neon__a"></i><i class="neon__b"></i><i class="neon__y"></i>'


def cta_band(c, title, lead, over="s-light"):
    """over — фон предыдущей секции: он виден в углах над дугой."""
    return f"""
<div class="{over}"><section class="cta s-dark has-glow">
  {silhouettes(c)}
  <div class="wrap cta__in reveal">
    <div>
      <h2 class="display display--md">{title}</h2>
      <p class="lead">{lead}</p>
    </div>
    <button class="btn btn--lg neon" type="button" data-order>{NEON}{T[c.lang]['home']['hero_cta']} {icon('arrow')}</button>
  </div>
</section></div>"""


def loc_card(c, loc):
    """Вітрина магазину на «Наших локаціях»; фото — поле photo у site.json (assets/img/<photo>.webp)."""
    lo, d = c.t["loc"], c.t["locations"]
    photo = loc.get("photo") or "fr-taps"
    hours = esc(loc["hours"][c.lang]).replace("–", "\u2060–\u2060") or d["no_hours"]
    acts = ""
    if loc["online"] and loc["order_url"]:
        acts += f'<a class="btn btn--yellow btn--sm" href="{esc(loc["order_url"])}">{lo["order"]} {icon("arrow")}</a>'
    if loc["map_url"]:
        acts += f'<a class="btn btn--ghost btn--sm" href="{esc(loc["map_url"])}" target="_blank" rel="noopener">{icon("route")} {lo["route"]}</a>'
    return f"""
<li><figure><img src="{c.asset(f'img/{photo}.webp')}" alt="{esc(d['photo_alt'])}" loading="lazy" decoding="async"><h3>{esc(loc_name(loc, c.lang))}</h3></figure>
  <p><b>{esc(loc["address"][c.lang])}</b><span>{hours}</span></p><div class="lo-acts">{acts}</div></li>"""


# «Асортимент»: мозаика из фото assets/img/range-*.webp (порядок как в content.py): файл, ширина, высота.
RANGE_PHOTOS = [("beer", 1300, 1950), ("cider", 1800, 1200), ("packed", 1800, 1204), ("snacks", 1800, 1363)]


def range_section(c):
    h = c.t["home"]
    items = "".join(
        f'<li class="range__it range__it--{name}"><img src="{c.asset(f"img/range-{name}.webp")}" width="{w}" height="{ht}" alt="" loading="lazy" decoding="async">'
        f'<div class="range__t"><h3>{t}</h3><p>{d}</p></div></li>'
        for (name, w, ht), (t, d) in zip(RANGE_PHOTOS, h["range"]))
    return f"""<section class="range s-dark">
  <div class="wrap split-head">
    <h2 class="ladder reveal">{ladder(h['range_title'])}</h2>
    <p class="range__lead reveal">{h['range_lead']}</p>
  </div>
  <div class="wrap"><ul class="range__row reveal">{items}</ul></div>
</section>"""


def locs_section(c):
    """Точки с доставкой строками; стрелка ведёт в магазин точки, а пока его нет — на карту."""
    h = c.t["home"]
    rows = ""
    for l in SITE["locations"]:
        if not l["online"]:
            continue
        # время не рвётся посередине при переносе строки
        hours = l["hours"][c.lang].replace("–", "\u2060–\u2060").replace(" ", "\u00a0").replace("\u00a0·\u00a0", "\u00a0· ")
        rows += (f'<li><a class="locs__row" href="{esc(l["order_url"] or l["map_url"])}" target="_blank" rel="noopener">'
                 f'<b>{esc(loc_name(l, c.lang))}</b><span>{esc(l["address"][c.lang])}</span>'
                 f'<span>{esc(hours) or h["locs_online"]}</span><i class="locs__go">{icon("arrow")}</i></a></li>')
    return f"""<section class="sec s-light locs">
  <div class="wrap">
    <div class="split-head">
      <h2 class="ladder reveal">{ladder(h['locs_title'])}</h2>
      <div class="locs__side reveal"><p>{h['locs_lead']}</p><a class="btn btn--dark" href="{c.href('locations')}">{h['locs_btn']} {icon('arrow')}</a></div>
    </div>
    <ul class="locs__list reveal">{rows}</ul>
  </div>
</section>"""


# Бокал из Figma: картинка без фона (485×1045 в координатах макета), поверх — пузырьки и звёздочки.
# Звёздочка: файл, x, y, ширина, высота, длительность и сдвиг анимации (с).
GLASS_W, GLASS_H = 485, 1045
STARS = [
    ("star-1", 395, -7, 153, 210, 5.2, -1.6),
    ("star-2", 392, -7, 84, 130, 4.2, -3.4),
    ("star-3", 49, 737, 104, 153, 4.8, -0.4),
    ("star-4", 50, 703, 77, 122, 3.8, -2.3),
]


# «Для кого»: карусель по кругу (assets/js/who.js). Файл assets/img/who-*.webp, размеры, точка кадрирования.
WHO_PHOTOS = [("home", 1024, "62% 100%"), ("friends", 1024, "64% 50%"), ("match", 1365, "60% 55%"),
              ("work", 1024, "45% 50%"), ("rain", 1024, "22% 50%"), ("new", 1024, "50% 50%")]


def who_section(c):
    h = c.t["home"]
    prev, nxt, of = h["who_ui"]
    chev = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="{}"/></svg>')
    cards = "".join(
        f'<article class="who__card"><figure class="who__ph"><img src="{c.asset(f"img/who-{name}.webp")}" width="1024" '
        f'height="{ht}" alt="" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}">'
        f'<h3>{t}</h3></figure><p>{d}</p></article>'
        for (name, ht, pos), (t, d) in zip(WHO_PHOTOS, h["who"]))
    return f"""<section class="sec s-light who" data-who>
  <div class="wrap who__in">
    <div class="who__t reveal"><p class="eyebrow">{h['who_eyebrow']}</p><h2 class="h2">{h['who_title']}</h2></div>
    <div class="who__loop reveal" tabindex="0" role="region" aria-label="{h['who_eyebrow']}">{cards}</div>
    <div class="who__nav">
      <button class="who__btn" type="button" aria-label="{prev}">{chev.format('M15 5l-7 7 7 7')}</button>
      <button class="who__btn" type="button" aria-label="{nxt}">{chev.format('M9 5l7 7-7 7')}</button>
      <span class="who__n" data-of="{of}"></span>
    </div>
  </div>
</section>"""


def beer_bubbles():
    """Пузырьки: цепочки со дна, как в настоящем пиве, и одиночные от стенок."""
    rnd = random.Random(26)  # одинаковая картинка при каждой сборке
    spots = []
    for x in (186, 214, 243, 262, 287, 312):  # цепочки: один x, ровный шаг по времени
        dur, y, n = rnd.uniform(4.6, 6.4), rnd.uniform(830, 885), 5
        shift = rnd.random()
        spots += [(x + rnd.uniform(-2, 2), y, rnd.uniform(2, 4.2), dur, (i / n + shift) % 1) for i in range(n)]
    for x, y in ((112, 440), (128, 500), (150, 610), (172, 720), (372, 470), (352, 560), (338, 660), (322, 760),
                 (200, 800), (300, 840), (228, 870), (272, 850)):
        spots.append((x, y, rnd.uniform(3.6, 7), (y - 230) / rnd.uniform(95, 125), rnd.random()))
    out = []
    for x, y, r, dur, phase in spots:
        top = 292 if 250 < x < 385 else 232  # нижний край пены над этим местом
        out.append(
            f'<g class="bub" style="--rise:{top - y:.0f}px;--p:{phase:.2f};--d:{dur:.1f}s">'
            f'<g class="bub__in"><circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}"/>'
            f'<circle class="bub__hi" cx="{x - r * .3:.1f}" cy="{y - r * .3:.1f}" r="{r * .3:.1f}"/></g></g>')
    return "".join(out)


def beer_glass(c, chips=True):
    stars = "".join(
        f'<span class="star" style="left:{x / GLASS_W:.2%};top:{y / GLASS_H:.2%};width:{w / GLASS_W:.2%};--d:{d}s;--s:{s}s">'
        f'<img src="{c.asset(f"img/{name}.webp")}" width="{w}" height="{h}" alt=""></span>'
        for name, x, y, w, h, d, s in STARS)
    tags = f"""<span class="chip chip--cold">{icon('snow')} {c.t['chip_cold']}</span>
  <span class="chip chip--fast">{icon('clock')} {c.t['chip_fast']}</span>""" if chips else ""
    return f"""
<div class="glass reveal" aria-hidden="true">
  <img class="glass__img" src="{c.asset('img/beer-glass.webp')}" width="{GLASS_W}" height="{GLASS_H}" alt="">
  <svg class="glass__bubbles" viewBox="0 0 {GLASS_W} {GLASS_H}">{beer_bubbles()}</svg>
  {stars}
  {tags}
</div>"""


def map_scripts(c):
    return (f'<script src="{c.asset("vendor/leaflet/leaflet.js")}" defer></script>'
            f'<script src="{c.asset("js/map.js")}" defer></script>')


def map_section(c, cls="s-dark"):
    m = c.t["map"]
    zones = SITE["delivery_zones"]
    data = {
        "zones": zones,
        "t": {k: m[k] for k in ("zones", "upto", "result", "outside", "classic_tip", "order", "demo", "pick", "hint")},
        "locs": [{
            "id": l["id"], "lat": l["lat"], "lng": l["lng"], "online": l["online"], "demo": l.get("demo", False),
            "name": loc_name(l, c.lang),
            "address": l["address"][c.lang] if not l["draft"] else "",
            "order_url": l["order_url"], "zones": l.get("zones"),
        } for l in SITE["locations"] if "lat" in l],
    }

    def item(l):
        demo = f'<span class="mlist__demo">{m["demo"]}</span>' if l.get("demo") else ""
        addr = l["address"][c.lang] if not l["draft"] else c.t["loc"]["soon"]
        dot = "dot dot--y" if l["online"] else "dot"
        return (f'<li><button type="button" class="mlist__btn" data-loc="{l["id"]}"><span class="{dot}"></span>'
                f'<span class="mlist__txt"><strong>{esc(loc_name(l, c.lang))}{demo}</strong><span>{esc(addr)}</span></span></button></li>')

    online = "".join(item(l) for l in SITE["locations"] if l["online"] and "lat" in l)
    classic = "".join(item(l) for l in SITE["locations"] if not l["online"] and "lat" in l)
    legend = "".join(
        f'<li class="legend__row legend__row--{z["key"]}"><span class="legend__sw"></span>'
        f'<span class="legend__txt"><strong>{m["zones"][z["key"]]}</strong>'
        f'<span data-zone-km="{z["key"]}">{m["upto"].format(km=fmt_km(z["radius_m"]))}</span></span>'
        f'{"<b>" + esc(z["price"]) + "</b>" if z.get("price") else ""}</li>'
        for z in zones)
    return f"""
<section class="sec {cls}" id="map">
  <div class="wrap">
    {sec_head(m['eyebrow'], m['title'], m['lead'])}
    <div class="mapbox reveal">
      <div class="mapbox__map" id="bh-map" role="application" aria-label="{m['eyebrow']}"></div>
      <aside class="mapbox__side">
        <ul class="legend">{legend}</ul>
        <p class="mapcheck" data-mapcheck aria-live="polite">{m['hint']}</p>
        <h3 class="mlist__h">{m['online']}</h3>
        <ul class="mlist">{online}</ul>
        <h3 class="mlist__h">{m['classic']}</h3>
        <ul class="mlist">{classic}</ul>
      </aside>
    </div>
  </div>
  <script type="application/json" id="map-data">{json.dumps(data, ensure_ascii=False)}</script>
</section>"""


def fmt_km(m):
    km = m / 1000
    return f"{km:.1f}".rstrip("0").rstrip(".")


def why_section(c):
    """«Чому наша доставка»: ретро-телевізор. Тут лише текст і дані слайдів, сцену будує assets/js/tv.js."""
    h = c.t["home"]
    w = h["why"]
    reasons = [(w[k + "_t"], w[k + "_d"]) for k in ("cold", "fast", "fresh", "free", "door", "area")]
    title, answer = (re.sub(r"<[^>]+>", "", p).strip() for p in h["why_title"].split("<em>"))
    data = {
        "src": c.asset("img/tv/*"),
        "ui": dict(zip(("next", "pause", "play"), h["why_ui"])),
        "slides": [{"t": title, "s": 3600}, {"t": answer, "s": 2400, "hot": 1}] + [{"t": t, "d": d} for t, d in reasons],
    }
    items = "".join(f"<div><dt>{t}</dt><dd>{d}</dd></div>" for t, d in reasons)
    return f"""<section class="tvb s-dark" id="why" data-tv>
  <div class="wrap tvb__text"><h2 class="tvb__h">{h['why_title']}</h2><dl>{items}</dl></div>
  <script type="application/json" data-tv-data>{json.dumps(data, ensure_ascii=False)}</script>
</section>"""


# ---------- страницы ----------

def ladder(title):
    """Заголовок лесенкой: строки через |, > в начале строки — отступ."""
    return " ".join(f'<span class="in">{l[1:]}</span>' if l[0] == ">" else f"<span>{l}</span>" for l in title.split("|"))


def trio(c):
    """Две банки и бутылка на первом экране; звёздочки — те же, что у бокала."""
    img = lambda name, w, h: (f'<img class="trio__{name}" src="{c.asset(f"img/trio-{name}.webp")}" '
                              f'width="{w}" height="{h}" alt="" fetchpriority="high">')
    stars = "".join(
        f'<span class="star" style="left:{x}%;top:{y}%;width:{w}%;--d:{d}s;--s:{s}s"><img src="{c.asset(f"img/star-{n}.webp")}" alt=""></span>'
        for n, x, y, w, d, s in ((1, 14, 4, 11, 5.2, -1), (2, 74, 8, 7, 4.4, -3), (3, 90, 22, 8, 5.8, -2.2), (4, 1, 30, 5, 4.8, -.4)))
    return (f'<div class="trio" aria-hidden="true">{img("can-star", 519, 1160)}{img("can-dark", 487, 1160)}'
            f'{img("bottle", 516, 1500)}{stars}</div>')


def page_home(c):
    h = c.t["home"]
    facts = "".join(f'<div class="fact"><strong>{b}</strong><span>{s}</span></div>' for b, s in h["facts"])
    marquee_items = "".join(f"<span>{w}</span><i></i>" for w in h["marquee"])
    about = "".join(f"<p>{p}</p>" for p in h["about"][:2])
    main = f"""
<section class="top s-dark">
  <div class="wrap top__in">
    <div class="top__txt">
      <h1 class="ladder ladder--xl reveal">{ladder(h['hero_title'])}</h1>
      <p class="top__lead reveal">{h['hero_lead']}</p>
      <div class="btns reveal">
        <button class="btn neon" type="button" data-order>{NEON}{h['hero_cta']} {icon('arrow')}</button>
        <a class="btn btn--ghost" href="{c.href('locations')}">{h['hero_cta2']}</a>
      </div>
    </div>
    {trio(c)}
  </div>
  <div class="wrap"><div class="facts reveal">{facts}</div></div>
</section>

<div class="marquee" aria-hidden="true" data-arc><div class="marquee__track">{marquee_items * 4}</div></div>

<section class="about s-dark">
  <div class="wrap about__in">
    <h2 class="ladder reveal">{ladder(h['about_title'])}</h2>
    <div class="about__img reveal"><img src="{c.asset('img/shop.webp')}" width="924" height="724" alt="" decoding="async"></div>
    <div class="about__txt reveal">{about}</div>
  </div>
</section>

{why_section(c)}

{who_section(c)}

{range_section(c)}

{locs_section(c)}
{cta_band(c, h['cta_title'], h['cta_lead'])}"""
    return layout(c, h["meta_title"], h["meta_desc"], main)


DL_CAT, DL_BAG = (754, 1524), (730, 822)  # розміри стікерів assets/img/dl-cat.webp і dl-thermobag.webp
DL_STEPS = ["dl-fridge", "dl-pour", "dl-bag", "dl-road"]


def page_delivery(c):
    """Стилі — assets/css/delivery.css, відповіді котика — assets/js/cat.js."""
    d = c.t["delivery"]
    img = lambda n, w, h, cls="", alt="", more=' loading="lazy" decoding="async"': (
        f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{c.asset(f"img/{n}.webp")}" width="{w}" height="{h}" alt="{esc(alt)}"{more}>')
    facts = "".join(f"<div><strong>{b}</strong><span>{s}</span></div>" for b, s in d["facts"])
    steps = "".join(
        f"<li><figure>{img(n, 880, 1100, alt=alt)}<h3>{t}</h3></figure><p>{x}</p></li>"
        for n, alt, (t, x) in zip(DL_STEPS, d["chain_alts"], d["chain"]))
    asks = "".join(f'<button type="button" aria-pressed="false" data-a="{esc(x)}">{t}</button>' for t, x in d["blocks"])
    plain = "".join(f"<p><b>{t}.</b> {x}</p>" for t, x in d["blocks"])
    main = f"""
<section class="dl dl-hero">{img("dl-courier", 1400, 1400, "dl-hero__img", more=' fetchpriority="high"')}
  <div class="wrap">
    <div>
      <p class="eyebrow">{d['eyebrow']}</p>
      <h1 class="display">{d['title']}</h1>
      <p class="lead">{d['lead']}</p>
    </div>
    <div class="dl-facts">{facts}</div>
  </div>
</section>
{phone_section(c, ladder, ROOT)}
{map_section(c, "s-dark sec--flush")}
<section class="dl dl-cold">
  <picture><source media="(max-width: 900px)" srcset="{c.asset('img/dl-glow-m.webp')}">{img("dl-glow", 1800, 1060, "dl-cold__bg")}</picture>
  <div class="wrap">
    <h2>{d['chain_title']}</h2>
    <ol>{steps}</ol>
  </div>
</section>
<section class="dl dl-cat">
  <div class="wrap" data-cat>
    <div class="dl-cat__pic">{img("dl-thermobag", *DL_BAG, "dl-cat__bag")}{img("dl-cat", *DL_CAT, "dl-cat__cat", d['cat_alt'])}</div>
    <div>
      <div class="dl-cat__slot" aria-live="polite">
        <p class="dl-say dl-say--hi"><b>{d['cat_hi']}</b>{d['cat_ask']}</p>
        <div class="dl-say dl-say--a" hidden><b></b><span></span></div>
      </div>
      <div class="dl-asks">{asks}</div>
      <noscript>{plain}</noscript>
    </div>
  </div>
</section>
{cta_band(c, T[c.lang]['home']['cta_title'], T[c.lang]['home']['cta_lead'], "dl-paper")}"""
    return layout(c, d["meta_title"], d["meta_desc"], main, has_map=True)


def page_locations(c):
    """Стилі — assets/css/locations.css, вивіска — src/sign.py. Точки з draft не показуємо, замість них блок «Скоро»."""
    d = c.t["locations"]
    ready = [l for l in SITE["locations"] if not l["draft"]]
    online = "".join(loc_card(c, l) for l in ready if l["online"])
    classic = "".join(loc_card(c, l) for l in ready if not l["online"])
    if classic:
        classic = f'<h2 id="classic">{d["classic_title"]}</h2><ul>{classic}</ul>'
    soon = f"""
<section class="lo-soon">
  <div class="wrap">
    <div class="lo-sign" aria-hidden="true"><img src="{c.asset('img/logo-round.svg')}" width="200" height="200" alt=""></div>
    <h2 class="ladder">{ladder(d['soon_title'])}</h2>
    <p>{d['soon_lead']}</p>
  </div>
</section>""" if any(l["draft"] for l in SITE["locations"]) else ""
    main = f"""
<section class="lo-hero s-dark">
  <div class="wrap">
    <div>
      <h1 class="display">{d['title']}</h1>
      <p class="lead">{d['lead']}</p>
      <div class="btns"><a class="btn btn--lg tube" href="#online">{d['pick']} {icon('arrow')}</a></div>
    </div>
    {sign(ROOT / "assets/img/logo-text.svg", esc(d['sign_alt']))}
  </div>
</section>
<section class="lo-shops s-dark" id="online">
  <picture><source media="(max-width: 900px)" srcset="{c.asset('img/dl-glow-m.webp')}"><img class="lo-shops__bg" src="{c.asset('img/dl-glow.webp')}" width="1800" height="1060" alt="" decoding="async"></picture>
  <div class="wrap">
    <h2>{T[c.lang]['loc']['online']}</h2>
    <ul>{online}</ul>{classic}
  </div>
</section>{soon}
{cta_band(c, T[c.lang]['home']['cta_title'], T[c.lang]['home']['cta_lead'], "s-light" if soon else "s-dark")}"""
    return layout(c, d["meta_title"], d["meta_desc"], main)


def mail_form(c, kind, fields, email, subject, options=None):
    f = c.t["form"]
    rows = []
    for name, label, typ in fields:
        if typ == "select":
            opts = "".join(f"<option>{esc(o)}</option>" for o in options)
            rows.append(f'<label class="field"><span>{label}</span><select name="{name}">{opts}</select></label>')
        elif typ == "textarea":
            rows.append(f'<label class="field field--wide"><span>{label}</span><textarea name="{name}" rows="4"></textarea></label>')
        else:
            req = " required" if name in ("name", "contact", "phone") else ""
            rows.append(f'<label class="field"><span>{label}</span><input name="{name}" type="{typ}"{req}></label>')
    return f"""
<form class="form reveal" data-mailto="{esc(email)}" data-subject="{esc(subject)}">
  {''.join(rows)}
  <div class="form__foot field--wide">
    <button class="btn btn--yellow btn--lg" type="submit">{f['send']} {icon('arrow')}</button>
    <p class="form__note">{f['note']}</p>
  </div>
</form>"""


def page_partners(c):
    d, f = c.t["partners"], c.t["form"]
    card_icons = ["brew", "glass", "event", "key"]
    cards = "".join(
        f'<article class="card card--big reveal">{icon(card_icons[i], "ic ic--lg")}<h3>{t}</h3><p>{x}</p></article>'
        for i, (t, x) in enumerate(d["cards"]))
    why = "".join(
        f'<li class="reveal">{icon("check", "ic ic--y")}<div><h3>{t}</h3><p>{x}</p></div></li>' for t, x in d["why"])
    form = mail_form(c, "partners", [
        ("name", f["name"], "text"), ("company", f["company"], "text"),
        ("contact", f["contact"], "text"), ("direction", f["direction"], "select"),
        ("message", f["message"], "textarea")],
        SITE["email_partners"], d["subject"], [t for t, _ in d["cards"]])
    main = f"""
{page_hero(d['eyebrow'], d['title'], d['lead'])}
<section class="sec s-light">
  <div class="wrap"><div class="grid grid--2">{cards}</div></div>
</section>
<section class="sec s-dark p-net">
  <div class="p-net__hero">
    <img class="p-net__img" src="{c.asset("img/partners-net.jpg")}" width="1728" height="576" alt="" loading="lazy" decoding="async">
    <div class="wrap">{sec_head(d['why_eyebrow'], d['why_title'])}</div>
  </div>
  <div class="wrap"><ul class="checks p-net__list">{why}</ul></div>
</section>
<section class="sec s-gray" id="form">
  <div class="wrap split">
    {sec_head(c.t['nav']['partners'], d['form_title'], d['form_lead'])}
    {form}
  </div>
</section>"""
    return layout(c, d["meta_title"], d["meta_desc"], main)


# «Франшиза»: фото магазинов assets/img/fr-*.webp (файл, ширина, высота); подписи — content.py, franchise.gallery.
FR_PHOTOS = [("evening", 1200, 968), ("taps", 1200, 800), ("inside", 1200, 900), ("neon", 1200, 800), ("facade", 1200, 1292),
             ("snacks", 1200, 800), ("fridges", 1200, 800), ("entrance", 1200, 1600), ("barrels", 1200, 1600), ("kiosk", 892, 956)]


def page_franchise(c):
    d, f, fs = c.t["franchise"], c.t["form"], SITE["franchise"]
    facts = "".join(f'<div class="fact"><strong>{b}</strong><span>{s}</span></div>' for b, s in d["facts"])
    hero_extra = (f'<div class="btns reveal"><a class="btn btn--yellow" href="#form">{d["cta"]} {icon("arrow")}</a>'
                  f'<a class="btn btn--ghost" href="#price">{d["cta2"]}</a></div>'
                  f'<div class="facts facts--4 reveal">{facts}</div>')
    fmt = "".join(f"<p>{p}</p>" for p in d["format"])
    val_icons = ["spark", "brew", "smile", "check"]
    vals = ""
    for i, (t, x) in enumerate(d["values"]):
        more = (f'<a class="fr-link" href="{esc(fs["bot_url"])}" target="_blank" rel="noopener">{d["bot"]} {icon("ext")}</a>'
                if i == 2 else "")
        vals += f'<article class="card reveal">{icon(val_icons[i], "ic ic--lg")}<h3>{t}</h3><p>{x}</p>{more}</article>'
    gallery = "".join(
        f'<li><img src="{c.asset(f"img/fr-{name}.webp")}" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async"></li>'
        for (name, w, h), alt in zip(FR_PHOTOS, d["gallery"]))
    steps = "".join(f'<li class="step reveal"><span class="step__n">{i + 1}</span><h3>{t}</h3></li>'
                    for i, t in enumerate(d["steps"]))
    spend = "".join(f'<li class="reveal"><span class="how__n" aria-hidden="true">{i + 1}</span><div><h3>{t}</h3><p>{x}</p></div></li>'
                    for i, (t, x) in enumerate(d["spend"]))
    (cp, ct, cx), (op, ot, ox) = d["company"], d["owner"]
    report = "".join(f'<li class="reveal">{icon("check", "ic ic--y")}<div><h3>{t}</h3><p>{x}</p></div></li>' for t, x in d["report"])
    money = lambda v: f"{v:,}".replace(",", "," if c.lang == "en" else "\u00a0")  # $1,000 / $1 000
    top = max(v for _, v in d["seasons"])
    avg = 800
    bars = "".join(
        f'<li style="--v:{v / top:.3f}"{" class=is-top" if v == top else ""}><b>${money(v)}</b><i></i><span>{t}</span></li>'
        for t, v in d["seasons"])
    brands = "".join(f"<li>{esc(b[c.lang])}</li>" for b in fs["brands"])
    snacks = "".join(f"<li>{esc(b[c.lang])}</li>" for b in fs["snacks"])
    projects = "".join(f'<li class="reveal">{icon("pin")}<span>{esc(p)}</span></li>' for p in d["projects"])
    seo = "".join(f'<li class="reveal"><h3>{t}</h3><p>{x}</p></li>' for t, x in d["seo"])
    faq = "".join(f"""
<details class="qa reveal"{' open' if i == 0 else ''}>
  <summary><span>{q}</span>{icon('plus', 'ic qa__ic')}</summary>
  <div class="qa__a"><p>{a}</p></div>
</details>""" for i, (q, a) in enumerate(d["faq"]))
    form = mail_form(c, "franchise", [
        ("name", f["name"], "text"), ("phone", f["phone"], "tel"),
        ("message", d["comment"], "textarea")],
        SITE["email_franchise"], d["subject"])
    ld = [
        {"@context": "https://schema.org", "@type": "Service", "name": d["meta_title"], "serviceType": "Franchise",
         "provider": {"@type": "Organization", "name": "beerhop", "url": SITE["base_url"]},
         "areaServed": {"@type": "AdministrativeArea", "name": "Kyiv Oblast"}, "description": d["meta_desc"],
         "offers": {"@type": "Offer", "price": "40000", "priceCurrency": "USD", "url": abs_url(c.lang, "franchise") + "#price"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]},
    ]
    main = f"""
{page_hero(d['eyebrow'], d['title'], d['lead'], hero_extra)}
<section class="sec s-light">
  <div class="wrap fr-pass">
    <div>
      {sec_head(d['format_eyebrow'], d['format_title'])}
      <div class="prose reveal">{fmt}</div>
    </div>
    <figure class="fr-pass__ph reveal"><img src="{c.asset('img/fr-team.webp')}" width="1200" height="800" alt="{esc(d['team_alt'])}" loading="lazy" decoding="async"></figure>
  </div>
</section>
<section class="sec s-gray">
  <div class="wrap">
    {sec_head(d['about_eyebrow'], d['about_title'], d['about_lead'])}
    <div class="grid grid--4">{vals}</div>
  </div>
</section>
<section class="sec s-dark fr-gal">
  <div class="wrap fr-gal__head">{sec_head(d['gallery_eyebrow'], d['gallery_title'])}<p class="fr-gal__hint" aria-hidden="true">{d['gallery_hint']} {icon('arrow')}</p></div>
  <ul class="fr-gal__row reveal" tabindex="0" aria-label="{esc(d['gallery_title'])}">{gallery}</ul>
</section>
<section class="sec s-gray">
  <div class="wrap">
    {sec_head(d['steps_eyebrow'], d['steps_title'])}
    <ol class="steps">{steps}</ol>
  </div>
</section>
<section class="sec s-light" id="price">
  <div class="wrap split">
    <div class="fr-stick">
      {sec_head(d['price_eyebrow'], d['price_title'])}
      <div class="fr-price reveal">
        <p class="fr-price__label">{d['price_label']}</p>
        <p class="fr-price__old">{d['price_old_label']} <s>{d['price_old']}</s></p>
        <p class="fr-price__sum">{d['price']}</p>
        <p class="fr-price__note">{d['price_note']}</p>
      </div>
    </div>
    <div>
      <h3 class="fr-sub reveal">{d['spend_title']}</h3>
      <ol class="how__list">{spend}</ol>
    </div>
  </div>
</section>
<section class="sec s-dark">
  <div class="wrap">
    {sec_head(d['split_eyebrow'], d['split_title'])}
    <div class="fr-bar reveal" role="img" aria-label="{cp} — {ct}, {op} — {ot}">
      <span class="fr-bar__co" style="flex:{cp[:-1]}">{cp}</span><span class="fr-bar__own" style="flex:{op[:-1]}">{op}</span>
    </div>
    <div class="fr-shares">
      <div class="reveal"><p class="fr-shares__k">{cp} · {ct}</p><p>{cx}</p></div>
      <div class="reveal"><p class="fr-shares__k fr-shares__k--y">{op} · {ot}</p><p>{ox}</p></div>
    </div>
    <h3 class="fr-sub fr-sub--gap reveal">{d['report_title']}</h3>
    <ul class="checks fr-rep">{report}</ul>
  </div>
</section>
<section class="sec s-light">
  <div class="wrap split">
    <div class="fr-stick">
      {sec_head(d['season_eyebrow'], d['season_title'], d['season_lead'])}
      <p class="fr-avg reveal"><strong>${avg}</strong><span>{d['season_avg']}</span></p>
    </div>
    <ul class="fr-season reveal" style="--avg:{avg / top:.3f}" data-mark="{d['season_mark']}">{bars}</ul>
  </div>
</section>
<section class="sec s-gray">
  <div class="wrap">
    {sec_head(d['partners_eyebrow'], d['partners_title'])}
    <div class="fr-partners">
      <article class="card card--dark fr-excl reveal"><span class="badge badge--y">{d['exclusive_tag']}</span><h3>{d['exclusive'][0]}</h3><p>{d['exclusive'][1]}</p></article>
      <div class="reveal">
        <h3 class="fr-sub">{d['brands_title']}</h3><ul class="fr-pills">{brands}</ul>
        <h3 class="fr-sub fr-sub--sm">{d['snacks_title']}</h3><ul class="fr-pills">{snacks}</ul>
      </div>
    </div>
  </div>
</section>
<section class="sec s-dark">
  <div class="wrap split">
    {sec_head(d['projects_eyebrow'], d['projects_title'], d['projects_lead'])}
    <ul class="fr-proj">{projects}</ul>
  </div>
</section>
<section class="sec s-light">
  <div class="wrap split">
    <div class="fr-stick">
      {sec_head(d['seo_eyebrow'], d['seo_title'], d['seo_lead'])}
      <div class="fr-coin" aria-hidden="true"><canvas data-coin></canvas></div>
    </div>
    <ul class="fr-why">{seo}</ul>
  </div>
</section>
<section class="sec s-gray">
  <div class="wrap wrap--narrow">
    {sec_head(d['faq_eyebrow'], d['faq_title'])}
    <div class="faq">{faq}</div>
  </div>
</section>
<section class="sec s-light" id="form">
  <div class="wrap split">
    {sec_head(d['form_eyebrow'], d['form_title'], d['form_lead'])}
    {form}
  </div>
</section>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script src="{c.asset('js/coin.js')}" defer></script>"""
    return layout(c, d["meta_title"], d["meta_desc"], main)


def page_careers(c):
    d, f = c.t["careers"], c.t["form"]
    job_icons = ["glass", "bag", "store"]
    jobs = "".join(f"""
<article class="job reveal">
  <span class="job__ic">{icon(job_icons[i], 'ic ic--lg')}</span>
  <div class="job__txt"><h3>{t}</h3><p>{x}</p></div>
  <span class="badge">{tag}</span>
  <a class="btn btn--dark btn--sm" href="#form" data-job="{esc(t)}">{f['send']} {icon('arrow')}</a>
</article>""" for i, (t, x, tag) in enumerate(d["jobs"]))
    perk_icons = ["clock", "book", "home", "smile"]
    perks = "".join(
        f'<article class="card card--dark reveal">{icon(perk_icons[i], "ic ic--lg ic--y")}<h3>{t}</h3><p>{x}</p></article>'
        for i, (t, x) in enumerate(d["perks"]))
    form = mail_form(c, "careers", [
        ("name", f["name"], "text"), ("phone", f["phone"], "tel"),
        ("vacancy", f["vacancy"], "select"), ("area", f["area"], "text"),
        ("about", f["about"], "textarea")],
        SITE["email_jobs"], d["subject"], [t for t, _, _ in d["jobs"]])
    main = f"""
{page_hero(d['eyebrow'], d['title'], d['lead'])}
<section class="sec s-light">
  <div class="wrap">
    {sec_head(d['eyebrow'], d['jobs_title'])}
    <div class="jobs">{jobs}</div>
  </div>
</section>
<section class="sec s-gray">
  <div class="wrap">
    {sec_head(d['eyebrow'], d['perks_title'], d['req'])}
    <div class="grid grid--4">{perks}</div>
  </div>
</section>
<section class="sec s-light" id="form">
  <div class="wrap split">
    {sec_head(d['eyebrow'], d['form_title'], d['form_lead'])}
    {form}
  </div>
</section>"""
    return layout(c, d["meta_title"], d["meta_desc"], main)


def page_faq(c):
    d = c.t["faq"]
    items = "".join(f"""
<details class="qa reveal"{' open' if i == 0 else ''}>
  <summary><span>{q}</span>{icon('plus', 'ic qa__ic')}</summary>
  <div class="qa__a"><p>{a}</p></div>
</details>""" for i, (q, a) in enumerate(d["items"]))
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["items"]]}
    insta = f'<div class="btns reveal"><a class="btn btn--ghost" href="{SITE["instagram"]}" target="_blank" rel="noopener">{icon("insta")} {SITE["instagram_handle"]}</a></div>'
    main = f"""
{page_hero(d['eyebrow'], d['title'], d['lead'], insta)}
<section class="sec s-light">
  <div class="wrap wrap--narrow"><div class="faq">{items}</div></div>
</section>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{cta_band(c, T[c.lang]['home']['cta_title'], T[c.lang]['home']['cta_lead'])}"""
    return layout(c, d["meta_title"], d["meta_desc"], main)


RENDER = {"home": page_home, "delivery": page_delivery, "locations": page_locations,
          "partners": page_partners, "franchise": page_franchise, "careers": page_careers, "faq": page_faq}


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "assets", DIST / "assets")
    count = 0
    for lang in LANGS:
        for key in PAGES:
            c = Ctx(lang, key)
            out = DIST.joinpath(*parts(lang, key), "index.html")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(RENDER[key](c), encoding="utf-8")
            count += 1
    urls = "".join(
        "<url><loc>{}</loc>{}</url>".format(
            abs_url(l, k),
            "".join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{abs_url(a, k)}"/>' for a in LANGS))
        for l in LANGS for k in PAGES)
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}</urlset>\n', encoding="utf-8")
    if os.environ.get("BEERHOP_NOINDEX"):
        # тестова копія (Cloudflare Pages на піддомені): не пускати пошуковики
        (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        (DIST / "_headers").write_text("/*\n  X-Robots-Tag: noindex, nofollow\n", encoding="utf-8")
    else:
        (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE['base_url']}/sitemap.xml\n", encoding="utf-8")
    print(f"dist/: {count} страниц{' (preview)' if PREVIEW else ''}")


if __name__ == "__main__":
    build()
