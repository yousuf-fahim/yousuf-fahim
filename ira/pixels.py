"""Pixel drawing: a picture is a dict of (x, y) -> "#rrggbb", turned into SVG paths."""

import re

# Classic 5x7 lettering, one hex byte per column, lowest bit at the top.
_GLYPHS = """
! 5F|' 0807|( 1C2241|) 41221C|, 807030|- 08080808|. 6060|/ 2010080402|: 14|? 0201590906
0 3E5149453E|1 427F40|2 7249494946|3 2141494D33|4 1814127F10|5 2745454539|6 3C4A494931|7 4121110907|8 3649494936|9 464949291E
A 7C1211127C|B 7F49494936|C 3E41414122|D 7F4141413E|E 7F49494941|F 7F09090901|G 3E41415173|H 7F0808087F|I 417F41|J 2040413F01
K 7F08142241|L 7F40404040|M 7F021C027F|N 7F0408107F|O 3E4141413E|P 7F09090906|Q 3E4151215E|R 7F09192946|S 2649494932|T 01017F0101
U 3F4040403F|V 1F2040201F|W 3F4038403F|X 6314081463|Y 0304780403|Z 6159494D43
a 2054547840|b 7F28444438|c 3844444428|d 384444287F|e 3854545418|f 087E0902|g 18A4A49C78|h 7F08040478|i 447D40|j 2040403D|k 7F102844
l 417F40|m 7C04780478|n 7C08040478|o 3844444438|p FC18242418|q 18242418FC|r 7C080404|s 4854545424|t 04043F4424|u 3C4040207C
v 1C2040201C|w 3C4030403C|x 4428102844|y 4C9090907C|z 4464544C44|° 06090906
"""
FONT = {
    entry[0]: bytes.fromhex(entry[2:]) for entry in re.split(r"[|\n]", _GLYPHS.strip())
}
SPACE = 3


def to_paths(pixels):
    """One path per colour, with neighbouring pixels in a row merged.

    Each run is a hair oversized so no gaps show when the drawing is scaled.
    """
    runs = {}
    for (x, y), colour in sorted(pixels.items(), key=lambda item: (item[0][1], item[0][0])):
        row = runs.setdefault(colour, [])
        if row and row[-1][1] == y and row[-1][0] + row[-1][2] == x:
            row[-1][2] += 1
        else:
            row.append([x, y, 1])
    return "".join(
        f'<path fill="{colour}" d="{"".join(f"M{x} {y}h{w}.06v1.06h-{w}.06z" for x, y, w in row)}"/>'
        for colour, row in runs.items()
    )


def stamp(rows, x, y, colours):
    """Pixels for a small picture written as text; spaces are transparent."""
    return {
        (x + i, y + j): colours[key]
        for j, row in enumerate(rows)
        for i, key in enumerate(row)
        if key != " "
    }


def box(x, y, width, height, colour):
    return {(i, j): colour for i in range(x, x + width) for j in range(y, y + height)}


def disc(cx, cy, radius, colour):
    reach = range(-int(radius) - 1, int(radius) + 2)
    return {(cx + i, cy + j): colour for i in reach for j in reach if i * i + j * j <= radius * radius}


def text_width(text):
    return sum(len(FONT.get(c, FONT["?"])) + 1 if c != " " else SPACE for c in text) - 1


def write(text, colour):
    out, x = {}, 0
    for char in text:
        if char == " ":
            x += SPACE
            continue
        for column in FONT.get(char, FONT["?"]):
            for y in range(8):
                if column >> y & 1:
                    out[x, y] = colour
            x += 1
        x += 1
    return out


def wrap(text, width):
    """Break text into as few lines as fit, evenly enough to leave no stray last word."""
    if "\n" in text:
        return [line for part in text.split("\n") for line in wrap(part, width)]
    lines = _fill(text, width)
    while len(lines) > 1:
        width -= 4
        tighter = _fill(text, width)
        if len(tighter) > len(lines) or max(map(text_width, tighter)) > width:
            break
        lines = tighter
    return lines


def _fill(text, width):
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        if lines[-1] and text_width(longer) > width:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines
