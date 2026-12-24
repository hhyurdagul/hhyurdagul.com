"""Render the project social previews (1200x720 PNG, one per project).

Writes static/images/projects/<slug>-card.png for every project, or only for the
slugs given as arguments:

    nix run .#project-cards                       # all cards
    nix run .#project-cards -- floodguard muninn  # just these

Every card shares one layout: a dark background in the project's own tone, a
large headline (a real result from the case study), a one-line
subline and one abstract motif in the lower half. The motifs are illustrations:
nothing in them is client imagery, and no chart-like shape carries axes or values.
Run from the repository root.
"""
import math
import pathlib
import random
import sys
import tempfile
from dataclasses import dataclass

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path.cwd()
FONTS = ROOT / "static" / "fonts"
OUT = ROOT / "static" / "images" / "projects"
W, H = 1200, 720


@dataclass
class Card:
    headline: str
    subline: str
    bg: str  # page colour behind the art
    ink: tuple  # (headline, subline)
    art: str  # full-bleed SVG


def face(family, stem, weight):
    return "".join(
        f'@font-face{{font-family:"{family}";font-weight:{weight};'
        f'src:url("{(FONTS / stem.format(subset)).as_uri()}") format("woff2");{rng}}}'
        for subset, rng in (("latin", ""), ("latin-ext", "unicode-range:U+0100-024F,U+1E00-1EFF;"))
    )


BASE_CSS = (
    face("Instrument Sans", "instrument-sans-{}.woff2", "400 700")
    + f"""
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:var(--bg)}}
.art{{position:absolute;inset:0}}
.text{{position:absolute;left:64px;top:56px;color:var(--ink);white-space:nowrap}}
h1{{margin:0;font:600 136px/1.05 "Instrument Sans",sans-serif;letter-spacing:-0.045em}}
.sub{{margin-top:20px;font:400 48px/1.25 "Instrument Sans",sans-serif;color:var(--sub)}}
"""
)


def svg_open(*defs):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{"".join(defs)}</defs>')


def glow(inner, outer, cx="30%", cy="80%"):
    """The radial background every card except MetaTwin's street scene uses."""
    return (f'<radialGradient id="glow" cx="{cx}" cy="{cy}" r="70%">'
            f'<stop offset="0" stop-color="{inner}"/><stop offset="1" stop-color="{outer}"/></radialGradient>')


def fade(colour, top):
    """A vertical fill fading from `top` opacity to nearly clear, for areas under a line."""
    return (f'<linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{colour}" '
            f'stop-opacity="{top}"/><stop offset="1" stop-color="{colour}" stop-opacity="0.03"/></linearGradient>')


