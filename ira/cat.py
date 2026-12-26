"""Ira, a white Turkish Angora, drawn from her photos: round face, short wide-set
ears, a mane, thick paws, a brush of a tail, and the collar and
silver bell from her kitten days.

Every pose is drawn around its own origin: x=0 is her centre and y=0 is the
surface she is on, with negative y going up.
"""

from .fur import TIP, brush, mirrored, soft

EDGE = "#ab9db3"
SOFT = "#ddd4e3"
INK = "#5b444c"

EYE = "M-15,4 C-12,-10 -3,-16 6,-14.5 C14,-13 18,-4 16.5,3 C14.5,12.5 6,16.5 -1,15 C-8,13.5 -12,9 -15,4Z"
LID = "M-16.5,5 C-13,-11 -3,-17.6 6.5,-16.2 C15,-14.4 19,-5 17.2,2.5 C16.5,-5 13,-12 6,-13.6 C-3,-15 -11.5,-8.5 -15,4Z"

DEFS = f"""
<linearGradient id="fur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffefc"/><stop offset=".6" stop-color="#fbf7f8"/><stop offset="1" stop-color="#e6deeb"/></linearGradient>
<linearGradient id="mane" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ece5ef"/><stop offset=".45" stop-color="#fffefc"/><stop offset="1" stop-color="#fffefc"/></linearGradient>
<radialGradient id="face" cx=".5" cy=".42" r=".62"><stop offset="0" stop-color="#fffefc"/><stop offset=".72" stop-color="#fffdfb"/><stop offset="1" stop-color="#ebe3ee"/></radialGradient>
<linearGradient id="pink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f8cfca"/><stop offset="1" stop-color="#eda9a8"/></linearGradient>
<linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8742c"/><stop offset=".45" stop-color="#e9a43d"/><stop offset="1" stop-color="#ffdf8e"/></linearGradient>
<radialGradient id="blush"><stop offset="0" stop-color="#f3b1ae" stop-opacity=".5"/><stop offset="1" stop-color="#f3b1ae" stop-opacity="0"/></radialGradient>
<radialGradient id="shadow"><stop offset="0" stop-color="#4b3a55" stop-opacity=".34"/><stop offset="1" stop-color="#4b3a55" stop-opacity="0"/></radialGradient>
<radialGradient id="silver" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#c9ced8"/><stop offset="1" stop-color="#7f8797"/></radialGradient>
<clipPath id="eye"><path d="{EYE}"/></clipPath>
"""


def _fur(d, fill="url(#fur)"):
    return f'<path d="{d}" fill="{fill}" class="fur"/>'


def _hairs(d, opacity=0.8):
    return f'<path d="{d}" class="hair" opacity="{opacity}"/>'


def _shadow(cx, rx, ry=11):
    return f'<ellipse cx="{cx}" cy="0" rx="{rx}" ry="{ry}" fill="url(#shadow)"/>'


def tail(spines, width, seconds):
    """The first spine is the resting shape; she sweeps through the others and back."""
    frames = [brush(spine, width) for spine in spines]
    loop = []
    for frame in frames[1:]:
        loop += [frames[0], frame]
    loop.append(frames[0])
    ease = ";".join([".45 0 .55 1"] * (len(loop) - 1))
    return (
        f'<g class="still">{_fur(frames[0])}</g>'
        f'<path class="fur moving" fill="url(#fur)" d="{frames[0]}">'
        f'<animate attributeName="d" dur="{seconds}s" repeatCount="indefinite" calcMode="spline" '
        f'keySplines="{ease}" values="{";".join(loop)}"/></path>'
    )


