"""«Чотири кроки» на сторінці «Доставка»: айфон, у якому сайт сам проходить шлях замовлення.

Анімація — assets/js/phone.js, стилі — assets/css/phone.css. Товари й адреса на екрані — приклад, цін навмисно немає.
"""
import random
from urllib.parse import quote

UI = {
    "uk": {
        "from": "Звідки привезти?", "near": "Найближче до вас", "shops": [("Паркове Місто", "від 20 хв · 0 ₴"), ("Оболонь", "Оболонський просп., 6А"), ("Мінська", "вул. Левка Лук’яненка, 14А")],
        "menu": "Що наливаємо?", "chips": ["Розливне", "Фасоване", "Сидри", "Снеки"],
        "goods": [("Лагер світлий", "0,5 л"), ("IPA", "0,5 л"), ("Пшеничне", "1 л"), ("Горішки", "100 г")],
        "cart": "Кошик", "where": "Куди привезти?", "street": "Вулиця і будинок", "addr": "вул. Садова, 12",
        "small": [("Під’їзд", "2"), ("Поверх", "5"), ("Квартира", "48")], "when": "Коли", "times": ["Зараз · 20 хв", "19:30", "20:00"],
        "sum": "Товари", "ship": "Доставка", "pay": "Замовити",
        "st": ["Дякуємо,<br>вже наливаємо", "Веземо<br>в термосумці", "Ваше холодне<br>вже тут"],
        "keys": ["йцукенгшщзхї", "фівапролджє", "ячсмитьбю"], "space": "Пробіл", "done": "Готово",
        "go": "Показати крок", "pause": "Пауза", "play": "Продовжити", "demo": "Приклад замовлення на сайті beerhop"},
    "ru": {
        "from": "Откуда привезти?", "near": "Ближе всего к вам", "shops": [("Парковый Город", "от 20 мин · 0 ₴"), ("Оболонь", "Оболонский просп., 6А"), ("Минская", "ул. Левка Лукьяненко, 14А")],
        "menu": "Что наливаем?", "chips": ["Разливное", "Фасованное", "Сидры", "Снеки"],
        "goods": [("Лагер светлый", "0,5 л"), ("IPA", "0,5 л"), ("Пшеничное", "1 л"), ("Орешки", "100 г")],
        "cart": "Корзина", "where": "Куда привезти?", "street": "Улица и дом", "addr": "ул. Садовая, 12",
        "small": [("Подъезд", "2"), ("Этаж", "5"), ("Квартира", "48")], "when": "Когда", "times": ["Сейчас · 20 мин", "19:30", "20:00"],
        "sum": "Товары", "ship": "Доставка", "pay": "Заказать",
        "st": ["Спасибо,<br>уже наливаем", "Везём<br>в термосумке", "Ваше холодное<br>уже здесь"],
        "keys": ["йцукенгшщзхъ", "фывапролджэ", "ячсмитьбю"], "space": "Пробел", "done": "Готово",
        "go": "Показать шаг", "pause": "Пауза", "play": "Продолжить", "demo": "Пример заказа на сайте beerhop"},
    "en": {
        "from": "Where from?", "near": "Closest to you", "shops": [("Parkove Misto", "from 20 min · ₴0"), ("Obolon", "6A Obolonskyi Ave"), ("Minska", "14A Levka Lukianenka St")],
        "menu": "What’s on tap?", "chips": ["Draft", "Bottled", "Ciders", "Snacks"],
        "goods": [("Light lager", "0.5 l"), ("IPA", "0.5 l"), ("Wheat beer", "1 l"), ("Nuts", "100 g")],
        "cart": "Cart", "where": "Where to?", "street": "Street and building", "addr": "12 Sadova St",
        "small": [("Entrance", "2"), ("Floor", "5"), ("Flat", "48")], "when": "When", "times": ["Now · 20 min", "19:30", "20:00"],
        "sum": "Items", "ship": "Delivery", "pay": "Order",
        "st": ["Thank you,<br>pouring now", "On the way<br>in a cold bag", "Your cold one<br>is here"],
        "keys": ["qwertyuiop", "asdfghjkl", "zxcvbnm"], "space": "space", "done": "Done",
        "go": "Show step", "pause": "Pause", "play": "Play", "demo": "Example order on the beerhop site"},
}