def path(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


# ---------------------------------------------------------------- FlexResolve

def flexresolve():
    """Past tickets as coloured clusters and a new ticket landing among them."""
    clusters = [
        ((150, 480), "#E07A5F"), ((370, 610), "#5B8DEF"), ((440, 420), "#D99A2B"),
        ((670, 540), "#8B7CF6"), ((880, 420), "#33A391"), ((930, 630), "#D46A93"),
        ((1090, 510), "#7AAA43"),
    ]
    ticket = (690, 535)  # lands in the violet cluster
    rnd = random.Random(7)
    pts = []
    for (cx, cy), colour in clusters:
        for _ in range(16):
            x = cx + (rnd.random() + rnd.random() + rnd.random() - 1.5) * 110
            y = cy + (rnd.random() + rnd.random() + rnd.random() - 1.5) * 70
            pts.append((x, y, colour))
    near = sorted((p for p in pts if p[2] == "#8B7CF6"), key=lambda p: math.dist(p[:2], ticket))[:5]
    parts = [svg_open(glow("#2A2550", "#14131B")), f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    parts += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="{c}" fill-opacity="0.88"/>' for x, y, c in pts]
    parts += [f'<line x1="{ticket[0]}" y1="{ticket[1]}" x2="{x:.1f}" y2="{y:.1f}" stroke="#ffffff" '
              'stroke-opacity="0.7" stroke-width="3" stroke-dasharray="6 6"/>' for x, y, _ in near]
    tx, ty = ticket
    parts.append(f'<circle cx="{tx}" cy="{ty}" r="54" fill="#8B7CF6" fill-opacity="0.25" stroke="#B4AAFF" stroke-width="5"/>'
                 f'<circle cx="{tx}" cy="{ty}" r="24" fill="#ffffff"/></svg>')
    return Card(
        headline="24% → 7%",
        subline="tickets re-routed after first assignment",
        bg="#14131B", ink=("#F4F2FF", "#C9C5E6"),
        art="".join(parts))


# ---------------------------------------------------------------- MetaTwin

def metatwin():
    """An illustrative street: LiDAR rings, detected damage, markings and shop signs."""
    horizon, sensor = 500, (600, 830)  # the mapping vehicle sits just below the frame
    damage, marking, sign, points = "#F2994A", "#56CCF2", "#BB86FC", "#6FE3C1"

    def box(x, y, w, h, colour):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{colour}" fill-opacity="0.12" '
                f'stroke="{colour}" stroke-width="6"/>')

    rnd = random.Random(11)
    facades, x = [], -20
    while x < W:
        w = rnd.randint(95, 175)
        facades.append((x, w, rnd.randint(95, 155), rnd.choice(["#24323D", "#2A3A46", "#1F2B34", "#2E3F4B"])))
        x += w + 4

    rnd = random.Random(5)
    parts = [svg_open('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
                      '<stop offset="0" stop-color="#0F161C"/><stop offset="1" stop-color="#1A2731"/></linearGradient>'),
             f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    # Facades, windows and the LiDAR returns along their edges.
    for x, w, h, shade in facades:
        top = horizon - h
        parts.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{shade}"/>')
        for wy in range(top + 22, horizon - 70, 34):
            for wx in range(x + 16, x + w - 24, 30):
                parts.append(f'<rect x="{wx}" y="{wy}" width="14" height="18" rx="2" fill="#3B5060" fill-opacity="0.7"/>')
        for _ in range(int(w / 6)):
            parts.append(f'<circle cx="{x + rnd.random() * w:.1f}" cy="{top + rnd.gauss(0, 2):.1f}" r="2" '
                         f'fill="{points}" fill-opacity="0.75"/>')
        for _ in range(int(h / 9)):
            parts.append(f'<circle cx="{x + rnd.gauss(0, 1.5):.1f}" cy="{top + rnd.random() * h:.1f}" r="1.8" '
                         f'fill="{points}" fill-opacity="0.55"/>')
    # Sidewalks and road in perspective.
    parts.append(f'<rect x="0" y="{horizon}" width="{W}" height="{H - horizon}" fill="#26313A"/>'
                 f'<polygon points="-260,{H} {W + 260},{H} 700,{horizon} 500,{horizon}" fill="#323D46"/>')
    # Centre-line dashes, growing towards the viewer.
    for t0 in (0.08, 0.22, 0.40, 0.62, 0.88):
        t1 = min(t0 + 0.07 + t0 * 0.08, 1.0)
        y0, y1 = horizon + (H - horizon) * t0, horizon + (H - horizon) * t1
        w0, w1 = 2 + 10 * t0, 2 + 10 * t1
        parts.append(f'<polygon points="{600 - w0},{y0:.0f} {600 + w0},{y0:.0f} {600 + w1},{y1:.0f} {600 - w1},{y1:.0f}" fill="#E8E4D8"/>')
    # A turn arrow in the right lane and a crack in the left one.
    parts.append('<path d="M772 692 l0 -62 l-22 0 l36 -40 l36 40 l-22 0 l0 62 z" fill="#E8E4D8"/>')
    crack = [(330, 670), (352, 652), (371, 660), (392, 636), (418, 644), (441, 622), (463, 630)]
    parts.append('<polyline points="' + " ".join(f"{x},{y}" for x, y in crack)
                 + '" fill="none" stroke="#11171C" stroke-width="5" stroke-linejoin="round"/>')
    # LiDAR scan rings on the road surface.
    for r in (170, 250, 340, 450, 580):
        for i in range(70):
            a = math.pi + math.pi * i / 69
            px, py = sensor[0] + r * 1.6 * math.cos(a), sensor[1] + r * 0.62 * math.sin(a)
            if horizon < py < H and 0 < px < W:
                parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.2" fill="{points}" fill-opacity="0.6"/>')
    # Shop signs on two facades, with their detections.
    for (x, w, _, _), text in ((facades[1], "ECZANE"), (facades[-3], "KUAFÖR")):
        sx, sy, sw = x + 10, horizon - 64, w - 20
        parts.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="30" rx="3" fill="#E8E4D8"/>'
                     f'<text x="{sx + sw / 2}" y="{sy + 22}" text-anchor="middle" '
                     f'style="font:700 19px Instrument Sans,sans-serif;fill:#1F2B34;letter-spacing:.06em">{text}</text>')
        parts.append(box(sx - 6, sy - 6, sw + 12, 42, sign))
    parts.append(box(318, 608, 160, 76, damage) + box(738, 578, 96, 124, marking) + "</svg>")
    return Card(
        headline="Street to registry",
        subline="a city inventory from 360° imagery and LiDAR",
        bg="#0F161C", ink=("#EEF3F5", "#B9CBD3"),
        art="".join(parts))


# ---------------------------------------------------------------- FloodGuard

def floodguard():
    """Rain over a basin, a flood wave passing a high-flow line, and a staff gauge."""
    water, line, cut = "#4FB3E8", "#9AD8FF", "#F2994A"
    rnd = random.Random(3)

    def discharge(x):
        # Base flow with a sharp rise and a long recession: a hydrograph's shape, not data.
        t = (x - 600) / 90
        rise = math.exp(-t * t) if t < 0 else math.exp(-t / 2.6)
        return 640 - 270 * rise - 10 * math.sin(x / 75)

    xs = range(-10, W + 11, 6)
    flow = [(x, discharge(x)) for x in xs]
    late = [(x, discharge(x - 22) + 10) for x in xs]  # a second wave, slightly behind
    parts = [svg_open(glow("#123447", "#0B1620", cy="85%"), fade(water, 0.45)),
             f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # Rain streaks over the upper basin.
    for _ in range(70):
        x, y = rnd.uniform(240, 560), rnd.uniform(345, 460)
        parts.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x - 7:.0f}" y2="{y + 22:.0f}" stroke="{line}" '
                     f'stroke-opacity="{rnd.uniform(0.25, 0.6):.2f}" stroke-width="2.5" stroke-linecap="round"/>')
    parts.append(f'<path d="{path(flow)} L{W + 10},{H} L-10,{H} Z" fill="url(#fill)"/>')
    # River ripples under the wave.
    for i, y in enumerate((664, 684, 704)):
        ripple = [(x, y + 6 * math.sin(x / 38 + i * 1.7)) for x in xs]
        parts.append(f'<path d="{path(ripple)}" fill="none" stroke="{line}" stroke-opacity="{0.28 - i * 0.06:.2f}" stroke-width="3"/>')
    parts.append(f'<path d="{path(late)}" fill="none" stroke="{line}" stroke-opacity="0.55" stroke-width="4" stroke-dasharray="10 9"/>')
    parts.append(f'<path d="{path(flow)}" fill="none" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>')
    # The high-flow line the wave crosses.
    parts.append(f'<line x1="0" y1="500" x2="{W}" y2="500" stroke="{cut}" stroke-width="5" stroke-dasharray="18 12"/>')
    # A staff gauge standing in the river at its current level, E-pattern marks with no numbers.
    gx, top, bottom = 120, 370, H
    level = round(discharge(gx + 28))
    parts.append(f'<rect x="{gx}" y="{top}" width="56" height="{bottom - top}" rx="4" fill="#E8EEF2"/>')
    for i, y in enumerate(range(top + 14, bottom - 10, 14)):
        w = 34 if i % 5 == 0 else 20
        parts.append(f'<rect x="{gx + 8}" y="{y}" width="{w}" height="7" fill="#1B2A36"/>')
    parts.append(f'<rect x="{gx}" y="{level}" width="56" height="{bottom - level}" fill="{water}" fill-opacity="0.55"/>'
                 f'<line x1="{gx - 30}" y1="{level}" x2="{gx + 86}" y2="{level}" stroke="{line}" stroke-width="4" '
                 'stroke-linecap="round"/></svg>')
    return Card(
        headline="3 warning systems",
        subline="running the AI river-discharge forecasts",
        bg="#0B1620", ink=("#EEF6F9", "#B8D0DB"),
        art="".join(parts))


