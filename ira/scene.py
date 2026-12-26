"""Ira's windowsill in pixels: sky, Dhaka rooftops, weather, bowl and caption.

Ira herself, the window frame and the sill come from the finished scenes in scenes/.
One unit of the drawing is one pixel of art.
"""

import random
from html import escape
from pathlib import Path

from .pixels import box, disc, stamp, text_width, to_paths, wrap, write
from .street import STYLE as STREET_STYLE
from .street import gecko, lamps, life
from .weather import Weather

SCENES = Path(__file__).parent / "scenes"
WIDTH, HEIGHT = 180, 122
LEFT, TOP, RIGHT, BOTTOM = 11, 7, 169, 81  # the glass
TICK = 0.26  # seconds per frame of animation

# sky top, sky bottom, far roofs, near roofs, wall
PALETTES = {
    "dawn": ("#9fb4cf", "#f6cdb4", "#b79aa6", "#8d7486", "#e9dccb"),
    "day": ("#7fbad3", "#cfe8e6", "#a3c0c2", "#789fa3", "#efe3cf"),
    "dusk": ("#6d6a9c", "#f0a27c", "#8b6483", "#5d466a", "#dcc6b6"),
    "night": ("#1c2544", "#42507a", "#2b3459", "#1a2140", "#575a78"),
}

STYLE = f"""
svg{{shape-rendering:crispEdges}}
.f{{opacity:0;animation-timing-function:step-end;animation-iteration-count:infinite}}
.f8{{animation-name:frame8;animation-duration:{8 * TICK:.2f}s}}
.f16{{animation-name:frame16;animation-duration:{16 * TICK:.2f}s}}
.drift{{animation:drift 40s steps(24) infinite alternate}}
.back{{animation-duration:56s;animation-direction:alternate-reverse}}
.fall{{animation:fall .8s steps(20) infinite}}
.slow{{animation-duration:1.3s}}
.run{{opacity:0;animation:run 6s steps(30) infinite}}
.flash{{opacity:0;animation:flash 9s step-end infinite}}
.twinkle{{animation:twinkle 3.2s step-end infinite}}
.fly{{animation:fly 18s steps(90) infinite}}
.flap{{animation:flap .4s step-end infinite}}
.flop{{opacity:0;animation:flap .4s step-end -.2s infinite}}
@keyframes frame8{{0%{{opacity:1}}12.5%,100%{{opacity:0}}}}
@keyframes frame16{{0%{{opacity:1}}6.25%,100%{{opacity:0}}}}
@keyframes drift{{from{{transform:translateX(-10px)}}to{{transform:translateX(14px)}}}}
@keyframes fall{{to{{transform:translate(-12px,74px)}}}}
@keyframes run{{0%{{opacity:.9;transform:none}}50%{{transform:translateY(9px)}}99%{{opacity:.9;transform:translateY(52px)}}100%{{opacity:0}}}}
@keyframes flash{{0%,63%,66%,100%{{opacity:0}}62%{{opacity:.8}}65%{{opacity:.6}}}}
@keyframes twinkle{{0%{{opacity:1}}70%{{opacity:.25}}85%{{opacity:1}}}}
@keyframes flap{{0%{{opacity:1}}50%{{opacity:0}}}}
@keyframes fly{{0%{{transform:translate(4px,30px)}}18%{{transform:translate(34px,16px)}}34%{{transform:translate(52px,34px)}}46%{{transform:translate(70px,22px)}}58%{{transform:translate(82px,30px)}}80%{{transform:translate(120px,12px)}}100%{{transform:translate(176px,20px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.first{{opacity:1}}}}
"""


def _blend(a, b, share):
    pairs = [(int(a[i : i + 2], 16), int(b[i : i + 2], 16)) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * share):02x}" for x, y in pairs)


def _colours(phase, kind):
    """The palette, greyed by however bad the weather is."""
    grey = {"overcast": 0.4, "fog": 0.35, "rain": 0.5, "storm": 0.7}.get(kind, 0)
    murk = {"night": "#20263c", "day": "#76838f"}.get(phase, "#776f80")
    *outside, wall = PALETTES[phase]
    return [_blend(c, murk, grey * share) for c, share in zip(outside, (1, 1, 0.8, 0.6))] + [wall]