def squircle(x, y, w, h, r):
    """Прямокутник із «безперервними» кутами, як в iOS."""
    pts = [(1.52866, 0), (1.08849, 0), (.86841, 0), (.66993, .0655), (.63149, .07491), (.37282, .16906), (.16906, .37282),
           (.07491, .63149), (0, .86841), (0, 1.08849), (0, 1.52866)]
    corners = [lambda a, b: (x + w - a * r, y + b * r), lambda a, b: (x + w - b * r, y + h - a * r),
               lambda a, b: (x + a * r, y + h - b * r), lambda a, b: (x + b * r, y + a * r)]
    out = []
    for i, f in enumerate(corners):
        p = ["%.2f %.2f" % f(*q) for q in pts]
        out.append(f"{'L' if i else 'M'}{p[0]}C{p[1]} {p[2]} {p[3]}L{p[4]}C{p[5]} {p[6]} {p[7]}C{p[8]} {p[9]} {p[10]}")
    return "".join(out) + "Z"


BODY, BEZEL, SCREEN = squircle(0, 0, 432, 904, 76), squircle(4.5, 4.5, 423, 895, 72), squircle(0, 0, 402, 874, 61)

FRAME = f"""<svg class="ph__frame" viewBox="0 0 432 904" aria-hidden="true"><defs>
<linearGradient id="ph-m" x1="0" x2="1" y1="0" y2="0"><stop offset="0" class="m1"/><stop offset=".006" class="m2"/><stop offset=".5" class="m3"/><stop offset=".994" class="m2"/><stop offset="1" class="m1"/></linearGradient>
<linearGradient id="ph-e" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".12" stop-color="#fff" stop-opacity=".35"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset=".9" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity=".8"/></linearGradient></defs>
<path d="{BODY}" fill="url(#ph-m)"/>
<g class="ph__band"><path d="M0 92h5v5H0zM427 92h5v5h-5zM0 807h5v5H0zM427 807h5v5h-5zM92 899h5v5h-5zM335 0h5v5h-5z"/></g>
<path d="{squircle(1.3, 1.3, 429.4, 901.4, 75)}" fill="none" stroke="url(#ph-e)" stroke-width="1"/>
<path d="{squircle(3.4, 3.4, 425.2, 897.2, 73)}" fill="none" stroke="#000" stroke-opacity=".38" stroke-width="1.3"/>
<path d="{BEZEL}" fill="#040404"/>
<path d="{squircle(5.4, 5.4, 421.2, 893.2, 71)}" fill="none" stroke="#fff" stroke-opacity=".13" stroke-width=".8"/>
<rect x="186" y="6.3" width="60" height="2.6" rx="1.3" fill="#1b1b1b"/></svg>"""


def drops():
    """Краплі конденсату на банці (фон, обрізаний за формою банки)."""
    rnd = random.Random(7)
    out = []
    for _ in range(150):
        x, y, r = rnd.uniform(4, 296), rnd.uniform(60, 640), rnd.choice([1.2, 1.6, 2, 2.4, 3, 4.2])
        k = rnd.uniform(1, 1.35)
        out.append(f'<g transform="translate({x:.0f} {y:.0f})"><ellipse rx="{r}" ry="{r * k:.1f}" fill="url(#d)"/>'
                   f'<circle cx="{-r * .3:.1f}" cy="{-r * .4:.1f}" r="{r * .28:.1f}" fill="#fff" fill-opacity=".95"/></g>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 668"><defs><radialGradient id="d" cy=".25"><stop offset="0" stop-color="#fff" stop-opacity=".05"/>'
           '<stop offset=".7" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity=".6"/></radialGradient></defs>' + "".join(out) + "</svg>")
    return "data:image/svg+xml," + quote(svg, safe=" =:/'(),.-")


