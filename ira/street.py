"""Everyone else in Ira's window: birds, a kite, a rickshaw, lights and a gecko on the frame."""

from .pixels import box, disc, stamp, to_paths

CROW = [
    "  ###      ",
    "##e###     ",
    "  #ggg##   ",
    "   gggg### ",
    "   ########",
    "    ##### #",
    "     # #   ",
]
CROW_CAWS = [
    "# ##       ",
    " #e###     ",
    "# #ggg##   ",
    "   gggg### ",
    "   ########",
    "    ##### #",
    "     # #   ",
]
DOYEL = [  # the magpie-robin, Bangladesh's national bird
    "        # ",
    " ###   ## ",
    "##e## ##  ",
    " ###ww##  ",
    "  ##ww#   ",
    "   www    ",
    "    # #   ",
]
DOYEL_BOBS = [
    "          ",
    " ###      ",
    "##e## ####",
    " ###ww### ",
    "  ##ww#   ",
    "   www    ",
    "    # #   ",
]
SPARROW = ["  bb  ", "ybebb ", " wwbbb", "  wbb ", "  # # "]
SPARROW_PECKS = ["      ", "   bbb", " bbbb ", "yebww ", "  # # "]
FEATHERS = {"#": "#2c2a3a", "g": "#7d7f92", "e": "#f6ecdc", "w": "#fbfcfa", "b": "#9a6a48", "y": "#d9a05a"}

RICKSHAW = [
    "     rrrrrrr         ",
    "   rryryryryrr       ",
    "  rrrrrrrrrrrrr  hh  ",
    "  g    g     g   ss  ",
    "  g    g        bbb  ",
    "  gpppppp      bbbss ",
    "  guuuuuu      bb  # ",
    "  ggggggggg   ##lll# ",
    "  tyttyttyt   #  l ##",
    "   ttttttt#######l # ",
]
PAINT = {
    "r": "#d84f4a", "y": "#f7cf5a", "g": "#2f8f6b", "h": "#3a2c30", "s": "#a8714e", "b": "#f0ead8",
    "p": "#e889a8", "u": "#4b6fc0", "#": "#40384c", "l": "#5672a8", "t": "#7a3f98",
}  # fmt: skip

STYLE = """
.pose{animation:pose 7s step-end infinite}
.other{opacity:0;animation:other 7s step-end infinite}
.hop{animation:hop 11s step-end infinite}
.ride{animation:ride 48s linear infinite}
.bump{animation:bump .5s step-end infinite}
.kite{animation:kite 9s steps(12) infinite alternate}
.flock{animation:flock 38s linear infinite}
.lamp{animation:lamp 1s step-end backwards}
.crawl{animation:crawl 26s step-end infinite}
@keyframes pose{0%{opacity:1}42%{opacity:0}50%{opacity:1}56%{opacity:0}64%{opacity:1}}
@keyframes other{0%{opacity:0}42%{opacity:1}50%{opacity:0}56%{opacity:1}64%{opacity:0}}
@keyframes hop{0%{transform:none}30%{transform:translate(1px,-2px)}31.5%{transform:translate(3px,0)}70%{transform:translate(2px,-2px)}71.5%{transform:none}}
@keyframes ride{0%{transform:translateX(-26px)}62%,100%{transform:translateX(176px)}}
@keyframes bump{50%{transform:translateY(-1px)}}
@keyframes kite{0%{transform:none}35%{transform:translate(5px,-3px)}70%{transform:translate(2px,3px)}100%{transform:translate(8px,-1px)}}
@keyframes flock{0%{transform:translate(172px,8px)}70%,100%{transform:translate(-40px,-6px)}}
@keyframes lamp{from{opacity:0}}
@keyframes crawl{0%{transform:none}22%{transform:translateY(-1px)}23%{transform:translateY(-3px)}24%{transform:translateY(-6px)}60%{transform:translateY(-7px)}61%{transform:translateY(-10px)}85%{transform:translateY(-6px)}86%{transform:translateY(-3px)}}
"""


