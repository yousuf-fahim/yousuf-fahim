"""Ira, a white Turkish Angora, drawn from her photos: round face, short wide-set
ears, a mane, thick paws, a brush of a tail, and the silver bell from her kitten days.

Every pose is drawn around its own origin: x=0 is her centre and y=0 is the
surface she is on, with negative y going up.
"""

from .fur import brush, fluff, mirrored, strands

EDGE = "#a596ad"
SOFT = "#d9d0e0"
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


def tail(spines, width, seconds, locks=34):
    """The first spine is the resting shape; she sweeps through the others and back."""
    frames = [brush(spine, width, locks) for spine in spines]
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
    outer = [(-64, -18, 2), (-70, -52, 3), (-62, -88, 1), (-40, -74, 2), (-16, -48, 1), (-36, -24, 0)]
    wisps = "M-58,-26 Q-60,-50 -53,-66 Q-51,-54 -47,-48 Q-45,-58 -40,-64 Q-40,-52 -36,-47 Q-33,-52 -29,-54 Q-29,-44 -22,-38 L-40,-20Z"
    return (
        f"{_fur(fluff(outer, 18, 3))}"
        '<path d="M-61,-34 C-65,-54 -63,-68 -59,-77 C-46,-69 -34,-57 -26,-46Z" fill="url(#pink)"/>'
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
        [(0, -53, 2), (-32, -50, 3), (-61, -32, 4), (-77, -4, 6), (-80, 20, 11), (-62, 40, 11), (-30, 49, 5), (0, 51, 2)]
    )
    mouth = "M0,25 V29 M-10,30 C-8,35.5 -1,35.5 0,29 C1,35.5 8,35.5 10,30"
    if eyes == "sad":
        mouth = "M0,25 V30 M-8,35 C-5,30.5 5,30.5 8,35"
    ear = _ear()
    return f"""<g class="ear">{ear}</g><g transform="scale(-1,1)"><g class="ear late">{ear}</g></g>
{_fur(fluff(skull, 46, 8), "url(#face)")}
{_hairs("M-9,-46 q2,9 5,14 M0,-48 q0,9 0,15 M9,-46 q-2,9 -5,14 M-60,10 q-3,10 -9,16 M-52,24 q-3,8 -9,13 M60,10 q3,10 9,16 M52,24 q3,8 9,13")}
<ellipse cx="-42" cy="26" rx="15" ry="9" fill="url(#blush)"/><ellipse cx="42" cy="26" rx="15" ry="9" fill="url(#blush)"/>
{_eyes(eyes)}
<path d="M-23,31 C-22,42 -8,45 0,38 C8,45 22,42 23,31" fill="none" stroke="{SOFT}" stroke-width="2.4" stroke-linecap="round"/>
<path d="M-6.5,18.5 C-4,16 4,16 6.5,18.5 C6.5,22 2,25.5 0,25.5 C-2,25.5 -6.5,22 -6.5,18.5Z" fill="#ec9a9c"/><path d="M-3,18.6 q2,-1 4,-.4" stroke="#fbd5d2" stroke-width="1.5" fill="none" stroke-linecap="round"/>
<path d="{mouth}" fill="none" stroke="#8a6975" stroke-width="1.9" stroke-linecap="round"/>
<path d="M-22,28 Q-56,20 -92,22 M-22,32 Q-58,31 -90,39 M-21,36 Q-50,42 -78,55 M22,28 Q56,20 92,22 M22,32 Q58,31 90,39 M21,36 Q50,42 78,55" fill="none" stroke="#fff" stroke-width="2.2" opacity=".55"/>
<path d="M-22,28 Q-56,20 -92,22 M-22,32 Q-58,31 -90,39 M-21,36 Q-50,42 -78,55 M22,28 Q56,20 92,22 M22,32 Q58,31 90,39 M21,36 Q50,42 78,55" fill="none" stroke="#8d7d92" stroke-width=".9" opacity=".8"/>"""


def _bell(x, y):
    return f"""<g transform="translate({x},{y})"><g class="bell"><circle cx="0" cy="8" r="8.5" fill="url(#silver)" stroke="#767d8c" stroke-width="1"/>
<path d="M-8.3,9 H8.3 M0,10 V15" stroke="#5d6473" stroke-width="1.5" stroke-linecap="round"/><circle cx="0" cy="10.5" r="1.7" fill="#5d6473"/></g></g>"""


def _toes(x, y=0):
    return f'<path d="M{x - 6},{y - 1} q-1,-5 0,-8 M{x + 5},{y - 1} q1,-5 0,-8" fill="none" stroke="{EDGE}" stroke-width="1.7" stroke-linecap="round"/>'