def city():
    """Умовна темна карта за вікном «Звідки привезти?»."""
    rnd = random.Random(4)
    thin, mid = [], []
    v = -260
    while v < 700:
        (mid if rnd.random() < .22 else thin).append(f"M{v} -200V1100")
        v += rnd.randint(26, 58)
    v = -200
    while v < 1000:
        a = rnd.choice([-260, -260, 60, 180])
        (mid if rnd.random() < .22 else thin).append(f"M{a} {v}H700")
        v += rnd.randint(28, 64)
    return f"""<svg class="map" viewBox="0 0 402 520" preserveAspectRatio="xMidYMin slice" aria-hidden="true"><rect width="402" height="520" fill="#191917"/>
<g transform="rotate(-17 200 260)" fill="none"><path d="{''.join(thin)}" stroke="#262624" stroke-width="2"/><path d="{''.join(mid)}" stroke="#33332f" stroke-width="5"/></g>
<path d="M30 130c40-22 92-8 96 26s-40 52-78 40-54-46-18-66z" fill="#20221b"/>
<path d="M330-20c-34 70 30 120 2 196s-60 96-22 170 60 110 40 200h90V-20z" fill="#0c0c0b"/>
<path d="M-20 300C90 262 150 300 230 250S330 90 420 70" fill="none" stroke="#45443e" stroke-width="7"/>
<g class="zone"><circle cx="176" cy="206" r="118"/><circle cx="176" cy="206" r="74"/></g>
<g class="pins"><g class="pin pin--1" transform="translate(176 206)"><circle r="15"/><circle r="6"/></g><g class="pin" transform="translate(292 142)"><circle r="11"/><circle r="4.5"/></g><g class="pin" transform="translate(276 268)"><circle r="11"/><circle r="4.5"/></g></g></svg>"""


CHEV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg>'
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
STATUS = """<div class="ios"><b>9:41</b><i class="isle"></i><span><svg viewBox="0 0 78 14" fill="currentColor"><rect x="0" y="8.5" width="3.2" height="4.5" rx="1"/><rect x="5" y="6" width="3.2" height="7" rx="1"/><rect x="10" y="3.3" width="3.2" height="9.7" rx="1"/><rect x="15" y=".5" width="3.2" height="12.5" rx="1"/>
<path d="M33.500 2.900c2.400 0 4.600.95 6.200 2.500l1.200-1.250A10.600 10.600 0 0 0 33.500 1.100c-2.900 0-5.500 1.150-7.400 3.050l1.200 1.250a8.900 8.900 0 0 1 6.200-2.500zm0 3.900c1.350 0 2.600.52 3.500 1.380l1.230-1.260A6.850 6.850 0 0 0 33.500 5c-1.850 0-3.520.73-4.730 1.920L30 8.180a5.060 5.060 0 0 1 3.500-1.380zm2.300 2.620a3.350 3.350 0 0 0-4.600 0l2.300 2.380z"/>
<rect x="49.500" y="1" width="23" height="11.500" rx="3.600" fill="none" stroke="currentColor" stroke-opacity=".4"/><rect x="51" y="2.500" width="20" height="8.500" rx="2.300"/><path d="M74 5v3.600c.8-.3 1.300-1 1.300-1.800S74.800 5.300 74 5z" fill-opacity=".45"/></svg></span></div>"""


