"""Ira, a white Turkish Angora, drawn by hand as SVG paths.

Every pose is drawn around its own origin: x=0 is her centre line and y=0 is the
surface she is sitting on, with negative y going up.
"""

import math

LINE = "#5a4a52"
FUR = "#fffdfa"
SHADE = "#e6dfe8"
PINK = "#f0b3ad"
NOSE = "#e08f8c"

DEFS = """
<radialGradient id="iris" cx=".5" cy=".62" r=".62">
  <stop offset="0" stop-color="#ffd764"/><stop offset=".55" stop-color="#f2a531"/><stop offset="1" stop-color="#b9611a"/>
</radialGradient>
<clipPath id="eyeL"><path d="M-50,-6 C-48,-24 -21,-34 -10,-1 C-13,16 -42,18 -50,-6Z"/></clipPath>
<clipPath id="eyeR"><path d="M50,-6 C48,-24 21,-34 10,-1 C13,16 42,18 50,-6Z"/></clipPath>
"""


def _mirror(markup):
    return f'{markup}<g transform="scale(-1,1)">{markup}</g>'


EAR = f"""
<path d="M-62,-24 C-68,-52 -68,-78 -61,-101 C-42,-91 -22,-74 -8,-54Z" fill="{FUR}" class="ln"/>
<path d="M-55,-40 C-59,-58 -59,-73 -56,-86 C-43,-77 -32,-67 -23,-55Z" fill="{PINK}"/>
<path d="M-57,-30 C-57,-48 -54,-58 -49,-68 C-48,-59 -46,-55 -43,-50 C-41,-57 -38,-61 -34,-64 C-34,-55 -30,-51 -20,-46Z" fill="{FUR}"/>
"""

# One continuous outline: crown, cheek tufts, then the narrow Angora muzzle.
SKULL = (
    "M0,-62 C-32,-63 -58,-48 -64,-20 C-67,-7 -67,3 -64,12 C-66,16 -69,19 -73,21 "
    "C-67,24 -62,24 -58,24 C-59,28 -61,31 -64,34 C-56,35 -49,34 -43,31 "
    "C-32,42 -16,48 0,48 C16,48 32,42 43,31 C49,34 56,35 64,34 "
    "C61,31 59,28 58,24 C62,24 67,24 73,21 C69,19 66,16 64,12 "
    "C67,3 67,-7 64,-20 C58,-48 32,-63 0,-62Z"
)


def plume(spine, width, locks=5, shade_side=1):
    """An Angora tail: overlapping locks of fur feathered along a cubic spine.

    spine is four (x, y) points running from rump to tip; width is the half-width
    at the fullest part, about two thirds of the way along.
    """
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = spine

    def at(t, off):
        u = 1 - t
        x = u**3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3
        y = u**3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3
        dx = 3 * u * u * (x1 - x0) + 6 * u * t * (x2 - x1) + 3 * t * t * (x3 - x2)
        dy = 3 * u * u * (y1 - y0) + 6 * u * t * (y2 - y1) + 3 * t * t * (y3 - y2)
        size = math.hypot(dx, dy) or 1
        half = width * (0.42 + 0.58 * math.sin(math.pi * min(t / 0.68, 1) / 2) ** 2)
        if t > 0.68:
            half *= math.cos((t - 0.68) / 0.32 * math.pi / 2) ** 0.7
        return x - dy / size * half * off, y + dx / size * half * off

    def edge(side):
        parts, start = [], 0.0
        for i in range(1, locks + 1):
            end = 0.3 + 0.62 * i / locks
            c1, c2 = at(start + (end - start) * 0.35, side * 1.08), at(start + (end - start) * 0.75, side * 1.12)
            tip, notch = at(min(end + 0.045, 1), side * 1.17), at(end, side * 0.92)
            parts.append((c1, c2, tip, notch))
            start = end
        return parts

    def fmt(point):
        return f"{point[0]:.1f},{point[1]:.1f}"

    right, left = edge(1), edge(-1)
    outline = f"M{fmt(at(0, 1))}"
    for c1, c2, tip, notch in right:
        outline += f" C{fmt(c1)} {fmt(c2)} {fmt(tip)} L{fmt(notch)}"
    outline += f" Q{fmt(at(0.97, 0.9))} {fmt((x3, y3))} Q{fmt(at(0.97, -0.9))} {fmt(left[-1][3])}"
    for i in reversed(range(locks)):
        c1, c2, tip, _ = left[i]
        root = left[i - 1][3] if i else at(0, -1)
        outline += f" L{fmt(tip)} C{fmt(c2)} {fmt(c1)} {fmt(root)}"
    outline += "Z"
    steps = [i / 20 for i in range(1, 19)]
    inner = [fmt(at(t, shade_side * 0.86)) for t in steps]
    back = [fmt(at(t, shade_side * (0.86 - 0.5 * math.sin(math.pi * t)))) for t in reversed(steps)]
    strands = "".join(
        f"M{fmt(at(t, o))} Q{fmt(at(t + 0.07, o * 1.15))} {fmt(at(t + 0.14, o * 1.1))} "
        for t, o in ((0.42, -0.3), (0.56, 0.1), (0.7, -0.35))
    )
    return (
        f'<path d="{outline}" fill="{FUR}" class="ln"/>'
        f'<path d="M{" L".join(inner + back)}Z" fill="{SHADE}"/>'
        f'<path d="{strands}" fill="none" stroke="{SHADE}" stroke-width="3" stroke-linecap="round"/>'
    )