def sitting():
    body = mirrored(
        [(0, -170, 0), (-40, -155, 4), (-62, -118, 9), (-80, -84, 10), (-98, -48, 10), (-100, -20, 8), (-84, -2, 3), (-46, 0, 0), (0, 0, 0)]
    )
    leg = [(-22, -108, 0), (-40, -92, 0), (-39, -58, 6), (-37, -26, 6), (-43, -11, 2), (-37, 0, 0), (-20, 2, 0), (-4, 0, 0), (-1, -12, 1), (-5, -32, 3), (-4, -92, 0)]
    mane = mirrored([(0, -196, 0), (-54, -178, 5), (-72, -150, 13), (-62, -120, 17), (-36, -96, 18), (0, -80, 22)])
    foot = [(-44, -14, 1), (-62, -21, 3), (-84, -15, 2), (-92, -4, 0), (-72, 2, 0), (-46, 1, 0)]
    limb = f"{_fur(fluff(leg, 30, 4))}{_toes(-21)}{_hairs('M-28,-60 q-2,12 -1,20 M-16,-48 q1,10 0,18 M-26,-30 q-1,6 0,10')}"
    haunch = f"{_fur(fluff(foot, 14, 6))}{_toes(-72)}"
    return f"""{_shadow(20, 160)}
{tail([[(60, -16), (150, 10), (206, -44), (178, -142)], [(60, -16), (156, 14), (232, -30), (226, -128)], [(60, -16), (146, 8), (178, -62), (128, -140)]], 31, 7)}
<g class="breathe">{_fur(fluff(body, 58, 2))}{_hairs(strands((-72, -52, 20, 36), 12, 15, 3) + strands((72, -52, 20, 36), 12, 15, 4))}
{haunch}<g transform="scale(-1,1)">{haunch}</g>
<path d="M-34,-90 H34 L30,-4 H-30Z" fill="#ebe4ef"/>
<g transform="scale(-1,1)">{limb}</g><g class="paw">{limb}</g>
{_fur(fluff(mane, 38, 7), "url(#mane)")}{_hairs(strands((0, -122, 44, 26), 24, 19, 9))}{_bell(0, -141)}</g>
<g transform="translate(0,-203) scale(1.12)"><g class="nod">{head()}</g></g>"""


def lounging():
    """Stretched across the keyboard, exactly as photographed: kaj korte dicchena."""
    body = [(-104, -128, 5), (-122, -84, 11), (-116, -36, 9), (-98, -2, 2), (0, 0, 0), (120, 0, 0), (180, -6, 3), (200, -42, 9), (184, -80, 8), (130, -100, 6), (60, -100, 7), (0, -110, 7), (-40, -136, 4)]
    leg = [(-60, -44, 3), (-118, -44, 6), (-162, -40, 5), (-190, -34, 2), (-200, -20, 0), (-188, -9, 0), (-150, -8, 3), (-100, -4, 4), (-50, -4, 0)]
    near = [(-50, -34, 2), (-100, -32, 6), (-140, -29, 4), (-164, -24, 2), (-172, -10, 0), (-160, 0, 0), (-120, 1, 2), (-50, 0, 0)]
    mane = [(-76, -184, 0), (-128, -164, 5), (-144, -134, 13), (-134, -98, 17), (-108, -70, 18), (-74, -58, 20), (-40, -72, 18), (-14, -102, 16), (-8, -138, 12), (-24, -166, 5)]
    haunch = "M104,-4 C84,-36 104,-78 150,-80"
    return f"""{_shadow(20, 230)}
{tail([[(178, -26), (246, -10), (262, -70), (222, -126)], [(178, -26), (252, -4), (286, -52), (268, -116)], [(178, -26), (240, -14), (236, -84), (184, -128)]], 28, 5)}
<g class="breathe">{_fur(fluff(body, 66, 2))}{_hairs(strands((60, -60, 100, 32), 34, 17, 3) + haunch)}
<path d="M96,1 C92,-16 120,-20 142,-16 C154,-13 154,1 146,1Z" fill="#fffdfb" class="fur"/>{_toes(108)}
<g class="tap">{_fur(fluff(leg, 30, 4))}{_toes(-186, -11)}</g><g class="tap late">{_fur(fluff(near, 28, 5))}{_toes(-159)}</g>
{_fur(fluff(mane, 40, 7), "url(#mane)")}{_hairs(strands((-76, -102, 42, 26), 24, 19, 9))}{_bell(-76, -126)}</g>
<g transform="translate(-76,-184) scale(1.06)"><g class="nod">{head()}</g></g>"""


def starving():
    """Flat out, chin on the sill, tail hung over the edge."""
    body = [(-20, -40, 0), (10, -92, 6), (70, -106, 8), (130, -96, 8), (178, -60, 10), (190, -20, 8), (170, 0, 2), (60, 0, 0), (0, 0, 0)]
    paw = [(-46, -36, 2), (-88, -35, 5), (-114, -25, 3), (-122, -8, 0), (-108, 2, 0), (-68, 2, 2), (-44, -2, 0)]
    limb = f"{_fur(fluff(paw, 22, 4))}{_toes(-107)}"
    return f"""{_shadow(30, 200)}
<g class="breathe sigh">{_fur(fluff(body, 48, 2))}{_hairs(strands((108, -58, 56, 30), 24, 17, 3) + "M100,-4 C82,-32 100,-66 138,-68")}
<path d="M92,1 C88,-16 116,-20 138,-16 C150,-13 150,1 142,1Z" fill="#fffdfb" class="fur"/>{_toes(104)}</g>
{tail([[(168, -20), (216, -26), (208, 20), (204, 58)], [(168, -20), (218, -26), (222, 20), (232, 52)], [(168, -20), (214, -26), (196, 20), (182, 56)]], 19, 6, 26)}
{limb}<g transform="scale(-1,1)">{limb}</g>
<g transform="translate(0,-49)">{head("sad")}</g>"""


def sleeping():
    """Curled up with the brush of her tail pulled round to her nose."""
    body = [(-120, -30, 8), (-104, -80, 9), (-40, -116, 8), (30, -122, 8), (102, -100, 9), (146, -52, 10), (142, -12, 6), (112, 0, 0), (0, 0, 0), (-92, 0, 0)]
    return f"""{_shadow(10, 180)}
<g class="breathe sigh">{_fur(fluff(body, 60, 2))}{_hairs(strands((66, -72, 60, 30), 30, 17, 3) + "M50,-30 C36,-62 62,-92 104,-84")}</g>
<g transform="translate(-54,-52) rotate(-8)">{head("closed")}</g>
{tail([[(132, -44), (156, 4), (40, -16), (-40, -13)], [(132, -44), (156, 4), (44, -18), (-36, -21)]], 21, 6)}"""