# ---------------------------------------------------------------- Muninn

def muninn():
    """A vault of linked Markdown notes."""
    green, paper = "#7FD69A", "#E9EFE6"
    notes = [(64, 350), (470, 340), (896, 356), (250, 536), (690, 530)]
    links = [(0, 1), (1, 2), (0, 3), (3, 1), (3, 4), (4, 2)]
    rnd = random.Random(9)
    parts = [svg_open(glow("#1C3324", "#0E1510", cx="20%")), f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    centre = [(x + 120, y + 72) for x, y in notes]
    for a, b in links:
        (x1, y1), (x2, y2) = centre[a], centre[b]
        parts.append(f'<path d="M{x1},{y1} C{x1 + 60},{y1} {x2 - 60},{y2} {x2},{y2}" fill="none" stroke="{green}" '
                     'stroke-opacity="0.7" stroke-width="5" stroke-dasharray="10 9"/>')
    for x, y in notes:
        parts.append(f'<rect x="{x}" y="{y}" width="240" height="144" rx="14" fill="{paper}"/>'
                     f'<rect x="{x + 22}" y="{y + 22}" width="{rnd.randint(90, 140)}" height="18" rx="6" fill="#1E3A27"/>')
        for i in range(3):
            parts.append(f'<rect x="{x + 22}" y="{y + 60 + i * 24}" width="{rnd.randint(100, 196)}" height="11" rx="5" '
                         'fill="#1E3A27" fill-opacity="0.25"/>')
    parts.append("</svg>")
    return Card(
        headline="19 of 20",
        subline="benchmark tasks passed over MCP",
        bg="#0E1510", ink=("#F1F6EF", "#C3D6C6"),
        art="".join(parts))


# ---------------------------------------------------------------- Skald

def skald():
    """An app window drawn from plain shapes, with one row picked out."""
    line, pick = "#3A2B33", "#FF8A8A"
    parts = [svg_open(glow("#3A1D26", "#160E12", cx="70%")), f'<rect width="{W}" height="{H}" fill="url(#glow)"/>',
             f'<rect x="64" y="330" width="1072" height="460" rx="22" fill="#1D1519" stroke="{line}" stroke-width="3"/>',
             f'<line x1="330" y1="330" x2="330" y2="{H}" stroke="{line}" stroke-width="3"/>']
    for i, w in enumerate((150, 118, 168, 132, 150)):
        y = 372 + i * 66
        parts.append(f'<rect x="96" y="{y}" width="36" height="36" rx="8" fill="{("#E07A5F", "#5B8DEF", "#D99A2B", "#33A391", "#8B7CF6")[i]}"/>'
                     f'<rect x="150" y="{y + 11}" width="{w - 10}" height="14" rx="7" fill="#EBDDE2" fill-opacity="{0.9 if i == 2 else 0.35}"/>')
    for i, (a, b) in enumerate((("#FFB169", "#D9485F"), ("#6FE3C1", "#1F7A8C"), ("#B79CFF", "#5B3FC4"))):
        x = 372 + i * 252
        parts.append(f'<defs><linearGradient id="c{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/>'
                     f'<stop offset="1" stop-color="{b}"/></linearGradient></defs>'
                     f'<rect x="{x}" y="372" width="224" height="224" rx="18" fill="url(#c{i})"/>'
                     f'<rect x="{x}" y="620" width="160" height="16" rx="8" fill="#EBDDE2" fill-opacity="0.75"/>'
                     f'<rect x="{x}" y="652" width="110" height="12" rx="6" fill="#EBDDE2" fill-opacity="0.35"/>')
    parts.append(f'<rect x="612" y="360" width="248" height="248" rx="26" fill="none" stroke="{pick}" stroke-width="6"/>'
                 '<path d="M770 520 l0 74 l20 -18 l14 32 l17 -8 l-14 -31 l27 -3 z" fill="#ffffff" stroke="#160E12" stroke-width="5" stroke-linejoin="round"/></svg>')
    return Card(
        headline="8 MB",
        subline="a whole music player, no browser inside",
        bg="#160E12", ink=("#FBF1F3", "#DDC3CB"),
        art="".join(parts))


# ---------------------------------------------------------------- Yazman

def yazman():
    """A sound wave over its three transcripts, two of which agree."""
    green = "#A9D66B"
    rnd = random.Random(4)
    parts = [svg_open(glow("#26331A", "#10150C", cx="30%")), f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    for i in range(54):
        x = 72 + i * 20
        h = 12 + 104 * abs(math.sin(i / 5.2)) * (0.45 + 0.55 * rnd.random())
        parts.append(f'<rect x="{x}" y="{406 - h / 2:.1f}" width="9" height="{h:.1f}" rx="4.5" fill="{green}"/>')
    words = (118, 186, 92, 148, 210)
    for row, agrees in enumerate((False, True, True)):
        y, x = 528 + row * 58, 136
        mark = (f'<path d="M76 {y + 13} l11 12 l22 -26" fill="none" stroke="{green}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
                if agrees else f'<circle cx="92" cy="{y + 12}" r="6" fill="#E9F0DF" fill-opacity="0.45"/>')
        parts.append(mark)
        for w in words if agrees else (118, 122, 230, 70, 160):
            parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="8" fill="#E9F0DF" fill-opacity="{0.9 if agrees else 0.28}"/>')
            x += w + 18
    parts.append("</svg>")
    return Card(
        headline="3,860 hours",
        subline="of Turkish speech with checked transcripts",
        bg="#10150C", ink=("#F5F9EE", "#CBD8B8"),
        art="".join(parts))


# ---------------------------------------------------------------- Fishometry

def fishometry():
    """A fish silhouette in a viewfinder, its detection box and a total-length line."""
    sea, cut = "#5FC7BD", "#FF8A65"
    x0, y0, L = 338, 515, 540  # snout position and drawn length

    def p(u, v):
        return f"{x0 + u * L:.1f},{y0 + v * L:.1f}"

    body = (f"M{p(0, 0)} C{p(0.08, -0.17)} {p(0.30, -0.27)} {p(0.48, -0.22)} "
            f"C{p(0.64, -0.17)} {p(0.74, -0.08)} {p(0.80, -0.045)} "
            f"L{p(0.97, -0.19)} C{p(0.94, -0.09)} {p(0.92, -0.03)} {p(0.905, 0)} "
            f"C{p(0.92, 0.03)} {p(0.94, 0.09)} {p(0.97, 0.19)} L{p(0.80, 0.045)} "
            f"C{p(0.70, 0.10)} {p(0.52, 0.19)} {p(0.36, 0.19)} C{p(0.18, 0.19)} {p(0.05, 0.10)} {p(0, 0)} Z")
    dorsal = f"M{p(0.28, -0.19)} L{p(0.40, -0.33)} L{p(0.60, -0.27)} L{p(0.64, -0.13)} Z"
    gill = f"M{p(0.20, -0.15)} C{p(0.25, -0.06)} {p(0.25, 0.06)} {p(0.20, 0.15)}"
    tail = x0 + 0.97 * L
    rule = y0 + 0.28 * L
    parts = [svg_open(glow("#12403F", "#0A1A1C", cx="35%", cy="75%"),
                      '<linearGradient id="skin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FB9B4"/>'
                      '<stop offset="1" stop-color="#D9E8E4"/></linearGradient>'),
             f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # Viewfinder corners: one photo.
    fx0, fy0, fx1, fy1 = 230, 325, 970, 698
    for cx, cy, dx, dy in ((fx0, fy0, 1, 1), (fx1, fy0, -1, 1), (fx0, fy1, 1, -1), (fx1, fy1, -1, -1)):
        parts.append(f'<path d="M{cx},{cy + 46 * dy} L{cx},{cy} L{cx + 46 * dx},{cy}" fill="none" stroke="#E9F4F2" '
                     'stroke-opacity="0.7" stroke-width="6"/>')
    parts.append(f'<path d="{dorsal}" fill="#7FA9A4"/><path d="{body}" fill="url(#skin)"/>'
                 f'<path d="{gill}" fill="none" stroke="#5E8C87" stroke-width="4" stroke-linecap="round"/>'
                 f'<circle cx="{x0 + 0.075 * L:.1f}" cy="{y0 - 0.04 * L:.1f}" r="10" fill="#0A1A1C"/>')
    # Detector box.
    bx0, by0, bx1, by1 = x0 - 14, y0 - 0.345 * L, tail + 12, y0 + 0.215 * L
    parts.append(f'<rect x="{bx0:.0f}" y="{by0:.0f}" width="{bx1 - bx0:.0f}" height="{by1 - by0:.0f}" rx="4" '
                 f'fill="none" stroke="{sea}" stroke-width="5"/>')
    # Total length: snout to tail tip.
    for x in (x0, tail):
        parts.append(f'<line x1="{x:.0f}" y1="{y0 - 0.18 * L:.0f}" x2="{x:.0f}" y2="{rule + 18:.0f}" stroke="{cut}" '
                     'stroke-width="2.5" stroke-dasharray="6 6"/>'
                     f'<line x1="{x:.0f}" y1="{rule - 16:.0f}" x2="{x:.0f}" y2="{rule + 16:.0f}" stroke="{cut}" stroke-width="5"/>')
    parts.append(f'<line x1="{x0}" y1="{rule:.0f}" x2="{tail:.0f}" y2="{rule:.0f}" stroke="{cut}" stroke-width="5"/>'
                 f'<circle cx="{x0}" cy="{y0}" r="8" fill="{cut}"/><circle cx="{tail:.0f}" cy="{y0 - 0.19 * L:.0f}" r="8" fill="{cut}"/>'
                 "</svg>")
    return Card(
        headline="5.53 cm",
        subline="mean length error from one photo",
        bg="#0A1A1C", ink=("#EDF7F6", "#B5D3D0"),
        art="".join(parts))


# ---------------------------------------------------------------- Electricity Forecasting

def electricity_forecasting():
    """A daily load shape repeated over days, a stand-in forecast and its day-ahead rival."""
    amber, plan = "#F5A524", "#E9DCCB"

    def bump(h, centre, width):
        d = (h - centre + 12) % 24 - 12  # wraps around midnight, so day after day joins up
        return math.exp(-(d / width) ** 2)

    def day(h):
        # Night trough, morning ramp, midday dip, evening peak: the shape, not data.
        return (0.55 + 0.25 * bump(h, 11, 3.2) + 0.32 * bump(h, 19.5, 2.6)
                - 0.10 * bump(h, 4.5, 2.4) - 0.05 * bump(h, 14, 1.2))

    def curve(base, amp, shift=0.0, wobble=0.0):
        pts = []
        for i in range(241):
            h = 6 + 30 * i / 240  # from 06:00, past the next morning's ramp
            pts.append((-20 + (W + 40) * i / 240, base - amp * day(h + shift) - wobble * math.sin(h * 1.3)))
        return pts

    parts = [svg_open(glow("#3A2614", "#17110C", cx="40%"), fade(amber, 0.35)),
             f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # A transmission tower on the ground line, behind the curves.
    tx, ty = 160, H
    tower = [(tx - 46, ty), (tx - 12, ty - 230), (tx + 12, ty - 230), (tx + 46, ty)]
    parts.append(f'<path d="{path(tower)}" fill="none" stroke="#C9B49B" stroke-opacity="0.5" stroke-width="4"/>')
    for y, half in ((ty - 200, 58), (ty - 150, 44)):
        parts.append(f'<line x1="{tx - half}" y1="{y}" x2="{tx + half}" y2="{y}" stroke="#C9B49B" stroke-opacity="0.5" stroke-width="4"/>')
    for y0, y1 in ((ty - 230, ty - 150), (ty - 150, ty - 60), (ty - 60, ty)):
        xa, xb = 46 - 34 * (ty - y0) / 230, 46 - 34 * (ty - y1) / 230
        parts.append(f'<path d="M{tx - xa:.0f},{y0} L{tx + xb:.0f},{y1} M{tx + xa:.0f},{y0} L{tx - xb:.0f},{y1}" '
                     'stroke="#C9B49B" stroke-opacity="0.35" stroke-width="2.5"/>')
    # Earlier days, fading behind; then today's stand-in forecast and its rival.
    for k in range(1, 5):
        ghost = curve(800 - k * 30, 480 - k * 26, wobble=6 * k)
        parts.append(f'<path d="{path(ghost)}" fill="none" stroke="{amber}" stroke-opacity="{0.34 - k * 0.06:.2f}" stroke-width="2.5"/>')
    main = curve(800, 480)
    rival = curve(800, 480, shift=0.6, wobble=8)
    parts.append(f'<path d="{path(main)} L{W + 20},{H} L-20,{H} Z" fill="url(#fill)"/>'
                 f'<path d="{path(rival)}" fill="none" stroke="{plan}" stroke-opacity="0.8" stroke-width="4" stroke-dasharray="12 10"/>'
                 f'<path d="{path(main)}" fill="none" stroke="{amber}" stroke-width="6" stroke-linejoin="round"/></svg>')
    return Card(
        headline="3.47% vs 3.13%",
        subline="error, zero-shot TimesFM vs the official plan",
        bg="#17110C", ink=("#FBF3EA", "#DCC6AE"),
        art="".join(parts))


# ---------------------------------------------------------------- Call Center Planning

def call_center_planning():
    """Callers queueing for a row of agents; the queue feeds the agent count."""
    caller, agent, idle = "#F28DB2", "#6FD3A0", "#5A3E4E"
    parts = [svg_open(glow("#3A1C2E", "#170D14", cx="25%")), f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # The queue: callers along a gentle S towards the agents.
    queue = []
    for i in range(11):
        t = i / 10
        queue.append((70 + 470 * t, 560 - 110 * t + 40 * math.sin(t * math.pi * 2)))
    parts.append(f'<path d="{path(queue)}" fill="none" stroke="{caller}" stroke-opacity="0.35" stroke-width="3" stroke-dasharray="6 8"/>')
    for i, (x, y) in enumerate(queue[:-1]):
        parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{13 + i * 1.2:.1f}" fill="{caller}" fill-opacity="{0.35 + i * 0.06:.2f}"/>')
    # Agents at their desks: head, shoulders and a headset; all but the first are on a call.
    seats = [(680 + 140 * c, 420 + 160 * r) for r in range(2) for c in range(4)]
    (hx, hy), (fx, fy) = queue[-1], seats[0]
    parts.append(f'<line x1="{hx + 36:.0f}" y1="{hy:.0f}" x2="{fx - 40}" y2="{fy + 6}" stroke="#FBF0F5" '
                 'stroke-opacity="0.75" stroke-width="3" stroke-dasharray="7 7"/>'
                 f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="22" fill="{caller}"/>'
                 f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="34" fill="none" stroke="{caller}" stroke-opacity="0.5" stroke-width="3"/>')
    for i, (x, y) in enumerate(seats):
        c, ear = (idle, 0.35) if i == 0 else (agent, 0.9)
        parts.append(f'<rect x="{x - 54}" y="{y + 46}" width="108" height="12" rx="6" fill="#4A2E3E"/>'
                     f'<circle cx="{x}" cy="{y - 6}" r="20" fill="{c}"/>'
                     f'<path d="M{x - 32},{y + 46} Q{x - 32},{y + 16} {x},{y + 16} Q{x + 32},{y + 16} {x + 32},{y + 46} Z" fill="{c}"/>'
                     f'<path d="M{x - 26},{y - 4} A26 26 0 0 1 {x + 26},{y - 4}" fill="none" stroke="#FBF0F5" '
                     f'stroke-opacity="{ear}" stroke-width="4"/>'
                     f'<path d="M{x + 25},{y + 2} Q{x + 22},{y + 14} {x + 8},{y + 14}" fill="none" stroke="#FBF0F5" '
                     f'stroke-opacity="{ear}" stroke-width="3"/>')
    parts.append("</svg>")
    return Card(
        headline="29–49%",
        subline="less handling-time error than copying last week",
        bg="#170D14", ink=("#FBF0F5", "#DDBFCD"),
        art="".join(parts))


CARDS = {
    "flexresolve": flexresolve,
    "floodguard": floodguard,
    "metatwin": metatwin,
    "muninn": muninn,
    "skald": skald,
    "yazman": yazman,
    "fishometry": fishometry,
    "electricity-forecasting": electricity_forecasting,
    "call-center-planning": call_center_planning,
}


def document(card):
    head, sub = card.ink
    return (f'<!doctype html><meta charset="utf-8"><style>{BASE_CSS}'
            f':root{{--bg:{card.bg};--ink:{head};--sub:{sub}}}</style>'
            f'<div class="art">{card.art}</div>'
            f'<div class="text"><h1>{card.headline}</h1><div class="sub">{card.subline}</div></div>')


def main(slugs):
    unknown = [s for s in slugs if s not in CARDS]
    if unknown:
        raise SystemExit(f"unknown card(s): {', '.join(unknown)}; known: {', '.join(CARDS)}")
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        source = pathlib.Path(tmp) / "card.html"
        for slug in slugs or CARDS:
            # A file:// page may load the local font files; set_content may not.
            source.write_text(document(CARDS[slug]()))
            page.goto(source.as_uri())
            page.evaluate("document.fonts.ready")
            if not page.evaluate("document.fonts.check(\"16px 'Instrument Sans'\")"):
                raise SystemExit(f"{slug}: Instrument Sans did not load")
            target = OUT / f"{slug}-card.png"
            page.screenshot(path=str(target))
            print(f"rendered {target.relative_to(ROOT)}")
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
