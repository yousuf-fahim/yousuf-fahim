"""The windowsill: sky, rooftops, food bowl, caption, and Ira."""

import random
from html import escape

from . import cat
from .weather import Weather

WIDTH, HEIGHT = 840, 486
SILL = 372

# sky top, sky bottom, far roofs, near roofs, wall
PALETTES = {
    "dawn": ("#9fb4cf", "#f6cdb4", "#b79aa6", "#8d7486", "#e9dccb"),
    "day": ("#8fc3d8", "#d8ebe6", "#a9c3c2", "#7ea3a3", "#efe3cf"),
    "dusk": ("#6d6a9c", "#f0a27c", "#8b6483", "#5d466a", "#dcc6b6"),
    "night": ("#1c2544", "#42507a", "#2b3459", "#1a2140", "#575a78"),
}

# Everything in the butterfly scene shares one clock, so her eyes, head and paw agree.
CHASE = 14

STYLE = f"""
.fur{{stroke:{cat.EDGE};stroke-width:1.5;stroke-linejoin:round}}
.hair{{fill:none;stroke:{cat.SOFT};stroke-width:2;stroke-linecap:round}}
.still{{display:none}}
.breathe{{animation:breathe 3.4s ease-in-out infinite alternate}}
.sigh{{animation-duration:4.6s;animation-name:sigh}}
.ear{{transform-origin:-42px -34px;animation:ear 6.5s infinite}}
.late{{animation-delay:-2.1s}}
.open{{animation:open 5.2s infinite}}
.open+.shut{{opacity:0;animation:shut 5.2s infinite}}
.bell{{animation:bell 3.4s ease-in-out infinite alternate}}
.nod{{transform-origin:0 40px;animation:tilt 8s ease-in-out infinite}}
.tap{{transform-origin:-60px -20px;animation:tap 1.1s ease-in-out infinite}}
.key,.z{{opacity:0;animation:rise 4.4s ease-out infinite}}
.fall{{animation:fall .75s linear infinite}}
.slow{{animation-duration:1.15s}}
.run{{animation:run 7s ease-in infinite;opacity:0}}
.flash{{opacity:0;animation:flash 9s infinite}}
.drift{{animation:drift 26s ease-in-out infinite alternate}}
.back{{animation-duration:37s;animation-direction:alternate-reverse}}
.wing{{animation:flap .22s ease-in-out infinite alternate}}
.chase .nod{{animation:chase-nod {CHASE}s ease-in-out infinite}}
.chase .gaze{{animation:chase-gaze {CHASE}s ease-in-out infinite}}
.chase .paw{{transform-origin:-22px -98px;animation:bat {CHASE}s ease-in-out infinite}}
.beg .gaze{{animation:beg 7s ease-in-out infinite}}
.beg .nod{{animation:beg-nod 7s ease-in-out infinite}}
.type .gaze{{animation:beg 9s ease-in-out infinite}}
@keyframes breathe{{to{{transform:scale(1.008,1.014)}}}}
@keyframes sigh{{to{{transform:scale(1.012,1.035)}}}}
@keyframes ear{{0%,88%,100%{{transform:rotate(0)}}91%{{transform:rotate(-9deg)}}94%{{transform:rotate(3deg)}}97%{{transform:rotate(-5deg)}}}}
@keyframes open{{0%,94%,98%,100%{{opacity:1}}95%,97%{{opacity:0}}}}
@keyframes shut{{0%,94%,98%,100%{{opacity:0}}95%,97%{{opacity:1}}}}
@keyframes bell{{from{{transform:rotate(-7deg)}}to{{transform:rotate(7deg)}}}}
@keyframes tilt{{0%,30%,100%{{transform:rotate(0)}}45%,75%{{transform:rotate(-6deg)}}}}
@keyframes tap{{0%,55%,100%{{transform:rotate(0)}}28%{{transform:rotate(5deg)}}}}
@keyframes rise{{0%{{opacity:0;transform:translate(0,8px)}}25%{{opacity:.95}}100%{{opacity:0;transform:translate(10px,-46px)}}}}
@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(-60px,340px)}}}}
@keyframes run{{0%{{opacity:0;transform:translate(0,0)}}15%{{opacity:.9;transform:translate(0,4px)}}40%{{transform:translate(1px,30px)}}55%{{transform:translate(-1px,42px)}}90%{{opacity:.8}}100%{{opacity:0;transform:translate(0,190px)}}}}
@keyframes flash{{0%,61%,63.5%,66%,100%{{opacity:0}}62%{{opacity:.75}}64.5%{{opacity:.5}}}}
@keyframes drift{{from{{transform:translateX(-26px)}}to{{transform:translateX(34px)}}}}
@keyframes flap{{to{{transform:scaleX(.25)}}}}
@keyframes chase-gaze{{0%,8%,88%,100%{{transform:translate(0,0)}}16%{{transform:translate(-4px,-3px)}}30%{{transform:translate(-4px,0)}}42%,58%{{transform:translate(-4px,3.5px)}}74%{{transform:translate(-2px,-4px)}}}}
@keyframes chase-nod{{0%,8%,90%,100%{{transform:rotate(0)}}18%{{transform:rotate(-4deg)}}42%,56%{{transform:rotate(-8deg)}}74%{{transform:rotate(3deg)}}}}
@keyframes bat{{0%,40%,62%,100%{{transform:rotate(0)}}45%{{transform:translate(-26px,4px) rotate(98deg)}}48%{{transform:translate(-22px,4px) rotate(74deg)}}51%{{transform:translate(-28px,4px) rotate(104deg)}}55%{{transform:translate(-22px,4px) rotate(78deg)}}}}
@keyframes beg{{0%,45%{{transform:translate(-4px,3.5px)}}52%,90%{{transform:translate(0,0)}}100%{{transform:translate(-4px,3.5px)}}}}
@keyframes beg-nod{{0%,45%,100%{{transform:rotate(-5deg)}}54%,90%{{transform:rotate(6deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.moving,.visitor{{display:none}}.still{{display:inline}}.z,.key,.run{{opacity:.8}}}}
"""