def _ear():
    outer = [(-66, -16), (-73, -50), (-65, -89, TIP), (-39, -73), (-14, -46), (-36, -22)]
    wisps = "M-60,-24 C-63,-42 -61,-54 -55,-65 C-54,-55 -51,-50 -46,-46 C-46,-54 -43,-59 -38,-63 C-38,-52 -34,-46 -22,-40 L-40,-18Z"
    return (
        f"{_fur(soft(outer))}"
        '<path d="M-62,-32 C-67,-52 -65,-66 -61,-77 C-47,-69 -35,-58 -26,-46Z" fill="url(#pink)"/>'
        f'<path d="{wisps}" fill="#fffdfb"/>'
    )


def _eyes(eyes):
    def pair(markup, close=False):
        return (
            f'<g transform="translate(32,4)">{markup}</g>'
            f'<g transform="translate(-32,4) scale(-1,1)">{markup}</g>'
        )

    shut = pair(f'<path d="M-14,3 C-8,11.5 8,11.5 15,1" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
    if eyes == "closed":
        return shut
    # Sad eyelids fall towards the outer corners.
    droop = ""
    if eyes == "sad":
        droop = f'<path d="M-22,-13 Q0,-10 22,2 V-24 H-22Z" fill="#efe8f1"/><path d="M-22,-13 Q0,-10 22,2" fill="none" stroke="{INK}" stroke-width="2.2"/>'

    def one(x, flip):
        mirror = ' transform="scale(-1,1)"' if flip else ""
        return f"""<g transform="translate({x},4)"><g{mirror}><g clip-path="url(#eye)"><path d="{EYE}" fill="url(#iris)"/>
<g{mirror}><g class="gaze"><ellipse cx="0" cy="0" rx="9.4" ry="11" fill="#2a1b20"/><circle cx="-3.6" cy="-5" r="3.9" fill="#fff"/><circle cx="4" cy="5" r="1.9" fill="#fff" opacity=".75"/></g></g>
<path d="M-18,-4 C-10,-14 10,-16 18,-4 V-20 H-18Z" fill="#6d4320" opacity=".28"/>{droop}</g>
<path d="{LID}" fill="{INK}"/></g></g>"""

    return f'<g class="open">{one(-32, True)}{one(32, False)}</g><g class="shut">{shut}</g>'


def head(eyes="open"):
    skull = mirrored(
        [(0, -57), (-32, -52), (-60, -35), (-76, -8), (-80, 12), (-91, 30, TIP), (-75, 30), (-79, 47, TIP), (-59, 42), (-30, 50), (0, 53)]
    )
    mouth = "M0,25 V29 M-10,30 C-8,35.5 -1,35.5 0,29 C1,35.5 8,35.5 10,30"
    if eyes == "sad":
        mouth = "M0,25 V30 M-8,35 C-5,30.5 5,30.5 8,35"
    ear = _ear()
    return f"""<g class="ear">{ear}</g><g transform="scale(-1,1)"><g class="ear late">{ear}</g></g>
{_fur(soft(skull), "url(#face)")}
{_hairs("M-9,-46 q2,9 5,14 M0,-48 q0,9 0,15 M9,-46 q-2,9 -5,14")}
<ellipse cx="-42" cy="26" rx="15" ry="9" fill="url(#blush)"/><ellipse cx="42" cy="26" rx="15" ry="9" fill="url(#blush)"/>
{_eyes(eyes)}
<path d="M-23,31 C-22,42 -8,45 0,38 C8,45 22,42 23,31" fill="none" stroke="{SOFT}" stroke-width="2.4" stroke-linecap="round"/>
<path d="M-6.5,18.5 C-4,16 4,16 6.5,18.5 C6.5,22 2,25.5 0,25.5 C-2,25.5 -6.5,22 -6.5,18.5Z" fill="#ec9a9c"/><path d="M-3,18.6 q2,-1 4,-.4" stroke="#fbd5d2" stroke-width="1.5" fill="none" stroke-linecap="round"/>
<path d="{mouth}" fill="none" stroke="#8a6975" stroke-width="1.9" stroke-linecap="round"/>
<path d="M-22,28 Q-56,20 -92,22 M-22,32 Q-58,31 -90,39 M-21,36 Q-50,42 -78,55 M22,28 Q56,20 92,22 M22,32 Q58,31 90,39 M21,36 Q50,42 78,55" fill="none" stroke="#fff" stroke-width="2.2" opacity=".55"/>
<path d="M-22,28 Q-56,20 -92,22 M-22,32 Q-58,31 -90,39 M-21,36 Q-50,42 -78,55 M22,28 Q56,20 92,22 M22,32 Q58,31 90,39 M21,36 Q50,42 78,55" fill="none" stroke="#8d7d92" stroke-width=".9" opacity=".8"/>"""


def _mane():
    """Her ruff, with the collar sunk into it and the bell hanging from its ring."""
    ruff = mirrored(
        [(0, -196), (-52, -182), (-76, -156), (-81, -134), (-69, -120, TIP), (-73, -103), (-62, -90), (-48, -95, TIP), (-46, -77), (-34, -68), (-21, -79, TIP), (-15, -61), (0, -52)]
    )
    band = "M-62,-164 C-44,-134 44,-134 62,-164"
    return f"""{_fur(soft(ruff), "url(#mane)")}
{_hairs("M-52,-128 q0,10 -4,17 M-34,-120 q1,11 -2,20 M-15,-112 q2,11 1,20 M52,-128 q0,10 4,17 M34,-120 q-1,11 2,20 M15,-112 q-2,11 -1,20")}
<path d="{band}" fill="none" stroke="#5d5590" stroke-width="11"/><path d="{band}" fill="none" stroke="#8a80c2" stroke-width="8.6"/>
<path d="{band}" transform="translate(0,-2)" fill="none" stroke="#b3abdf" stroke-width="1.6"/>
<g transform="translate(0,-138)"><g class="bell"><circle cy="1.5" r="4" fill="none" stroke="#767d8c" stroke-width="2"/>
<circle cy="13" r="9.5" fill="url(#silver)" stroke="#767d8c" stroke-width="1"/><path d="M-9.2,14 H9.2 M0,15 V20.5" stroke="#5d6473" stroke-width="1.6" stroke-linecap="round"/><circle cy="15.5" r="1.9" fill="#5d6473"/></g></g>"""


def _toes(x, y=0):
    return f'<path d="M{x - 6},{y - 1} q-1,-5 0,-8 M{x + 5},{y - 1} q1,-5 0,-8" fill="none" stroke="{EDGE}" stroke-width="1.7" stroke-linecap="round"/>'


def sitting():
    body = mirrored([(0, -170), (-42, -152), (-64, -116), (-82, -82), (-99, -48), (-102, -20), (-86, -2), (-46, 0), (0, 0)])
    leg = [(-22, -108), (-40, -90), (-40, -55), (-39, -27), (-46, -11), (-37, 1), (-20, 2), (-5, 1), (-1, -11), (-5, -32), (-4, -90)]
    foot = [(-44, -14), (-62, -22), (-84, -17), (-94, -5), (-74, 2), (-46, 1)]
    limb = f"{_fur(soft(leg))}{_toes(-21)}"
    haunch = f"{_fur(soft(foot))}{_toes(-74)}"
    return f"""{_shadow(20, 160)}
{tail([[(60, -16), (150, 10), (206, -44), (178, -150)], [(60, -16), (156, 14), (232, -30), (226, -136)], [(60, -16), (146, 8), (178, -62), (128, -148)]], 31, 7)}
<g class="breathe">{_fur(soft(body))}{_hairs("M-66,-82 C-78,-62 -82,-44 -78,-30 M66,-82 C78,-62 82,-44 78,-30 M-90,-34 q-1,9 3,16 M90,-34 q1,9 -3,16")}
{haunch}<g transform="scale(-1,1)">{haunch}</g>
<path d="M-34,-90 H34 L30,-4 H-30Z" fill="#ebe4ef"/>
<g transform="scale(-1,1)">{limb}</g><g class="paw">{limb}</g>
{_mane()}</g>
<g transform="translate(0,-203) scale(1.12)"><g class="nod">{head()}</g></g>"""


def lounging():
    """Stretched across the keyboard, exactly as photographed: kaj korte dicchena."""
    body = [(-104, -128), (-120, -84), (-116, -36), (-98, -2), (0, 0), (120, 0), (180, -4), (203, -40), (187, -80), (130, -102), (60, -100), (0, -108), (-40, -136)]
    leg = [(-60, -46), (-118, -45), (-162, -42), (-192, -36), (-203, -21), (-188, -9), (-150, -8), (-100, -4), (-50, -4)]
    near = [(-50, -36), (-100, -34), (-140, -31), (-166, -26), (-175, -11), (-160, 1), (-120, 1), (-50, 0)]
    haunch = "M104,-4 C84,-36 104,-78 150,-80"
    return f"""{_shadow(20, 230)}
{tail([[(178, -26), (246, -10), (262, -70), (222, -126)], [(178, -26), (252, -4), (286, -52), (268, -116)], [(178, -26), (240, -14), (236, -84), (184, -128)]], 28, 5)}
<g class="breathe">{_fur(soft(body))}{_hairs(haunch + " M20,-84 q8,8 18,10 M52,-78 q8,8 18,10 M74,-52 q8,7 16,8 M168,-58 q8,8 9,18")}
<path d="M96,1 C92,-16 120,-20 142,-16 C154,-13 154,1 146,1Z" fill="#fffdfb" class="fur"/>{_toes(108)}
<g class="tap">{_fur(soft(leg))}{_toes(-186, -11)}</g><g class="tap late">{_fur(soft(near))}{_toes(-159)}</g>
<g transform="translate(-76,19)">{_mane()}</g></g>
<g transform="translate(-76,-184) scale(1.06)"><g class="nod">{head()}</g></g>"""


def starving():
    """Flat out, chin on the sill, tail hung over the edge."""
    body = [(-20, -40), (10, -92), (70, -108), (130, -99), (178, -64), (193, -20), (170, 0), (60, 0), (0, 0)]
    paw = [(-46, -37), (-88, -36), (-114, -27), (-124, -9), (-108, 2), (-68, 2), (-44, -2)]
    limb = f"{_fur(soft(paw))}{_toes(-107)}"
    return f"""{_shadow(30, 200)}
<g class="breathe sigh">{_fur(soft(body))}{_hairs("M100,-4 C82,-32 100,-66 138,-68 M84,-88 q9,7 19,8 M118,-86 q9,7 17,11")}
<path d="M92,1 C88,-16 116,-20 138,-16 C150,-13 150,1 142,1Z" fill="#fffdfb" class="fur"/>{_toes(104)}</g>
{tail([[(168, -20), (216, -26), (208, 20), (204, 58)], [(168, -20), (218, -26), (222, 20), (232, 52)], [(168, -20), (214, -26), (196, 20), (182, 56)]], 19, 6)}
{limb}<g transform="scale(-1,1)">{limb}</g>
<g transform="translate(0,-49)">{head("sad")}</g>"""


def sleeping():
    """Curled up with the brush of her tail pulled round to her nose."""
    body = [(-122, -30), (-106, -80), (-40, -118), (30, -125), (102, -104), (148, -56), (146, -12), (112, 0), (0, 0), (-92, 0)]
    return f"""{_shadow(10, 180)}
<g class="breathe sigh">{_fur(soft(body))}{_hairs("M50,-30 C36,-62 62,-92 104,-84 M22,-104 q9,6 14,14 M46,-108 q9,6 14,13")}</g>
<g transform="translate(-54,-52) rotate(-8)">{head("closed")}</g>
{tail([[(132, -44), (156, 4), (40, -16), (-40, -13)], [(132, -44), (156, 4), (44, -18), (-36, -21)]], 21, 6)}"""