def _cloud(x, y, size, tone, name):
    rows = {
        "small": ["    ####", "  ########  ##", " ###############", "#################"],
        "large": ["       #####", "    ##########  ####", "  ##################", " ######################", "########################", "########################"],
    }[size]
    pixels = stamp(rows, x, y, {"#": tone})
    lowest = y + len(rows) - 1
    pixels.update({k: _blend(tone, "#5c6788", 0.18) for k in pixels if k[1] == lowest})
    return f'<g class="{name}">{to_paths(pixels)}</g>'


def _cloud_cover(tone, sky):
    """A low ceiling of cloud with a billowing underside, for overcast and wet days."""
    out = ""
    for name, depth, step, colour in (("drift back", 8, 17, _blend(tone, sky, 0.45)), ("drift", 3, 23, tone)):
        pixels = box(LEFT - 30, TOP, RIGHT - LEFT + 60, depth, colour)
        for i, x in enumerate(range(LEFT - 24, RIGHT + 28, step)):
            pixels.update(disc(x, TOP + depth - 1, (8, 5, 9, 6)[i % 4], colour))
        out += f'<g class="{name}">{to_paths(pixels)}</g>'
    return out


def _sky(phase, kind, top, bottom):
    bands, height = 15, BOTTOM - TOP
    pixels = {}
    for i in range(bands):
        start, end = TOP + height * i // bands, TOP + height * (i + 1) // bands
        pixels.update(box(LEFT, start, RIGHT - LEFT, end - start, _blend(top, bottom, i / (bands - 1))))
    out = to_paths(pixels)
    clear = kind in ("clear", "cloudy")
    if phase == "night" and clear:
        stars = [(20, 14), (34, 26), (62, 12), (78, 20), (98, 13), (112, 27), (134, 12), (150, 22), (160, 11), (27, 40)]
        for i, star in enumerate(stars):
            out += f'<g class="twinkle" style="animation-delay:-{i * 0.7:.1f}s">{to_paths({star: "#f4ecd2"})}</g>'
        moon = disc(48, 24, 7, "#f4ecd2")
        for spot in disc(52, 21, 6, ""):
            moon.pop(spot, None)
        out += to_paths(moon)
    elif phase == "day" and clear:
        out += f'<g opacity=".35">{to_paths(disc(27, 20, 9.5, "#fff3c4"))}</g>{to_paths(disc(27, 20, 6.5, "#ffe48f"))}'
    elif phase in ("dawn", "dusk") and kind != "storm":
        out += to_paths(disc(48, 51, 8, _blend("#fbe3b0", bottom, 0 if clear else 0.5)))

    dark = kind in ("rain", "storm")
    if phase == "night":
        tone = "#3a4364" if dark else "#59648f"
    else:
        tone = {"rain": "#97a1ad", "storm": "#747c8c", "overcast": "#d3d8dc"}.get(kind, "#fbfcfa")
    places = {
        "clear": [(34, 24, "small"), (140, 16, "small")] if phase == "day" else [],
        "cloudy": [(32, 22, "large"), (84, 11, "small"), (132, 14, "large")],
        "fog": [(60, 12, "large"), (130, 16, "small")],
    }.get(kind)
    if places is None:
        out += _cloud_cover(tone, top)
        places = [(38, 25, "small"), (104, 28, "small")]
    for i, (x, y, size) in enumerate(places):
        out += _cloud(x, y, size, tone, "drift back" if i % 2 else "drift")
    return out


