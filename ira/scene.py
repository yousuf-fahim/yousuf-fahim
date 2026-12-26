"""The windowsill: sky, rooftops, food bowl, caption, and Ira."""

from html import escape

from . import cat

WIDTH, HEIGHT = 840, 460
SILL = 372

# sky top, sky bottom, far roofs, near roofs, wall
PALETTES = {
    "dawn": ("#9fb4cf", "#f6cdb4", "#b79aa6", "#8d7486", "#e9dccb"),
    "day": ("#8fc3d8", "#d8ebe6", "#a9c3c2", "#7ea3a3", "#efe3cf"),
    "dusk": ("#6d6a9c", "#f0a27c", "#8b6483", "#5d466a", "#dcc6b6"),
    "night": ("#1c2544", "#42507a", "#2b3459", "#1a2140", "#575a78"),
}

STYLE = f"""
.ln{{stroke:{cat.LINE};stroke-width:2.6;stroke-linejoin:round;stroke-linecap:round}}
.shut{{opacity:0}}
.tail{{transform-origin:60px 0;animation:sway 5s ease-in-out infinite alternate}}
.hang{{transform-origin:170px -20px;animation-name:hang}}
.breathe{{transform-origin:0 0;animation:breathe 3.6s ease-in-out infinite alternate}}
.nod{{animation:nod 7s ease-in-out infinite alternate}}
.ear{{transform-origin:-34px -40px;animation:ear 6s infinite}}
.open{{animation:open 5.5s infinite}}
.shut{{animation:shut 5.5s infinite}}
.z{{animation:z 4.5s ease-in-out infinite;opacity:0}}
@keyframes sway{{from{{transform:rotate(-2deg)}}to{{transform:rotate(4deg)}}}}
@keyframes hang{{from{{transform:rotate(-4deg)}}to{{transform:rotate(4deg)}}}}
@keyframes breathe{{from{{transform:scale(1)}}to{{transform:scale(1.012,1.02)}}}}
@keyframes nod{{0%,40%{{transform:rotate(0)}}60%,100%{{transform:rotate(-3.5deg)}}}}
@keyframes ear{{0%,90%,100%{{transform:rotate(0)}}93%{{transform:rotate(-7deg)}}96%{{transform:rotate(2deg)}}}}
@keyframes open{{0%,93%,98%,100%{{opacity:1}}94%,97%{{opacity:0}}}}
@keyframes shut{{0%,93%,98%,100%{{opacity:0}}94%,97%{{opacity:1}}}}
@keyframes z{{0%{{opacity:0;transform:translate(0,10px)}}40%{{opacity:.9}}100%{{opacity:0;transform:translate(8px,-14px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.z{{opacity:.8}}}}
"""


def _sky(phase):
    if phase == "night":
        stars = [(130, 70, 1.6), (210, 120, 1.2), (330, 62, 1.8), (384, 130, 1.2), (560, 58, 1.4), (705, 84, 1.8), (742, 150, 1.2), (92, 160, 1.2)]
        dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f4ecd2"/>' for x, y, r in stars)
        return dots + '<path d="M262,78 a30,30 0 1 0 26,44 a24,24 0 0 1 -26,-44Z" fill="#f4ecd2"/>'
    if phase == "day":
        return (
            '<g fill="#fff" opacity=".75"><path d="M120,132 c4,-20 30,-24 40,-10 c12,-16 40,-10 42,8 c16,-2 22,14 12,20 h-96 c-14,-2 -12,-18 2,-18Z"/>'
            '<path d="M652,92 c4,-14 24,-16 30,-6 c10,-10 28,-4 28,8 c12,0 14,12 6,15 h-66 c-10,-2 -8,-15 2,-17Z"/></g>'
        )
    y = 226 if phase == "dawn" else 236
    return f'<circle cx="236" cy="{y}" r="34" fill="#fbe3b0"/>'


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


def _bowl(fill):
    """fill is 0..1; the kibble heap rises above the rim as she is fed."""
    food = ""
    if fill > 0:
        h = 8 + 20 * min(fill, 1)
        food = f'<path d="M-40,-32 C-28,{-32 - h} 28,{-32 - h} 40,-32Z" fill="#a8683f" class="ln"/>'
        bits = [(-20, -36), (-6, -38), (9, -37), (22, -36)]
        if fill > 0.5:
            bits += [(-10, -44), (5, -45), (-1, -40)]
        food += "".join(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#c98a58"/>' for x, y in bits)
    return f"""<g transform="translate(212,{SILL + 8})">
<ellipse cx="0" cy="-32" rx="46" ry="7" fill="#2f5c56" class="ln"/>{food}
<path d="M-46,-32 C-46,-28 -20,-25 0,-25 C20,-25 46,-28 46,-32 L56,-3 C56,2 -56,2 -56,-3Z" fill="#3f7a70" class="ln"/>
<text x="0" y="-7" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="15" letter-spacing="2" fill="#fdf6e6">IRA</text></g>"""


def render(mood, phase, caption, fill=0.0):
    top, bottom, far, near, wall = PALETTES[phase]
    if mood == "asleep":
        pose = f'<g transform="translate(540,{SILL + 8}) scale(1.12)">{cat.sleeping()}</g>'
        pose += "".join(
            f'<text class="z" style="animation-delay:{i * 0.7}s" x="{430 + i * 20}" y="{216 - i * 24}" font-family="Georgia,serif" font-style="italic" font-size="{20 + i * 6}" fill="#f4ecd2">z</text>'
            for i in range(3)
        )
    elif mood == "starving":
        pose = f'<g transform="translate(500,{SILL + 8}) scale(1.12)">{cat.starving()}</g>'
    else:
        look = (-4, 3) if mood == "waiting" else (0, 0)
        pose = f'<g transform="translate(520,{SILL + 8}) scale(.98)">{cat.sitting(look)}</g>'
    text = "#fdf6e6" if phase == "night" else "#4a3b42"
    safe = escape(caption)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t">
<title id="t">Ira, a white Turkish Angora cat with amber eyes, on a windowsill. {safe}</title>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>{cat.DEFS}</defs>
<style>{STYLE}</style>
<rect width="{WIDTH}" height="{HEIGHT}" rx="14" fill="{wall}"/>
<rect x="48" y="22" width="744" height="352" rx="4" fill="#fbf5ea"/>
<rect x="60" y="34" width="720" height="340" fill="url(#sky)"/>
{_sky(phase)}{_roofs(far, near, phase)}
<rect x="414" y="34" width="10" height="338" fill="#fbf5ea"/>
<rect x="24" y="{SILL - 6}" width="792" height="26" rx="4" fill="#fbf5ea"/>
<rect x="24" y="{SILL + 14}" width="792" height="8" rx="3" fill="#cdbfb0"/>
{_bowl(fill)}{pose}
<text x="44" y="436" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="23" fill="{text}">{safe}</text>
</svg>
"""