def phone(c, root):
    u = UI[c.lang]
    img = lambda n: c.asset(f"img/{n}")
    shops = "".join(f'<li{" data-row" if i == 0 else ""}><i></i><span><b>{n}</b><small>{s}</small></span><em>{CHEV}</em></li>' for i, (n, s) in enumerate(u["shops"]))
    art = [f'<img src="{img("trio-can-star.webp")}" alt="">', f'<img src="{img("trio-can-dark.webp")}" alt="">', f'<img src="{img("trio-bottle.webp")}" alt="">',
           (root / "assets/img/phone-snacks.svg").read_text(encoding="utf-8").strip()]
    goods = "".join(f'<li data-good="{i}"><div class="tile">{a}</div><b>{n}</b><small>{s}</small><i class="plus"><u>+</u><s>0</s></i></li>'
                    for i, (a, (n, s)) in enumerate(zip(art, u["goods"])))
    keys = u["keys"]
    row = lambda s: "".join(f'<i data-k="{k}">{k}</i>' for k in s)
    kb = (f'<div class="kb"><p>{row(keys[0])}</p><p>{row(keys[1])}</p><p><i class="sp">⇧</i>{row(keys[2])}<i class="sp">⌫</i></p>'
          f'<p><i class="sp w">123</i><i class="space" data-k=" ">{u["space"]}</i><i class="sp w" data-done>{u["done"]}</i></p></div>')
    small = "".join(f'<div class="f f--s" data-small="{v}"><small>{n}</small><b></b></div>' for n, v in u["small"])
    times = "".join(f"<i>{t}</i>" for t in u["times"])
    stars = "".join(f'<img class="st st--{n}" src="{img(f"star-{n}.webp")}" alt="">' for n in (1, 2, 3, 4))
    can = img("trio-can-star.webp")
    nav = lambda t: f'<div class="tb"><i>{CHEV}</i><b>{t}</b></div>'
    return f"""<div class="ph" data-phone data-addr="{u['addr']}" role="img" aria-label="{u['demo']}">
<div class="ph__shadow"></div>
<div class="ph__b" aria-hidden="true">
  <div class="ph__btns"><i></i><i></i><i></i><i></i></div>
  <div class="ph__front">{FRAME}
  <div class="ph__s">
    <div class="sc sc1" data-sc="1"><div class="site"><img src="{img('logo-text-white.svg')}" alt=""><i></i></div>{city()}
      <div class="from"><s></s><h4>{u['from']}</h4><p>{u['near']}</p><ul>{shops}</ul></div></div>
    <div class="sc sc2" data-sc="2">{nav(u['shops'][0][0])}<h4>{u['menu']}</h4><div class="chips">{''.join(f'<i>{x}</i>' for x in u['chips'])}</div><ul class="goods">{goods}</ul>
      <div class="cart" data-cart><i data-n>0</i><b>{u['cart']}</b>{ARROW}</div></div>
    <div class="sc sc3" data-sc="3">{nav(u['cart'])}<h4>{u['where']}</h4>
      <div class="f" data-street><small>{u['street']}</small><b></b></div><div class="f3">{small}</div>
      <p class="lab">{u['when']}</p><div class="times">{times}</div>
      <dl><dt>{u['sum']}</dt><dd data-n>0</dd><dt>{u['ship']}</dt><dd class="free">0 ₴</dd></dl>
      <div class="pay" data-pay>{u['pay']}</div>{kb}</div>
    <div class="sc sc4" data-sc="4"><div class="sun"></div>{''.join(f'<h4 class="say say--{i + 1}">{t}</h4>' for i, t in enumerate(u['st']))}
      <svg class="spin" viewBox="0 0 48 48" fill="none"><circle cx="24" cy="24" r="20" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-dasharray="92 40"/></svg></div>
    <div class="url"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 10V8a5 5 0 0 1 10 0v2h.5A1.500 1.500 0 0 1 19 11.500v7a1.500 1.500 0 0 1-1.500 1.500h-11A1.500 1.500 0 0 1 5 18.500v-7A1.500 1.500 0 0 1 6.500 10zm2 0h6V8a3 3 0 0 0-6 0z"/></svg><span data-url>beerhop.top</span></div>
    {STATUS}<i class="homebar"></i><i class="finger"></i>
  </div>
  <div class="ph__glass"></div></div>
  <div class="ph__can"><div class="ph__float"><img src="{can}" alt=""><i style="-webkit-mask-image:url({can});mask-image:url({can});background-image:url(&quot;{drops()}&quot;)"></i></div>{stars}</div>
</div></div>"""


def phone_section(c, ladder, root):
    h, u = c.t["home"], UI[c.lang]
    steps = "".join(
        f'<li class="pst__i" data-step="{i}"><span class="pst__n" aria-hidden="true">{i}</span><div><h3>{t}</h3><p>{nbsp(d)}</p></div>'
        f'<button type="button" class="pst__go" data-go="{i}" aria-label="{u["go"]} {i}: {t}"></button><i class="pst__p"></i></li>'
        for i, (t, d) in enumerate(h["steps"], 1))
    return f"""<section class="phs s-dark" id="steps" data-phs><div class="wrap pb">
<h2 class="ladder">{ladder(h["how_title"])}</h2>
<ol class="pst">{steps}</ol>
<div class="pb__c"><div class="pb__glow"></div>{phone(c, root)}
<button type="button" class="pctl" data-pause data-t-pause="{u["pause"]}" data-t-play="{u["play"]}" aria-label="{u["pause"]}"><svg viewBox="0 0 24 24" fill="currentColor"><path class="i-pause" d="M7 5h3.500v14H7zM13.500 5H17v14h-3.500z"/><path class="i-play" d="M8 5l11 7-11 7z"/></svg></button></div>
<div class="psegs" aria-hidden="true">{'<i data-seg></i>' * 4}</div>
</div></section>"""


def nbsp(s):
    return s.replace(" ₴", "\u00a0₴")