def _cloud(x, y, size, tone, opacity, name="drift"):
    return (
        f'<g class="{name}"><path transform="translate({x},{y}) scale({size})" fill="{tone}" opacity="{opacity}" '
        'd="M0,40 C-14,38 -12,22 2,22 C6,2 32,-2 42,12 C54,-4 82,2 84,20 C100,18 106,34 96,40Z"/></g>'
    )


def _sky(phase, kind):
    """Sun or moon, then as much cloud as Dhaka has right now."""
    out = ""
    if phase == "night" and kind in ("clear", "cloudy"):
        stars = [(130, 70, 1.6), (210, 120, 1.2), (330, 62, 1.8), (384, 130, 1.2), (560, 58, 1.4), (705, 84, 1.8), (742, 150, 1.2), (92, 160, 1.2)]
        out += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f4ecd2"/>' for x, y, r in stars)
        out += '<path d="M262,78 a30,30 0 1 0 26,44 a24,24 0 0 1 -26,-44Z" fill="#f4ecd2"/>'
    elif phase == "day" and kind in ("clear", "cloudy"):
        out += '<circle cx="118" cy="92" r="46" fill="#fff3c4" opacity=".35"/><circle cx="118" cy="92" r="29" fill="#ffe9a3"/>'
    elif phase in ("dawn", "dusk") and kind != "storm":
        out += f'<circle cx="236" cy="{226 if phase == "dawn" else 236}" r="34" fill="#fbe3b0" opacity="{1 if kind in ("clear", "cloudy") else 0.45}"/>'
    if kind in ("overcast", "rain", "storm"):
        grey = {"overcast": 0.34, "rain": 0.5, "storm": 0.66}[kind]
        out += f'<rect x="60" y="34" width="720" height="340" fill="{"#161a2c" if phase == "night" else "#66707f"}" opacity="{grey}"/>'
    dark = kind in ("rain", "storm")
    tone = ("#39415f" if dark else "#56608a") if phase == "night" else ("#8d95a3" if dark else "#ffffff")
    places = [(120, 92, 1.05)] if phase != "day" else [(150, 104, 1.05)]
    if kind != "clear":
        places += [(300, 60, 0.9), (640, 62, 0.95)]
    if kind in ("overcast", "rain", "storm"):
        places += [(40, 34, 1.5), (220, 24, 1.7), (430, 28, 1.6), (590, 20, 1.8), (510, 74, 1.1)]
    elif phase == "day":
        places += [(650, 74, 0.75)]
    if kind == "clear" and phase != "day":
        places = []
    for i, (x, y, size) in enumerate(places):
        out += _cloud(x, y, size, tone, 0.75, "drift back" if i % 2 else "drift")
    return out