def _rooftops(far, near, phase, kind):
    """Dhaka: flat roofs, water tanks, aerials, and a cable strung between them."""
    pixels = {}
    for x, width, height in ((11, 14, 22), (25, 11, 28), (36, 10, 20), (46, 15, 31), (61, 14, 24), (75, 13, 18), (88, 15, 29), (103, 14, 23), (117, 13, 27), (130, 12, 20), (142, 27, 30)):
        pixels.update(box(x, BOTTOM - height, width, height, far))
    for x, width, height in ((11, 8, 16), (19, 16, 20), (35, 12, 13), (47, 13, 16), (60, 9, 11), (69, 16, 15), (85, 30, 9), (115, 18, 13), (133, 16, 18), (149, 20, 14)):
        pixels.update(box(x, BOTTOM - height, width, height, near))
    for x, y in ((22, 57), (73, 62), (138, 59)):  # water tanks
        pixels.update(stamp([" #### ", "######", "######", "######", " #  # "], x, y - 1, {"#": near}))
    for x, y in ((31, 52), (56, 57), (161, 58)):  # aerials
        pixels.update(box(x, y, 1, 10, near))
        pixels.update(box(x - 2, y + 1, 5, 1, near))
        pixels.update(box(x - 1, y + 3, 3, 1, near))
    for x in range(31, 57):  # the cable
        pixels[x, 53 + round(5 * (1 - ((x - 44) / 13) ** 2)) + round((x - 31) * 0.15)] = near
    return to_paths(pixels) + (lamps() if phase in ("night", "dusk") or kind == "storm" else "")


def _falling(kind, phase):
    """Whatever is in the air between the rooftops and the glass."""
    rng = random.Random(11)
    if kind == "fog":
        tone = "#8a93b4" if phase == "night" else "#f1efec"
        out = ""
        # A veil that thickens towards the street, with long wisps drifting through it.
        for y, opacity in ((36, 0.16), (44, 0.2), (51, 0.24), (57, 0.28), (63, 0.32), (69, 0.36)):
            out += f'<path fill="{tone}" opacity="{opacity}" d="M{LEFT} {y}H{RIGHT}V{BOTTOM}H{LEFT}z"/>'
        for i in range(12):
            x, y, length = rng.randint(-6, 150), 38 + i * 3, rng.randint(22, 46)
            wisp = {**box(x, y, length, 1, tone), **box(x + 4, y + 1, length - 10, 1, tone)}
            out += f'<g class="{"drift back" if i % 2 else "drift"}" opacity=".55">{to_paths(wisp)}</g>'
        return out
    if kind not in ("rain", "storm"):
        return ""
    out = ""
    for name, count, length, opacity in (("fall slow", 26, 3, 0.45), ("fall", 26 if kind == "rain" else 46, 5, 0.75)):
        pixels = {}
        for _ in range(count):
            x, y = rng.randint(LEFT, RIGHT + 14), rng.randint(TOP, BOTTOM)
            for lift in (0, 1):  # a second copy above makes the loop seamless
                for i in range(length):
                    pixels[x + 12 * lift, y - 74 * lift + i] = "#dcebf7"
        out += f'<g class="{name}" opacity="{opacity}">{to_paths(pixels)}</g>'
    for i in range(9):
        x, y = rng.choice((rng.randint(14, 80), rng.randint(148, 165))), rng.randint(9, 28)
        drop = {(x, y): "#dcebf7", (x, y + 1): "#ffffff", (x, y + 2): "#b9d3e6"}
        out += f'<g class="run" style="animation-delay:-{i * 0.73:.2f}s">{to_paths(drop)}</g>'
    if kind == "storm":
        bolt = stamp(["    ###", "   ###", "  ###", " #####", "   ##", "  ##", " ##", " #", "#"], 58, 18, {"#": "#fff3b8"})
        light = f'<path fill="#e9ecff" opacity=".45" d="M{LEFT} {TOP}H{RIGHT}V{BOTTOM}H{LEFT}z"/>'
        out += f'<g class="flash">{light}{to_paths(bolt)}</g>'
    return out


def _butterfly():
    key = {"o": "#ef7f45", "#": "#5a3426"}
    wide, thin = stamp(["oo oo", "oo#oo", " o#o "], 0, 0, key), stamp(["  o  ", " o#o ", "  #  "], 0, 0, key)
    return f'<g class="fly"><g class="flap">{to_paths(wide)}</g><g class="flop">{to_paths(thin)}</g></g>'


