"""Render the project card covers (1200x900 PNG, one per project).

Writes static/images/projects/<slug>-card.png for every project, or only for the
slugs given as arguments:

    nix run .#project-cards                       # all cards
    nix run .#project-cards -- floodguard muninn  # just these

Every card shares one layout: a dark background in the project's own tone, a mono
eyebrow, a Source Serif headline (a real result from the case study), an Inter
subline and an abstract motif in the lower half. The motifs are illustrations:
nothing in them is client imagery, and no chart-like shape carries axes or values.
The project grid crops covers to 5:3 from the top, so each motif keeps its key
shapes above y = 720. Run from the repository root.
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
W, H = 1200, 900


@dataclass
class Card:
    eyebrow: str
    headline: str
    subline: str
    bg: str  # page colour behind the art
    ink: tuple  # (headline, eyebrow, subline)
    art: str  # full-bleed SVG
    overlay: str = ""  # HTML laid over the art
    css: str = ""


def face(family, stem, weight):
    return "".join(
        f'@font-face{{font-family:"{family}";font-weight:{weight};'
        f'src:url("{(FONTS / stem.format(subset)).as_uri()}") format("woff2");{rng}}}'
        for subset, rng in (("latin", ""), ("latin-ext", "unicode-range:U+0100-024F,U+1E00-1EFF;"))
    )


BASE_CSS = (
    face("Source Serif 4", "source-serif-4-{}-opsz-normal.woff2", "200 900")
    + face("Inter", "inter-{}-opsz-normal.woff2", "100 900")
    + face("JetBrains Mono", "jetbrains-mono-{}-wght-normal.woff2", "100 800")
    + f"""
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:var(--bg)}}
.art{{position:absolute;inset:0}}
.text{{position:absolute;left:72px;top:68px;color:var(--ink)}}
.eyebrow{{font:500 28px/1 "JetBrains Mono",monospace;color:var(--eyebrow);letter-spacing:.01em}}
h1{{margin:26px 0 0;font:600 128px/1 "Source Serif 4",serif;letter-spacing:-0.02em}}
.sub{{margin-top:22px;font:400 32px/1.3 "Inter",sans-serif;color:var(--sub)}}
.panel{{position:absolute;right:56px;width:340px;padding:22px 26px;border-radius:20px;background:#FFFFFF;
  box-shadow:0 30px 60px -20px rgb(0 0 0 / .6);font-family:"Inter",sans-serif;color:#1F2B34}}
.panel .head{{font:500 18px/1 "JetBrains Mono",monospace;color:#6B7A84}}
.panel .row{{display:flex;align-items:center;gap:12px;margin-top:16px;font:600 22px/1 "Inter",sans-serif}}
.panel .row span{{margin-left:auto;padding:7px 12px;border-radius:10px;font:700 17px/1 "Inter",sans-serif;color:#fff}}
.ok{{background:#1F9D55}}
.flag{{background:#C2410C}}
.plain{{background:#5B6470}}
.tag{{font:600 17px "JetBrains Mono",monospace}}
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


def tag(x, y, colour, label, ink):
    """A detector-style label chip whose bottom-left corner sits at (x, y)."""
    w = 15 + 10.2 * len(label)
    return (f'<rect x="{x}" y="{y - 25}" width="{w:.0f}" height="25" rx="4" fill="{colour}"/>'
            f'<text x="{x + 7.5}" y="{y - 7}" class="tag" fill="{ink}">{label}</text>')


# ---------------------------------------------------------------- FlexResolve

def flexresolve():
    """Past tickets as coloured clusters, a new ticket landing among them, the cited draft."""
    clusters = [
        ((150, 560), "#E07A5F"), ((330, 470), "#5B8DEF"), ((520, 560), "#D99A2B"),
        ((190, 760), "#8B7CF6"), ((420, 790), "#33A391"), ((640, 760), "#D46A93"),
        ((1080, 820), "#7AAA43"),
    ]
    ticket = (265, 720)  # lands in the violet cluster
    rnd = random.Random(7)
    pts = []
    for (cx, cy), colour in clusters:
        for _ in range(16):
            x = cx + (rnd.random() + rnd.random() + rnd.random() - 1.5) * 110
            y = cy + (rnd.random() + rnd.random() + rnd.random() - 1.5) * 80
            pts.append((x, y, colour))
    near = sorted((p for p in pts if p[2] == "#8B7CF6"), key=lambda p: math.dist(p[:2], ticket))[:5]
    parts = [svg_open(glow("#2A2550", "#14131B")), f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    parts += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{c}" fill-opacity="0.88"/>' for x, y, c in pts]
    parts += [f'<line x1="{ticket[0]}" y1="{ticket[1]}" x2="{x:.1f}" y2="{y:.1f}" stroke="#ffffff" '
              'stroke-opacity="0.7" stroke-width="3" stroke-dasharray="6 6"/>' for x, y, _ in near]
    tx, ty = ticket
    parts.append(f'<circle cx="{tx}" cy="{ty}" r="40" fill="#8B7CF6" fill-opacity="0.25" stroke="#B4AAFF" stroke-width="4"/>'
                 f'<circle cx="{tx}" cy="{ty}" r="18" fill="#ffffff"/></svg>')
    return Card(
        eyebrow="FlexResolve · 84 municipalities",
        headline="24% → 7%",
        subline="tickets re-routed after their first assignment",
        bg="#14131B", ink=("#F4F2FF", "#A9A3D6", "#C9C5E6"),
        art="".join(parts),
        overlay="""<div class="draft">
  <div class="head"><i></i>Cited draft<span>~5 s</span></div>
  <div class="line"><div class="bar" style="width:300px"></div><div class="cite">1</div><div class="cite">2</div></div>
  <div class="line"><div class="bar" style="width:350px"></div><div class="cite">1</div></div>
  <div class="line"><div class="bar" style="width:250px"></div><div class="cite">3</div></div>
  <div class="ok-btn">✓ Expert approves</div>
</div>""",
        css="""
.draft{position:absolute;right:64px;top:420px;width:470px;padding:30px 32px;border-radius:24px;
  background:#FFFFFF;box-shadow:0 30px 60px -20px rgb(0 0 0 / .6);font-family:"Inter",sans-serif}
.draft .head{display:flex;align-items:center;gap:14px;font:700 26px/1 "Inter",sans-serif;color:#1C1B29}
.draft .head i{width:14px;height:14px;border-radius:50%;background:#1F9D55}
.draft .head span{margin-left:auto;font:500 22px/1 "JetBrains Mono",monospace;color:#7C7A93}
.draft .line{display:flex;align-items:center;gap:10px;margin-top:22px}
.draft .bar{height:16px;border-radius:8px;background:#E6E4F0}
.draft .cite{display:grid;place-items:center;width:34px;height:34px;border-radius:9px;background:#ECEAFE;
  color:#4F46E5;font:700 20px/1 "Inter",sans-serif}
.ok-btn{display:inline-flex;align-items:center;gap:10px;margin-top:28px;padding:14px 22px;border-radius:14px;
  background:#1F9D55;color:#fff;font:700 24px/1 "Inter",sans-serif}
""")


# ---------------------------------------------------------------- MetaTwin

def metatwin():
    """An illustrative street: LiDAR rings, detected damage, markings and shop signs."""
    horizon, sensor = 610, (600, 1010)  # the mapping vehicle sits just below the frame
    damage, marking, sign, points = "#F2994A", "#56CCF2", "#BB86FC", "#6FE3C1"

    def box(x, y, w, h, colour, label):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{colour}" fill-opacity="0.12" '
                f'stroke="{colour}" stroke-width="3"/>' + tag(x - 1.5, y - 2, colour, label, "#0F161C"))

    rnd = random.Random(11)
    facades, x = [], -20
    while x < W:
        w = rnd.randint(95, 175)
        facades.append((x, w, rnd.randint(120, 240), rnd.choice(["#24323D", "#2A3A46", "#1F2B34", "#2E3F4B"])))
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
    parts.append('<path d="M772 858 l0 -62 l-22 0 l36 -40 l36 40 l-22 0 l0 62 z" fill="#E8E4D8"/>')
    crack = [(330, 846), (352, 828), (371, 836), (392, 812), (418, 820), (441, 798), (463, 806)]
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
                     f'style="font:700 19px Inter,sans-serif;fill:#1F2B34;letter-spacing:.06em">{text}</text>')
        parts.append(box(sx - 6, sy - 6, sw + 12, 42, sign, "shop sign"))
    parts.append(box(318, 786, 160, 74, damage, "crack") + box(738, 744, 96, 124, marking, "road marking") + "</svg>")
    return Card(
        eyebrow="MetaTwin · Samsun pilot",
        headline="Street to registry",
        subline="360° imagery and LiDAR turned into a city's asset inventory",
        bg="#0F161C", ink=("#EEF3F5", "#8FB3C2", "#B9CBD3"),
        art="".join(parts),
        overlay="""<div class="panel" style="top:340px;width:290px">
  <div class="head">OCR → registry</div>
  <div class="row">ECZANE<span class="ok">registered</span></div>
  <div class="row">KUAFÖR<span class="flag">no record</span></div>
</div>""")


# ---------------------------------------------------------------- FloodGuard

def floodguard():
    """Rain over a basin, a flood wave passing a high-flow line, and a staff gauge."""
    water, line, cut = "#4FB3E8", "#9AD8FF", "#F2994A"
    rnd = random.Random(3)

    def discharge(x):
        # Base flow with a sharp rise and a long recession: a hydrograph's shape, not data.
        t = (x - 470) / 90
        rise = math.exp(-t * t) if t < 0 else math.exp(-t / 2.6)
        return 820 - 330 * rise - 14 * math.sin(x / 75)

    xs = range(-10, W + 11, 6)
    flow = [(x, discharge(x)) for x in xs]
    late = [(x, discharge(x - 22) + 10) for x in xs]  # a second wave, slightly behind
    parts = [svg_open(glow("#123447", "#0B1620", cy="85%"), fade(water, 0.45)),
             f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # Rain streaks over the upper basin.
    for _ in range(70):
        x, y = rnd.uniform(240, 760), rnd.uniform(372, 470)
        parts.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x - 7:.0f}" y2="{y + 22:.0f}" stroke="{line}" '
                     f'stroke-opacity="{rnd.uniform(0.25, 0.6):.2f}" stroke-width="2.5" stroke-linecap="round"/>')
    parts.append(f'<path d="{path(flow)} L{W + 10},{H} L-10,{H} Z" fill="url(#fill)"/>')
    # River ripples under the wave.
    for i, y in enumerate((812, 846, 880)):
        ripple = [(x, y + 6 * math.sin(x / 38 + i * 1.7)) for x in xs]
        parts.append(f'<path d="{path(ripple)}" fill="none" stroke="{line}" stroke-opacity="{0.28 - i * 0.06:.2f}" stroke-width="3"/>')
    parts.append(f'<path d="{path(late)}" fill="none" stroke="{line}" stroke-opacity="0.55" stroke-width="4" stroke-dasharray="10 9"/>')
    parts.append(f'<path d="{path(flow)}" fill="none" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>')
    # The high-flow line the wave crosses.
    parts.append(f'<line x1="0" y1="600" x2="{W}" y2="600" stroke="{cut}" stroke-width="3" stroke-dasharray="14 10"/>'
                 + tag(1010, 632, cut, "high flow", "#0B1620"))
    # A staff gauge standing in the river at its current level, E-pattern marks with no numbers.
    gx, top, bottom = 120, 470, 890
    level = round(discharge(gx + 28))
    parts.append(f'<rect x="{gx}" y="{top}" width="56" height="{bottom - top}" rx="4" fill="#E8EEF2"/>')
    for i, y in enumerate(range(top + 14, bottom - 10, 14)):
        w = 34 if i % 5 == 0 else 20
        parts.append(f'<rect x="{gx + 8}" y="{y}" width="{w}" height="7" fill="#1B2A36"/>')
    parts.append(f'<rect x="{gx}" y="{level}" width="56" height="{bottom - level}" fill="{water}" fill-opacity="0.55"/>'
                 f'<line x1="{gx - 30}" y1="{level}" x2="{gx + 86}" y2="{level}" stroke="{line}" stroke-width="4" '
                 'stroke-linecap="round"/></svg>')
    return Card(
        eyebrow="FloodGuard · Via-Su",
        headline="3 warning systems",
        subline="AI river-discharge forecasts in national and city flood warning",
        bg="#0B1620", ink=("#EEF6F9", "#8CB8CC", "#B8D0DB"),
        art="".join(parts),
        overlay="""<div class="panel" style="top:392px">
  <div class="head">forecasts live in</div>
  <div class="row">TATUS<span class="plain">national</span></div>
  <div class="row">İTEUS<span class="plain">Istanbul</span></div>
  <div class="row">Kocaeli İSU<span class="plain">Kocaeli</span></div>
</div>""")


# ---------------------------------------------------------------- Muninn

def muninn():
    """A vault of linked Markdown notes and the terminal that edits them."""
    green, paper = "#7FD69A", "#E9EFE6"
    notes = [  # (x, y, title), illustrative file names
        (80, 410, "inbox.md"), (300, 452, "AGENTS.md"), (110, 606, "projects.md"),
        (330, 650, "reading.md"), (90, 800, "journal.md"), (330, 830, "ideas.md"),
    ]
    links = [(0, 1), (0, 2), (1, 3), (2, 3), (2, 4), (3, 5), (4, 5)]
    rnd = random.Random(9)
    parts = [svg_open(glow("#1C3324", "#0E1510", cx="20%")), f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    centre = [(x + 90, y + 55) for x, y, _ in notes]
    for a, b in links:
        (x1, y1), (x2, y2) = centre[a], centre[b]
        parts.append(f'<path d="M{x1},{y1} C{x1 + 60},{y1} {x2 - 60},{y2} {x2},{y2}" fill="none" stroke="{green}" '
                     'stroke-opacity="0.5" stroke-width="3" stroke-dasharray="7 7"/>')
    for x, y, title in notes:
        parts.append(f'<rect x="{x}" y="{y}" width="180" height="110" rx="10" fill="{paper}"/>'
                     f'<text x="{x + 16}" y="{y + 30}" style="font:700 17px \'JetBrains Mono\',monospace;fill:#1E3A27">'
                     f'# {title}</text>')
        for i in range(3):
            parts.append(f'<rect x="{x + 16}" y="{y + 48 + i * 18}" width="{rnd.randint(70, 148)}" height="8" rx="4" '
                         'fill="#1E3A27" fill-opacity="0.22"/>')
    parts.append("</svg>")
    return Card(
        eyebrow="Muninn · Rust agent",
        headline="19 of 20",
        subline="benchmark tasks passed through a coding agent over MCP",
        bg="#0E1510", ink=("#F1F6EF", "#9CC7A6", "#C3D6C6"),
        art="".join(parts),
        overlay="""<div class="term">
  <div class="bar"><i></i><i></i><i></i><span>muninn — vault</span></div>
  <pre><b>›</b> file today's call notes under projects
<u>●</u> search  "call notes"
<u>●</u> read    projects.md
<u>●</u> edit    projects.md
<ins>+ ## Call notes</ins>
<ins>+ - follow up on the draft</ins>
<del>- - [ ] draft pending</del>

<em>Apply this change?</em>  <kbd>y</kbd> yes  <kbd>n</kbd> no</pre>
</div>""",
        css="""
.term{position:absolute;right:56px;top:392px;width:620px;border-radius:20px;overflow:hidden;background:#0A0F0B;
  border:2px solid #2C4434;box-shadow:0 30px 60px -20px rgb(0 0 0 / .7)}
.term .bar{display:flex;align-items:center;gap:9px;padding:14px 18px;background:#17221A;
  font:500 17px/1 "JetBrains Mono",monospace;color:#8FA898}
.term .bar i{width:13px;height:13px;border-radius:50%;background:#3A5243}
.term .bar span{margin-left:12px}
.term pre{margin:0;padding:20px 24px 24px;font:400 21px/1.55 "JetBrains Mono",monospace;color:#D5E3D8}
.term b{color:#7FD69A}
.term u{text-decoration:none;color:#E6B450}
.term ins{text-decoration:none;color:#7FD69A}
.term del{text-decoration:none;color:#F08A7A}
.term em{font-style:normal;color:#F1F6EF;font-weight:700}
.term kbd{padding:1px 8px;border-radius:6px;background:#2C4434;color:#F1F6EF;font:inherit}
""")


# ---------------------------------------------------------------- Fishometry

def fishometry():
    """A fish silhouette in a viewfinder, its detection box and a total-length line."""
    sea, cut = "#5FC7BD", "#FF8A65"
    x0, y0, L = 120, 540, 500  # snout position and drawn length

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
    rule = y0 + 0.30 * L
    parts = [svg_open(glow("#12403F", "#0A1A1C", cx="35%", cy="75%"),
                      '<linearGradient id="skin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FB9B4"/>'
                      '<stop offset="1" stop-color="#D9E8E4"/></linearGradient>'),
             f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # Viewfinder corners: one photo.
    fx0, fy0, fx1, fy1 = 64, 350, 676, 748
    for cx, cy, dx, dy in ((fx0, fy0, 1, 1), (fx1, fy0, -1, 1), (fx0, fy1, 1, -1), (fx1, fy1, -1, -1)):
        parts.append(f'<path d="M{cx},{cy + 46 * dy} L{cx},{cy} L{cx + 46 * dx},{cy}" fill="none" stroke="#E9F4F2" '
                     'stroke-opacity="0.7" stroke-width="4"/>')
    parts.append(f'<path d="{dorsal}" fill="#7FA9A4"/><path d="{body}" fill="url(#skin)"/>'
                 f'<path d="{gill}" fill="none" stroke="#5E8C87" stroke-width="4" stroke-linecap="round"/>'
                 f'<circle cx="{x0 + 0.075 * L:.1f}" cy="{y0 - 0.04 * L:.1f}" r="10" fill="#0A1A1C"/>')
    # Detector box and its label.
    bx0, by0, bx1, by1 = x0 - 14, y0 - 0.345 * L, tail + 12, y0 + 0.215 * L
    parts.append(f'<rect x="{bx0:.0f}" y="{by0:.0f}" width="{bx1 - bx0:.0f}" height="{by1 - by0:.0f}" rx="4" '
                 f'fill="none" stroke="{sea}" stroke-width="3"/>' + tag(bx0 - 1.5, by0 - 2, sea, "fish", "#0A1A1C"))
    # Total length: snout to tail tip.
    for x in (x0, tail):
        parts.append(f'<line x1="{x:.0f}" y1="{y0 - 0.18 * L:.0f}" x2="{x:.0f}" y2="{rule + 18:.0f}" stroke="{cut}" '
                     'stroke-width="2.5" stroke-dasharray="6 6"/>'
                     f'<line x1="{x:.0f}" y1="{rule - 16:.0f}" x2="{x:.0f}" y2="{rule + 16:.0f}" stroke="{cut}" stroke-width="5"/>')
    mid = (x0 + tail) / 2
    parts.append(f'<line x1="{x0}" y1="{rule:.0f}" x2="{tail:.0f}" y2="{rule:.0f}" stroke="{cut}" stroke-width="5"/>'
                 f'<rect x="{mid - 96:.0f}" y="{rule - 20:.0f}" width="192" height="40" rx="8" fill="#0A1A1C"/>'
                 f'<text x="{mid:.0f}" y="{rule + 7:.0f}" text-anchor="middle" '
                 f'style="font:600 21px \'JetBrains Mono\',monospace;fill:{cut}">total length</text>'
                 f'<circle cx="{x0}" cy="{y0}" r="8" fill="{cut}"/><circle cx="{tail:.0f}" cy="{y0 - 0.19 * L:.0f}" r="8" fill="{cut}"/>'
                 "</svg>")
    return Card(
        eyebrow="Fishometry · MSc thesis",
        headline="5.53 cm",
        subline="mean error from one photo, 36.9% below guessing the species mean",
        bg="#0A1A1C", ink=("#EDF7F6", "#86C2BC", "#B5D3D0"),
        art="".join(parts),
        overlay="""<div class="panel" style="top:430px;width:300px">
  <div class="head">one photo in</div>
  <div class="row">species<span class="ok">given</span></div>
  <div class="row">depth sensor<span class="plain">none</span></div>
  <div class="row">calibration<span class="plain">none</span></div>
</div>""")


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
            h = 6 + 30 * i / 240  # from 06:00, so the night trough sits under the panel
            pts.append((-20 + (W + 40) * i / 240, base - amp * day(h + shift) - wobble * math.sin(h * 1.3)))
        return pts

    parts = [svg_open(glow("#3A2614", "#17110C", cx="40%"), fade(amber, 0.35)),
             f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # A transmission tower on the ground line, behind the curves.
    tx, ty = 160, 900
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
        ghost = curve(860 - k * 30, 410 - k * 26, wobble=6 * k)
        parts.append(f'<path d="{path(ghost)}" fill="none" stroke="{amber}" stroke-opacity="{0.34 - k * 0.06:.2f}" stroke-width="2.5"/>')
    main = curve(860, 410)
    rival = curve(860, 410, shift=0.6, wobble=8)
    parts.append(f'<path d="{path(main)} L{W + 20},{H} L-20,{H} Z" fill="url(#fill)"/>'
                 f'<path d="{path(rival)}" fill="none" stroke="{plan}" stroke-opacity="0.8" stroke-width="4" stroke-dasharray="12 10"/>'
                 f'<path d="{path(main)}" fill="none" stroke="{amber}" stroke-width="6" stroke-linejoin="round"/></svg>')
    return Card(
        eyebrow="Electricity Forecasting · Turkish grid",
        headline="3.47% vs 3.13%",
        subline="zero-shot TimesFM vs the EPİAŞ day-ahead plan, MAPE over 1,824 h",
        bg="#17110C", ink=("#FBF3EA", "#D6A877", "#DCC6AE"),
        art="".join(parts),
        overlay="""<div class="panel" style="top:392px">
  <div class="head">hourly demand, a day ahead</div>
  <div class="row"><i class="swatch"></i>TimesFM 2.5<span class="plain">zero-shot</span></div>
  <div class="row"><i class="swatch dash"></i>EPİAŞ plan<span class="plain">day-ahead</span></div>
</div>""",
        css="""
.swatch{width:26px;height:6px;border-radius:3px;background:#F5A524}
.swatch.dash{background:repeating-linear-gradient(90deg,#8A7966 0 8px,transparent 8px 13px)}
""")


# ---------------------------------------------------------------- Call Center Planning

def call_center_planning():
    """Callers queueing for a row of agents; the queue feeds the agent count."""
    caller, agent, idle = "#F28DB2", "#6FD3A0", "#5A3E4E"
    parts = [svg_open(glow("#3A1C2E", "#170D14", cx="25%")), f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']
    # The queue: callers along a gentle S towards the agents.
    queue = []
    for i in range(11):
        t = i / 10
        queue.append((70 + 470 * t, 720 - 60 * t + 30 * math.sin(t * math.pi * 2)))
    parts.append(f'<path d="{path(queue)}" fill="none" stroke="{caller}" stroke-opacity="0.35" stroke-width="3" stroke-dasharray="6 8"/>')
    for i, (x, y) in enumerate(queue[:-1]):
        parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{13 + i * 1.2:.1f}" fill="{caller}" fill-opacity="{0.35 + i * 0.06:.2f}"/>')
    # Agents at their desks: head, shoulders and a headset; all but the first are on a call.
    seats = [(660 + 130 * c, 660 + 150 * r) for r in range(2) for c in range(4)]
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
        eyebrow="Call Center Planning · ikas",
        headline="29–49%",
        subline="lower handling-time error than copying last week",
        bg="#170D14", ink=("#FBF0F5", "#D49AB8", "#DDBFCD"),
        art="".join(parts),
        overlay="""<div class="panel" style="top:392px;width:300px">
  <div class="head">Erlang C, per hour</div>
  <div class="row">calls<span class="plain">forecast</span></div>
  <div class="row">handling time<span class="plain">forecast</span></div>
  <div class="row">agents<span class="ok">sized</span></div>
</div>""")


CARDS = {
    "flexresolve": flexresolve,
    "floodguard": floodguard,
    "metatwin": metatwin,
    "muninn": muninn,
    "fishometry": fishometry,
    "electricity-forecasting": electricity_forecasting,
    "call-center-planning": call_center_planning,
}


def document(card):
    head, eyebrow, sub = card.ink
    return (f'<!doctype html><meta charset="utf-8"><style>{BASE_CSS}{card.css}'
            f':root{{--bg:{card.bg};--ink:{head};--eyebrow:{eyebrow};--sub:{sub}}}</style>'
            f'<div class="art">{card.art}</div>'
            f'<div class="text"><div class="eyebrow">{card.eyebrow}</div><h1>{card.headline}</h1>'
            f'<div class="sub">{card.subline}</div></div>{card.overlay}')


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
            missing = page.evaluate(
                "['Source Serif 4', 'Inter', 'JetBrains Mono']"
                ".filter(f => !document.fonts.check(`16px '${f}'`))")
            if missing:
                raise SystemExit(f"{slug}: fonts did not load: {missing}")
            target = OUT / f"{slug}-card.png"
            page.screenshot(path=str(target))
            print(f"rendered {target.relative_to(ROOT)}")
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