def _wire_y(x):
    """The cable over the street sags a little in the middle."""
    return round(34 - 4 * ((x - 122) / 47) ** 2)


def _bird(still, moving, x, delay, hops=False):
    y = _wire_y(x + 5) - len(still)
    poses = f'<g class="pose" style="animation-delay:-{delay}s">{to_paths(stamp(still, x, y, FEATHERS))}</g>'
    poses += f'<g class="other" style="animation-delay:-{delay}s">{to_paths(stamp(moving, x, y, FEATHERS))}</g>'
    return f'<g class="hop">{poses}</g>' if hops else poses


def _wire(colour, birds):
    out = to_paths({(x, _wire_y(x)): colour for x in range(75, 169)})
    if birds:
        out += _bird(CROW, CROW_CAWS, 84, 0)
        out += _bird(DOYEL, DOYEL_BOBS, 141, 2.5)
        out += _bird(SPARROW, SPARROW_PECKS, 156, 4, hops=True)
    return f'<g class="wire">{out}</g>'


def _rickshaw():
    pixels = {}
    for cx in (6, 20):
        wheel = disc(cx, 11, 3.3, PAINT["#"])
        for spot in disc(cx, 11, 2.2, ""):
            wheel.pop(spot, None)
        pixels.update(wheel)
        pixels[cx, 11] = PAINT["#"]
    pixels.update(stamp(RICKSHAW, 0, 0, PAINT))
    return f'<g class="ride"><g transform="translate(0,66)"><g class="bump">{to_paths(pixels)}</g></g></g>'


def _kite():
    pixels = {}
    for i in range(-4, 5):
        for j in range(-4 + abs(i), 5 - abs(i)):
            pixels[60 + i, 20 + j] = "#e2574c" if (i < 0) == (j < 0) else "#f9d25c"
    for i, (x, y) in enumerate(((60, 25), (61, 26), (60, 27), (59, 28), (60, 29))):
        pixels[x, y] = "#e2574c" if i % 2 else "#f9d25c"
    string = {(60 - round(8 * (i / 34) ** 2), 20 + i): "#fbfcfa" for i in range(10, 36)}
    return f'<g class="kite"><g opacity=".6">{to_paths(string)}</g>{to_paths(pixels)}</g>'


def _flock():
    up, down = ["#   #", " # # ", "  #  "], ["     ", " ### ", "#   #"]
    wings = [{}, {}]
    for i, (x, y) in enumerate(((0, 16), (9, 12), (10, 21), (19, 9), (21, 25))):
        for pixels, rows in zip(wings, (up, down) if i % 2 else (down, up)):
            pixels.update(stamp(rows, x, y, FEATHERS))
    return f'<g class="flock"><g class="flap">{to_paths(wings[0])}</g><g class="flop">{to_paths(wings[1])}</g></g>'


def gecko():
    """A tiktiki on the middle bar of the window, clear of the wire outside."""
    rows = ["  ##  ", " #### ", "# ## #", " #### ", "  ##  ", " #### ", "# ## #", "  ##  ", "  #   ", "  #   ", "   #  ", "    # "]
    return f'<g class="crawl">{to_paths(stamp(rows, 71, 46, {"#": "#9a7648"}))}</g>'


def lamps():
    """Windows across the road, coming on one after another."""
    places = ((22, 65), (77, 70), (137, 67), (51, 69), (156, 71), (27, 65), (142, 67), (120, 72), (22, 70), (81, 70), (137, 72))
    return "".join(
        f'<g class="lamp" style="animation-delay:{1 + i * 1.7:.1f}s">{to_paths(box(x, y, 2, 3, "#f3c776"))}</g>'
        for i, (x, y) in enumerate(places)
    )


def life(phase, hour, kind, colour):
    """Whoever is out at this hour in this weather."""
    dry = kind in ("clear", "cloudy", "overcast")
    out = ""
    if phase != "night" and kind != "storm":
        out += _rickshaw()
    out += _wire(colour, birds=dry and phase != "night")
    if dry and 14 <= hour < 17:
        out += _kite()
    if dry and phase == "dusk":
        out += _flock()
    return out