def _outside(kind, phase):
    """Whatever is falling or hanging in the air, between the rooftops and the glass."""
    rng = random.Random(11)
    if kind == "fog":
        tone = "#8a93b4" if phase == "night" else "#f4f2ee"
        banks = "".join(
            f'<g class="{"drift back" if i % 2 else "drift"}"><ellipse cx="{x}" cy="{y}" rx="{rx}" ry="34" fill="url(#mist)"/></g>'
            for i, (x, y, rx) in enumerate([(200, 250, 330), (600, 230, 340), (380, 300, 420), (700, 320, 300), (120, 335, 300)])
        )
        return (
            f'<radialGradient id="mist"><stop offset="0" stop-color="{tone}" stop-opacity=".9"/><stop offset="1" stop-color="{tone}" stop-opacity="0"/></radialGradient>'
            f'<rect x="60" y="34" width="720" height="340" fill="{tone}" opacity=".34"/>{banks}'
        )
    if kind not in ("rain", "storm"):
        return ""
    shade = 0.22 if kind == "rain" else 0.36
    out = f'<rect x="60" y="34" width="720" height="340" fill="#3b4358" opacity="{shade}"/>'
    for layer, (name, count, length, width) in enumerate((("fall slow", 34, 14, 1.2), ("fall", 30 if kind == "rain" else 48, 24, 1.8))):
        drops = ""
        for _ in range(count):
            x, y = rng.uniform(60, 850), rng.uniform(34, 374)
            for lift in (0, 340):
                drops += f"M{x + lift * 60 / 340:.0f},{y - lift:.0f}l{-length * 0.176:.1f},{length}"
        out += f'<g class="{name}"><path d="{drops}" stroke="#dce9f5" stroke-width="{width}" stroke-linecap="round" opacity="{0.4 + 0.2 * layer}"/></g>'
    for i in range(11):
        x, y = rng.choice((rng.uniform(70, 400), rng.uniform(640, 770))), rng.uniform(44, 210)
        out += f'<path class="run" style="animation-delay:{-i * 0.9:.1f}s" d="M{x:.0f},{y:.0f}q-4,7 0,10q4,-3 0,-10Z" fill="#eef6fc" stroke="#9fb4c8" stroke-width=".7"/>'
    if kind == "storm":
        out += (
            '<g class="flash"><rect x="60" y="34" width="720" height="340" fill="#e9ecff" opacity=".55"/>'
            '<path d="M262,70 L236,140 H256 L232,212 L286,124 H264 L288,70Z" fill="#fff6c9"/></g>'
        )
    return out


def _roofs(far, near, phase):
    lit = "#f3c776" if phase in ("night", "dusk") else None
    windows = ""
    if lit:
        for x, y in [(112, 296), (134, 296), (112, 320), (238, 312), (330, 318), (352, 318), (664, 300), (686, 324), (736, 310)]:
            windows += f'<rect x="{x}" y="{y}" width="10" height="13" fill="{lit}"/>'
    # Dhaka rooftops: water tanks, stair heads, aerials and a cable between them.
    return f"""
<path d="M60,372 V268 H118 V244 H176 V276 H222 V232 H290 V262 H362 V286 H430 V240 H500 V270 H574 V250 H636 V280 H690 V236 H780 V372Z" fill="{far}"/>
<path d="M60,372 V290 H90 V276 H160 V304 H214 V290 H274 V310 H316 V296 H388 V372Z M640,372 V284 H708 V298 H780 V372Z" fill="{near}"/>
<g fill="{near}"><path d="M98,276 V256 q12,-7 24,0 V276Z M334,296 V276 q12,-7 24,0 V296Z M662,284 V264 q12,-7 24,0 V284Z"/></g>
<path d="M146,276 V240 M138,246 H154 M140,253 H152 M296,310 V268 M146,242 Q222,286 296,270 M296,270 Q470,318 740,262 M740,298 V260" fill="none" stroke="{near}" stroke-width="2"/>
{windows}"""


