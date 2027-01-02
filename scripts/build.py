"""Build the profile SVGs. Edit PROJECTS or the hero text, then run:

    python3 scripts/build.py

Every image has a wide version and a "-m" version for phones.
"""
from html import escape
from pathlib import Path
from textwrap import wrap

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "'Segoe UI', 'Noto Sans', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
BG, PANEL, LINE = "#07090d", "#0c1016", "#232b36"
TEXT, MUTED, LIME = "#f2f6f8", "#a3afbc", "#c8ff4d"

PROJECTS = [
    ("resora", "Resora", "Team project, lead contributor",
     "Dormitory and senior resident management system for Telkom University. Source code is private.",
     "Next.js / TypeScript / Express / PostgreSQL"),
    ("koneksa", "KONEKSA", "Team project, lead contributor",
     "Collaboration platform connecting small businesses, industry partners, and local government in Bandung.",
     "Laravel / React / TypeScript / MySQL"),
    ("kamus-ui", "Kamus UI", "Co-built",
     "Bilingual UI/UX and frontend dictionary: describe what you saw, learn its name, and try it live.",
     "Next.js / TypeScript / MDX"),
    ("warehouse", "Logistics Data Warehouse", "Coursework",
     "Data warehouse and delivery KPI analysis of 65,752 supply chain orders.",
     "PostgreSQL / Pentaho / Python / Looker Studio"),
]

STYLE = """
.float{animation:float 5s ease-in-out infinite}
.flow{stroke-dasharray:5 9;animation:flow 1.6s linear infinite}
@keyframes float{50%{transform:translateY(-7px)}}
@keyframes flow{to{stroke-dashoffset:-14}}
@media (prefers-reduced-motion:reduce){.float,.flow{animation:none}}"""

# Face colours: top, left, right
GLASS = ("url(#holo)", "#141b26", "#1d2735")
DARK = ("#2b3747", "#10161f", "#18212d")
LIT = (LIME, "#6f9a1c", "#9bd02f")


def iso(x, y, z):
    return (x - y) * .866, (x + y) * .5 - z


def poly(points, fill, stroke="#4a5a6e"):
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in (iso(*p) for p in points))
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width=".8" stroke-linejoin="round"/>'