def _sunbeam():
    """Warm light slanting in behind her."""
    beam = {}
    for y in range(TOP, BOTTOM):
        beam.update(box(66 + (y - TOP) * 2 // 5, y, 58, 1, "#fff0b8"))
    return f'<g opacity=".28">{to_paths({k: c for k, c in beam.items() if k[0] > 74})}</g>'


def _bowl(fill):
    """fill is 0..1; the kibble heaps higher the more she has been fed."""
    key = {"#": "#54465e", "u": "#8678cc", "d": "#6458a8", "w": "#faf4e2", "1": "#96522a", "2": "#e4a05c", "3": "#c4763a"}
    pixels = stamp(
        [" ######################", "#uu##################uu#", "#u#dddddddddddddddddd#u#", "#uu##################uu#"]
        + ["#uuuuuuuuuuuuuuuuuuuuuu#", "#uuuuuuuuuuuuuuuuuuuudd#", "#uuuuuuuuuuuuuuuuuuuudd#", "#uuuuuuuuuuuuuuuuuuuddd#"]
        + ["#uuuuuuuuuuuuuuuuuudddd#", " #uuuuuuuuuuuuuuuudddd#", "  #dddddddddddddddddd#", "   ##################"],
        0, 6, key,
    )
    pixels.update(stamp(["www  ww   w", " w  w  w w w", " w  www  www", " w  w w  w w", "www w  w w w"], 6, 11, key))
    rows = ((8, 3, 20), (6, 4, 19), (4, 6, 17), (2, 9, 14))
    rng = random.Random(3)
    for y, first, last in rows[: 1 + round(3 * min(fill, 1))] if fill > 0 else ():
        for x in range(first, last, 3):
            pixels.update(stamp([" 11 ", "1231", "1331", " 11 "], x - 1 + rng.choice((0, 0, 1)), y - 2, key))
    if fill > 0:
        pixels.update(stamp(["#uu##################uu#"], 0, 9, key))
    return f'<g transform="translate(24,70)">{to_paths(pixels)}</g>'


def _caption(caption, label, phase):
    ink = "#fdf6e6" if phase == "night" else "#4a3b42"
    lines = [(line, 0.68, 8.2, 1) for line in wrap(caption, 164 / 0.68)]
    if label:
        lines.append((label, 0.5, 6, 0.75))
    y = 95 + (HEIGHT - 95 - sum(line[2] for line in lines)) / 2
    out = ""
    for line, scale, height, opacity in lines:
        out += f'<g transform="translate(9,{y:.2f}) scale({scale})" opacity="{opacity}" shape-rendering="auto">{to_paths(write(line, ink))}</g>'
        y += height
    return out


def render(ira, weather=Weather()):
    phase, kind = ira.phase, weather.kind
    top, bottom, far, near, wall = _colours(phase, kind)
    scene = (SCENES / f"{ira.activity}.svg").read_text(encoding="utf-8")
    sunny = phase != "night" and kind in ("clear", "cloudy")
    visitor = _butterfly() if ira.mood == "fed" and ira.activity != "playing" and sunny else ""
    lizard = gecko() if phase == "night" and kind in ("clear", "cloudy", "overcast") else ""
    beam = _sunbeam() if ira.activity == "napping" and phase == "day" and kind == "clear" else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t">
<title id="t">Ira, a white Turkish Angora cat with amber eyes, on a windowsill. {escape(" ".join(ira.caption.split()))} {escape(weather.label)}</title>
<style>{STREET_STYLE}{STYLE}</style>
<clipPath id="glass"><path d="M{LEFT} {TOP}H{RIGHT}V{BOTTOM}H{LEFT}z"/></clipPath>
<rect width="{WIDTH}" height="{HEIGHT}" rx="3" fill="{wall}"/>
<g clip-path="url(#glass)">{_sky(phase, kind, top, bottom)}{_rooftops(far, near, phase, kind)}{life(phase, ira.hour, kind, near)}{_falling(kind, phase)}{visitor}{beam}</g>
{scene}
{lizard}{_bowl(ira.fill)}
{_caption(ira.caption, weather.label, phase)}
</svg>
"""