def _open_eye(side, look, lid):
    """side is 'L' or 'R'; look shifts the pupil; lid is how far the lid droops."""
    sign = -1 if side == "L" else 1
    cx = sign * 30 + look[0]
    cy = -6 + look[1]
    rim = {
        "L": "M-50,-6 C-48,-24 -21,-34 -10,-1 C-13,16 -42,18 -50,-6Z",
        "R": "M50,-6 C48,-24 21,-34 10,-1 C13,16 42,18 50,-6Z",
    }[side]
    lash = {
        "L": "M-55,-10 L-50,-6 C-48,-24 -21,-34 -10,-1",
        "R": "M55,-10 L50,-6 C48,-24 21,-34 10,-1",
    }[side]
    droop = ""
    if lid:
        y = -25 + lid
        droop = (
            f'<rect x="{sign * 30 - 23}" y="-30" width="46" height="{y + 30}" fill="{SHADE}"/>'
            f'<path d="M{sign * 30 - 23},{y} h46" class="ln"/>'
        )
    return f"""<g clip-path="url(#eye{side})">
<path d="{rim}" fill="url(#iris)"/>
<ellipse cx="{cx}" cy="{cy}" rx="10" ry="13" fill="#2b1d22"/>
<circle cx="{cx - 4}" cy="{cy - 5}" r="4.6" fill="#fff"/><circle cx="{cx + 4}" cy="{cy + 5}" r="1.8" fill="#fff" opacity=".8"/>
{droop}</g>
<path d="{rim}" fill="none" class="ln"/>
<path d="{lash}" fill="none" class="ln" style="stroke-width:4"/>"""


def _closed_eyes():
    return _mirror('<path d="M-50,-4 C-43,8 -20,9 -11,0" fill="none" class="ln" style="stroke-width:3.4"/>')


def head(eyes="open", look=(0, 0), lid=0):
    if eyes == "closed":
        eye_markup = _closed_eyes()
    else:
        eye_markup = (
            f'<g class="open">{_open_eye("L", look, lid)}{_open_eye("R", look, lid)}</g>'
            f'<g class="shut">{_closed_eyes()}</g>'
        )
    mouth = "M0,22 V27 M-13,28 C-11,35 -2,35 0,27 C2,35 11,35 13,28"
    if lid:
        mouth = "M0,22 V28 M-11,34 C-8,28 8,28 11,34"
    return f"""<g class="ear">{EAR}</g><g transform="scale(-1,1)">{EAR}</g>
<path d="{SKULL}" fill="{FUR}" class="ln"/>
<path d="M-40,29 C-30,40 -15,47 0,47 C15,47 30,40 40,29 C28,36 14,39 0,39 C-14,39 -28,36 -40,29Z" fill="{SHADE}"/>
<path d="M-7,-51 C-6,-45 -5,-41 -3,-37 M7,-51 C6,-45 5,-41 3,-37" fill="none" stroke="{SHADE}" stroke-width="3" stroke-linecap="round"/>
<g fill="{PINK}" opacity=".45"><ellipse cx="-42" cy="17" rx="9" ry="5"/><ellipse cx="42" cy="17" rx="9" ry="5"/></g>
{eye_markup}
<path d="M-7,14 C-4,12 4,12 7,14 C6,19 2,22 0,22 C-2,22 -6,19 -7,14Z" fill="{NOSE}" class="ln" style="stroke-width:1.6"/>
<path d="{mouth}" fill="none" class="ln"/>
<g fill="none" stroke="{LINE}" stroke-width="1.3" stroke-linecap="round" opacity=".55">
<path d="M-30,20 C-50,15 -72,12 -92,14 M-30,25 C-52,25 -72,28 -88,34 M30,20 C50,15 72,12 92,14 M30,25 C52,25 72,28 88,34"/></g>"""