def box(x, y, z, w, d, h, faces=DARK):
    X, Y, Z = x + w, y + d, z + h
    return (poly([(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], faces[1])
            + poly([(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], faces[2])
            + poly([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], faces[0]))


def link(a, b):
    (x1, y1), (x2, y2) = iso(*a), iso(*b)
    return (f'<path class="flow" d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" '
            f'stroke="{LIME}" stroke-width="1.6" fill="none"/>')


def glyph(slug):
    """One isometric object per project, centred near 0,0."""
    if slug == "resora":  # building floors, one room block lit
        return "".join(box(-22, -22, z, 44, 44, 11, LIT if z == 2 else GLASS if z == 34 else DARK)
                       for z in (-30, -14, 2, 18, 34))
    if slug == "koneksa":  # three parties joined by links
        a, b, c = (-32, -32, 0), (44, -8, 0), (-8, 44, 0)
        cubes = "".join(box(x - 12, y - 12, -12, 24, 24, 24, f)
                        for (x, y, _), f in ((a, GLASS), (b, GLASS), (c, LIT)))
        return link(a, b) + link(b, c) + link(a, c) + cubes
    if slug == "kamus-ui":  # stacked interface layers
        return (box(-28, -28, -26, 56, 56, 3) + box(-28, -28, -6, 56, 56, 3, GLASS)
                + '<g class="float">' + box(-28, -28, 16, 56, 56, 3)
                + box(-20, -20, 19, 40, 10, 3, LIT) + box(-20, -2, 19, 18, 22, 3, GLASS)
                + box(4, -2, 19, 16, 22, 3, GLASS) + "</g>")
    # data blocks as bars
    return "".join(box(x, y, -24, 18, 18, h, f) for x, y, h, f in (
        (-30, -30, 58, GLASS), (-8, -30, 40, DARK), (14, -30, 24, DARK),
        (-30, -8, 36, DARK), (-8, -8, 46, LIT), (14, -8, 16, DARK),
        (-30, 14, 20, DARK), (-8, 14, 12, DARK), (14, 14, 28, GLASS)))


def hero_object():
    """A block lattice with one lit block lifting out and linked chain blocks."""
    s, g = 34, 39
    o = [link((0, 0, 0), (170, 0, 0)), link((0, 0, 0), (0, 150, 0)), link((0, 0, 0), (-150, 0, 0))]
    o.append(box(-166, -13, -13, 26, 26, 26, GLASS))
    for z in range(3):
        for x in range(3):
            for y in range(3):
                if z == 2 and (x, y) in ((2, 2), (1, 2)):
                    continue
                face = GLASS if z == 2 or (x + y + z) % 4 == 0 else DARK
                o.append(box(x * g - 56, y * g - 56, z * g - 56, s, s, s, face))
    o.append(f'<g class="float">{box(2 * g - 56, 2 * g - 56, 2 * g - 32, s, s, s, LIT)}</g>')
    o.append(box(140, -13, -13, 26, 26, 26) + box(-13, 126, -13, 26, 26, 26, GLASS))
    return "".join(o)


def text(x, y, s, size, color=TEXT, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def frame(w, h, cut=18):
    return f"M.5 .5H{w - cut}L{w - .5} {cut}V{h - .5}H{cut}L.5 {h - cut}Z"


def svg(w, h, title, body, bg=PANEL):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}" role="img">
<title>{escape(title)}</title><style>{STYLE}</style>
<defs><linearGradient id="holo" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#8ff0e4"/><stop offset=".5" stop-color="#8fb4ff"/><stop offset="1" stop-color="#f3b6d6"/></linearGradient>
<clipPath id="c"><path d="{frame(w, h)}"/></clipPath></defs>
<path d="{frame(w, h)}" fill="{bg}"/>{body}
<path d="{frame(w, h)}" fill="none" stroke="{LINE}"/></svg>
'''


def floor(w, h, cx, cy, r):
    """Isometric grid that fades out around the object."""
    lines = []
    for i in range(-9, 10):
        for a, b in (((i * 40, -360, 0), (i * 40, 360, 0)), ((-360, i * 40, 0), (360, i * 40, 0))):
            (x1, y1), (x2, y2) = iso(*a), iso(*b)
            lines.append(f"M{x1 + cx:.0f} {y1 + cy:.0f}L{x2 + cx:.0f} {y2 + cy:.0f}")
    return (f'<radialGradient id="f" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}">'
            f'<stop stop-color="#3a4858"/><stop offset="1" stop-color="#3a4858" stop-opacity="0"/></radialGradient>'
            f'<path clip-path="url(#c)" d="{"".join(lines)}" stroke="url(#f)" fill="none"/>')


def hero(mobile):
    title = "Nabil Fikry Khaidar, UI/UX Designer and Software Engineer"
    if mobile:
        w, h = 360, 400
        body = (floor(w, h, 180, 150, 230)
                + f'<g transform="translate(180 138) scale(.88)">{hero_object()}</g>'
                + text(24, 318, "Nabil Fikry Khaidar", 30, weight=700)
                + text(24, 346, "UI/UX Designer & Software Engineer", 16, LIME, 600)
                + text(24, 372, "Information Systems student, Indonesia", 14.5, MUTED))
    else:
        w, h = 846, 310
        body = (floor(w, h, 650, 175, 340)
                + f'<g transform="translate(650 158)">{hero_object()}</g>'
                + text(40, 146, "Nabil Fikry Khaidar", 42, weight=700)
                + text(40, 182, "UI/UX Designer & Software Engineer", 20, LIME, 600)
                + text(40, 212, "Information Systems student, Indonesia", 17, MUTED))
    return svg(w, h, title, body, BG)


def card(slug, name, role, desc, stack, mobile):
    if mobile:
        w, x, lines = 360, 24, wrap(desc, 42)
        h = 146 + 21 * len(lines)
        o = [f'<g transform="translate(62 58) scale(.66)">{glyph(slug)}</g>',
             text(112, 54, name, 16.5 if len(name) > 15 else 22, weight=700), text(112, 77, role, 14, MUTED)]
        o += [text(x, 122 + i * 21, l, 15, "#d3dbe3") for i, l in enumerate(lines)]
        o.append(text(x, h - 20, stack, 13.5, LIME))
    else:
        w, h, x, lines = 846, 156, 168, wrap(desc, 74)
        y = 42 if len(lines) > 1 else 52
        o = [f'<g transform="translate(84 80)">{glyph(slug)}</g>',
             text(x, y, name, 24, weight=700), text(w - 36, y, role, 15, MUTED, anchor="end")]
        o += [text(x, y + 30 + i * 23, l, 17, "#d3dbe3") for i, l in enumerate(lines)]
        o.append(text(x, y + 36 + len(lines) * 23, stack, 15, LIME))
    return svg(w, h, f"{name}: {desc}", "".join(o))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for suffix, mobile in (("", False), ("-m", True)):
        (OUT / f"hero{suffix}.svg").write_text(hero(mobile), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"{p[0]}{suffix}.svg").write_text(card(*p, mobile), encoding="utf-8")