def _bowl(fill, x):
    """A glazed ceramic bowl. fill is 0..1; kibble heaps above the rim as she is fed."""
    food = ""
    if fill > 0:
        rng = random.Random(4)
        rows = [(-37, 9, 30), (-42, 7, 24), (-47, 5, 17), (-51, 3, 9)][: 1 + round(3 * min(fill, 1))]
        for y, count, reach in rows:
            for i in range(count):
                kx = -reach + 2 * reach * i / (count - 1) + rng.uniform(-1.5, 1.5)
                tone = rng.choice(("#b8743f", "#a9652f", "#c98a50"))
                food += (
                    f'<g transform="translate({kx:.1f},{y + rng.uniform(-1, 1):.1f}) rotate({rng.randint(-40, 40)})">'
                    f'<ellipse rx="5.6" ry="4.3" fill="{tone}" stroke="#7d4722" stroke-width=".9"/>'
                    '<path d="M-2.6,-1.4 q2,-1.6 4,-.6" stroke="#e7b684" stroke-width="1.2" fill="none" stroke-linecap="round"/></g>'
                )
    fish = '<path d="M-7,0 C-4,-5 3,-5 6,0 C3,5 -4,5 -7,0Z M5,0 L11,-4 V4Z" fill="#f6ead2"/>'
    return f"""<g transform="translate({x},{SILL + 8})"><ellipse rx="72" ry="10" fill="url(#shadow)"/>
<ellipse cy="-37" rx="51" ry="10" fill="#f6ead2"/><ellipse cy="-36" rx="45" ry="7.5" fill="#1f5650"/>{food}
<path d="M-51,-37 C-50,-31 -26,-27 0,-27 C26,-27 50,-31 51,-37 C52,-18 42,-3 30,0 C14,3 -14,3 -30,0 C-42,-3 -52,-18 -51,-37Z" fill="url(#glaze)"/>
<path d="M-51,-37 C-50,-31 -26,-27 0,-27 C26,-27 50,-31 51,-37 C51.5,-34 51,-32 50.5,-30 C44,-25 22,-22 0,-22 C-22,-22 -44,-25 -50.5,-30 C-51,-32 -51.5,-34 -51,-37Z" fill="#f6ead2"/>
<path d="M-43,-20 C-41,-13 -38,-9 -34,-6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".45"/>
<text y="-6" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="15" letter-spacing="1.5" fill="#f6ead2">Ira</text>
<g transform="translate(-26,-11) scale(.75)">{fish}</g><g transform="translate(26,-11) scale(-.75,.75)">{fish}</g></g>"""


def _keyboard():
    keys = ""
    for row in range(3):
        for i in range(13):
            lit = (row, i) in ((0, 3), (1, 1), (2, 5))
            keys += f'<rect x="{-94 + i * 14.2 + row * 1.5:.1f}" y="{-20 + row * 6.4:.1f}" width="12" height="4.6" rx="1.4" fill="{"#f04fd0" if lit else "#575064"}"/>'
    return f'<g transform="translate(338,{SILL + 8})"><path d="M-98,-25 H94 L102,2 Q102,6 98,6 H-102 Q-106,6 -106,2Z" fill="#2f2a38"/>{keys}</g>'


def _floating(kind, letters, x, y, colour):
    return "".join(
        f'<text class="{kind}" style="animation-delay:{i * 0.8:.1f}s" x="{x + i * 19}" y="{y - i * 15}" font-family="Georgia,serif" font-style="italic" font-size="{24 + i * 4}" fill="{colour}">{c}</text>'
        for i, c in enumerate(letters)
    )