def sitting(look=(0, 0)):
    shape = "M-30,-92 C-32,-60 -29,-34 -31,-17 C-38,-13 -39,0 -29,0 H-7 C-1,0 -1,-10 -4,-15 C-3,-40 -3,-60 -2,-84"
    leg = (
        f'<path d="{shape}Z" fill="{FUR}"/><path d="{shape}" fill="none" class="ln"/>'
        '<path d="M-25,-1 V-7 M-15,-1 V-7" class="ln" fill="none"/>'
    )
    return f"""
<g class="tail">{plume([(56, -12), (150, 14), (196, -40), (176, -152)], 30)}</g>
<g class="breathe">
<path d="M-38,-168 C-54,-146 -62,-120 -62,-98 C-86,-78 -98,-42 -90,-14 C-88,-4 -78,0 -66,0 H66 C78,0 88,-4 90,-14 C98,-42 86,-78 62,-98 C62,-120 54,-146 38,-168Z" fill="{FUR}" class="ln"/>
<path d="M-31,-74 C-34,-50 -30,-34 -32,-17 C-36,-12 -38,-4 -33,0 H-40 C-36,-26 -42,-52 -31,-74Z M31,-74 C34,-50 30,-34 32,-17 C36,-12 38,-4 33,0 H72 C84,0 90,-8 91,-20 C78,-4 52,-8 44,-22 C40,-40 42,-56 31,-74Z" fill="{SHADE}"/>
<path d="M-60,-84 C-72,-62 -76,-40 -68,-22 M60,-84 C72,-62 76,-40 68,-22" fill="none" class="ln" opacity=".5"/>
<path d="M-38,0 C-42,-12 -62,-15 -74,-8 M38,0 C42,-12 62,-15 74,-8" fill="none" class="ln"/>
{_mirror(leg)}
<path d="M-50,-176 C-60,-158 -62,-146 -61,-134 C-55,-137 -51,-138 -48,-140 C-48,-126 -44,-114 -38,-105 C-34,-110 -31,-113 -28,-118 C-24,-102 -14,-88 -4,-78 C-3,-85 -2,-88 1,-94 C6,-88 9,-85 14,-82 C14,-92 18,-102 24,-112 C28,-108 31,-106 36,-104 C38,-116 44,-126 47,-138 C52,-136 56,-134 61,-133 C62,-146 60,-158 50,-176Z" fill="{FUR}" class="ln"/>
<path d="M-46,-164 C-30,-140 30,-140 46,-164 L50,-176 H-50Z" fill="{SHADE}"/>
<path d="M-24,-134 C-22,-126 -19,-120 -15,-114 M20,-134 C18,-126 15,-120 12,-116 M-3,-126 C-3,-118 -1,-112 1,-107" fill="none" stroke="{SHADE}" stroke-width="3" stroke-linecap="round"/>
</g>
<g transform="translate(0,-206) scale(1.12)"><g class="nod">{head(look=look)}</g></g>"""


def starving():
    """Flat out, chin on the sill, paws forward, one tail hung over the edge."""
    paw = f'<path d="M-66,-30 C-88,-30 -106,-26 -116,-18 C-126,-10 -120,2 -108,2 H-66 C-54,2 -50,-8 -52,-18Z" fill="{FUR}" class="ln"/><path d="M-110,1 V-6 M-100,1 V-7" class="ln" fill="none"/>'
    return f"""
<g class="tail hang">{plume([(150, -20), (206, -26), (196, 20), (204, 66)], 17, 3)}</g>
<g class="breathe"><path d="M10,0 C-20,-50 -10,-92 62,-94 C134,-96 180,-66 182,-24 C183,-8 176,0 160,0Z" fill="{FUR}" class="ln"/>
<path d="M20,0 C70,-8 140,0 180,-34 C184,-10 176,0 160,0Z" fill="{SHADE}"/>
<path d="M96,0 C88,-32 108,-58 142,-54" fill="none" class="ln" opacity=".6"/>
<path d="M92,0 C94,-14 120,-16 136,-13 C148,-10 148,0 142,0Z" fill="{FUR}" class="ln"/><path d="M104,-1 V-7 M114,-1 V-8" fill="none" class="ln"/></g>
{paw}<g transform="translate(0,0) scale(-1,1)">{paw}</g>
<g transform="translate(0,-46)">{head(look=(0, -2), lid=11)}</g>"""


def sleeping():
    """Curled into a loose circle with the plume of her tail pulled round her."""
    return f"""
<g class="breathe"><path d="M-112,-14 C-124,-62 -76,-112 10,-114 C92,-116 142,-76 140,-32 C139,-10 126,0 104,0 H-92 C-104,0 -110,-6 -112,-14Z" fill="{FUR}" class="ln"/>
<path d="M-20,-4 C50,-10 110,-10 138,-46 C142,-14 128,0 104,0 H-20Z" fill="{SHADE}"/>
<path d="M44,-14 C30,-52 62,-88 104,-78" fill="none" class="ln" opacity=".5"/>
<path d="M6,-104 C12,-100 16,-96 18,-90 M26,-106 C32,-102 35,-98 37,-92" fill="none" stroke="{SHADE}" stroke-width="3" stroke-linecap="round"/></g>
<g transform="translate(-58,-50) rotate(-9)">{head(eyes="closed")}</g>
{plume([(128, -48), (142, -6), (40, -20), (-56, -14)], 19, 4)}"""
