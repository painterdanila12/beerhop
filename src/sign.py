"""Неонова вивіска «#I ♥ beer hop» для «Наших локацій». Літери — контури з logo-text.svg; #, I і серце намальовані тут.
Світло кожного напису — окремий шар .nl, блимає лише його прозорість (assets/css/locations.css)."""
import re
from pathlib import Path

def soft(pts, r):  # багатокутник зі скругленими кутами
    out = []; n = len(pts)
    for i, p in enumerate(pts):
        def to(q):
            d = ((q[0]-p[0])**2 + (q[1]-p[1])**2) ** .5; k = min(r, d/2) / d
            return f"{p[0]+(q[0]-p[0])*k:.1f} {p[1]+(q[1]-p[1])*k:.1f}"
        out.append(f"{'L' if i else 'M'}{to(pts[i-1])}Q{p[0]} {p[1]} {to(pts[(i+1) % n])}")
    return "".join(out) + "Z"

HASH = soft([(35,0),(65,0),(65,45),(100,45),(100,0),(130,0),(130,45),(165,45),(165,75),(130,75),(130,115),(165,115),(165,145),(130,145),(130,190),(100,190),(100,145),(65,145),(65,190),(35,190),(35,145),(0,145),(0,115),(35,115),(35,75),(0,75),(0,45),(35,45)], 14) \
     + soft([(65,75),(65,115),(100,115),(100,75)], 9)
HEART = "M100 50C91 17 68 0 48 0C20 0 0 22 0 55C0 105 50 142 100 186C150 142 200 105 200 55C200 22 180 0 152 0C132 0 109 17 100 50Z"

def sign(logo, label):
    r, e2, e1, b, p, o, h = re.findall(r'<path d="([^"]+)"', Path(logo).read_text(encoding="utf-8"))
    g = lambda d, x, y, more="": f'<path d="{d}" transform="translate({x} {y}){more}"/>'
    X, Y = 512, 0
    sets = {
        "hash": g(HASH, 26, 62, " skewX(-7)") + '<rect x="214" y="62" width="42" height="190" rx="21"/>',
        "heart": g(HEART, 284, 66),
        "beer": g(b, X, Y) + g(e1, X+13, Y) + g(e2, X+26, Y) + g(r, X+39, Y),
        "hop": g(h, X-8, Y+18) + g(o, X+5, Y+18) + g(p, X+18, Y+18),
    }
    INK = {"hash": ("#ffe100", "#a88f00", "#ffee3d", "#fffde2"), "heart": ("#ff2a12", "#8f1206", "#ff3d1f", "#ffb59a"),
           "beer": ("#ffe100", "#a88f00", "#ffee3d", "#fffde2"), "hop": ("#b4d2f7", "#7990ab", "#eef5ff", "#ffffff")}
    box = 'viewBox="-50 -62 1070 440"'
    use = lambda k, a: f'<use href="#nk-{k}" {a}/>'
    every = lambda a: "".join(use(k, a) for k in sets)
    blur = lambda i, s: f'<filter id="{i}" filterUnits="userSpaceOnUse" x="-300" y="-300" width="1560" height="940"><feGaussianBlur stdDeviation="{s}"/></filter>'
    thick = lambda w: every(f'fill="#000" stroke="#000" stroke-width="{w}"')
    screws = "".join(f'<g transform="translate({x} {y})"><circle r="6" fill="#23221c" stroke="#7d7a68" stroke-width="1.2"/><path d="M-3-3 3 3" stroke="#a5a18c" stroke-width="1.4"/></g>' for x, y in ((235, 38), (235, 278), (476, 268), (972, 146), (648, 290)))
    base = f'''<svg class="ns" {box} aria-hidden="true"><defs>{"".join(f'<g id="nk-{k}" stroke-linejoin="round">{v}</g>' for k, v in sets.items())}
{blur("nb1", 1.1)}{blur("nb8", 8)}{blur("nb26", 25)}
<mask id="nm" maskUnits="userSpaceOnUse" x="-60" y="-70" width="1110" height="460"><rect x="-60" y="-70" width="1110" height="460" fill="#fff"/>{thick(74)}</mask>
<linearGradient id="ng" x1="0" y1="0" x2="1" y2=".3"><stop stop-color="#8d8528"/><stop offset=".36" stop-color="#6e4420"/><stop offset=".6" stop-color="#7f7a34"/><stop offset="1" stop-color="#7f93a8"/></linearGradient>
<mask id="nw" maskUnits="userSpaceOnUse" x="-60" y="-70" width="1110" height="460">{every('fill="#fff" stroke="#fff" stroke-width="78"')}</mask></defs>
<g opacity=".7" filter="url(#nb8)" transform="translate(5 16)">{every('fill="#000" stroke="#000" stroke-width="70"')}</g>
<rect x="-60" y="-70" width="1110" height="460" fill="#12120c" fill-opacity=".72" mask="url(#nw)"/>
<g mask="url(#nm)" opacity=".5" transform="translate(0 5)"><rect x="-60" y="-70" width="1110" height="460" fill="url(#ng)" mask="url(#nw)"/></g>
<g mask="url(#nm)"><rect x="-60" y="-70" width="1110" height="460" fill="url(#ng)" mask="url(#nw)"/></g>{screws}
<g fill="none"><g transform="translate(4 14)" opacity=".8" filter="url(#nb1)">{every('stroke="#000" stroke-width="11"')}</g>
{"".join(f'<g transform="translate(0 {k})">{every(chr(115)+"troke=" + chr(34) + "#2b2a24" + chr(34) + " stroke-width=" + chr(34) + "9" + chr(34))}</g>' for k in (8, 6, 4, 2))}
{every('stroke="#6d6a5b" stroke-width="9"')}{every('stroke="#98947f" stroke-width="2.5"')}</g></svg>'''
    lit = ""
    for k, (glow, side, tube, core) in INK.items():
        u = lambda c, w, more="": use(k, f'fill="none" stroke="{c}" stroke-width="{w}" {more}')
        lit += f'''<div class="nl nl--{k}"><svg class="ns" {box} aria-hidden="true">
<g filter="url(#nb26)" opacity=".5">{u(glow, 26)}</g><g filter="url(#nb8)" opacity=".6">{u(glow, 12)}</g>
{use(k, f'fill="{glow}" fill-opacity=".07"')}
{u(side, 9, 'transform="translate(0 9)"')}{u(glow, 1.6, 'transform="translate(0 10)" opacity=".8"')}{u(side, 9, 'transform="translate(0 5)"')}{u(glow, 1.6, 'transform="translate(0 6.5)" opacity=".9"')}
{u(glow, 10)}{u(tube, 8)}<g filter="url(#nb1)">{u(core, 5.4)}</g></svg></div>'''
    return f'<div class="nsign" role="img" aria-label="{label}"><div class="nwall"></div>{base}{lit}</div>'