def _butterfly():
    wing = '<path d="M0,0 C4,-13 17,-14 16,-5 C15,1 6,2 0,1 C7,3 12,8 8,12 C4,14 0,7 0,2Z" fill="#e2703a" stroke="#8c3d1f" stroke-width="1"/>'
    # Drifts in from the left, dips within reach of her paw, then escapes.
    path = "M40,120 C120,60 220,210 300,150 S380,230 404,268 S420,250 408,272 S440,110 380,70 S160,20 -60,60"
    return f"""<g class="visitor" opacity="0"><animate attributeName="opacity" dur="{CHASE}s" repeatCount="indefinite" values="0;1;1;0;0" keyTimes="0;.08;.84;.9;1"/>
<animateMotion dur="{CHASE}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;.42;.46;1;1" keyTimes="0;.04;.43;.54;.9;1" path="{path}"/>
<g transform="rotate(18)"><g class="wing">{wing}</g><g transform="scale(-1,1)"><g class="wing">{wing}</g></g><path d="M0,-5 V8" stroke="#4a2a20" stroke-width="2.4" stroke-linecap="round"/></g></g>"""


def _raindrop():
    """On wet days there is no butterfly, so she hunts a drop running down the glass."""
    return f"""<g class="visitor" opacity="0"><animate attributeName="opacity" dur="{CHASE}s" repeatCount="indefinite" values="0;1;1;0;0" keyTimes="0;.08;.66;.7;1"/>
<animateMotion dur="{CHASE}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;.05;.3;.62;.7;1;1" keyTimes="0;.12;.3;.43;.54;.7;1" path="M396,60 C404,130 392,200 402,270 S398,330 400,366"/>
<path d="M0,-11 C-3,-4 -8,0 -8,5 C-8,14 8,14 8,5 C8,0 3,-4 0,-11Z" fill="#d6ebf7" stroke="#6f93ad" stroke-width="1.3"/><path d="M-4,5 q0,4 4,5" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/></g>"""


def _pose(mood, wet):
    def place(x, scale, markup, name=""):
        return f'<g class="{name}" transform="translate({x},{SILL + 8}) scale({scale})">{markup}</g>'

    if mood == "asleep":
        return place(530, 1.1, cat.sleeping()) + _floating("z", "zzz", 402, 218, "#f4ecd2")
    if mood == "starving":
        return place(500, 1.08, cat.starving())
    if mood == "busy":
        return _keyboard() + place(520, 0.92, cat.lounging(), "type") + _floating("key", "jkl;;", 262, 322, "#fffaf0")
    if mood == "waiting":
        return place(510, 0.98, cat.sitting(), "beg")
    return place(530, 0.98, cat.sitting(), "chase") + (_raindrop() if wet else _butterfly())


def render(mood, phase, caption, fill=0.0, weather=Weather()):
    top, bottom, far, near, wall = PALETTES[phase]
    bowl_x = {"waiting": 318, "busy": 150}.get(mood, 212)
    text = "#fdf6e6" if phase == "night" else "#4a3b42"
    safe = escape(caption)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t">
<title id="t">Ira, a white Turkish Angora cat with amber eyes, on a windowsill. {safe} {escape(weather.label)}</title>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>{cat.DEFS}<clipPath id="glass"><rect x="60" y="34" width="720" height="340"/></clipPath><linearGradient id="glaze" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4b968a"/><stop offset=".5" stop-color="#38796f"/><stop offset="1" stop-color="#255a53"/></linearGradient></defs>
<style>{STYLE}</style>
<rect width="{WIDTH}" height="{HEIGHT}" rx="14" fill="{wall}"/>
<rect x="48" y="22" width="744" height="352" rx="4" fill="#fbf5ea"/>
<rect x="60" y="34" width="720" height="340" fill="url(#sky)"/>
<g clip-path="url(#glass)">{_sky(phase, weather.kind)}{_roofs(far, near, phase)}{_outside(weather.kind, phase)}</g>
<rect x="414" y="34" width="10" height="338" fill="#fbf5ea"/>
<rect x="24" y="{SILL - 6}" width="792" height="26" rx="4" fill="#fbf5ea"/>
<rect x="24" y="{SILL + 14}" width="792" height="8" rx="3" fill="#cdbfb0"/>
{_bowl(fill, bowl_x)}{_pose(mood, weather.kind in ("rain", "storm"))}
<text x="44" y="434" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="23" fill="{text}">{safe}</text>
<text x="44" y="463" font-family="Georgia,'Times New Roman',serif" font-size="16" fill="{text}" opacity=".75">{escape(weather.label)}</text>
</svg>
"""
