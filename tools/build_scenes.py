"""Rebuild ira/scenes/ from the free sample of ToffeeCraft's "Cat Pack - Pochi".

    pip install pillow
    python tools/build_scenes.py path/to/RetroCatsFree.png.zip

The sample may be edited but not redistributed, so it is not in this repository:
download it from https://toffeecraft.itch.io/cat-retro. Only the finished scenes are
committed. This script recolours three poses as Ira, reworks one of them into new
positions (sitting, grooming, playing, watching the window), and adds her plumed tail,
amber eyes, collar, bell, cushion, keyboard and window.
"""

import colorsys
import io
import sys
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parents[1]))
from ira.pixels import box, disc, stamp, to_paths  # noqa: E402

INK, WHITE, SHADE, DEEP = "#54465e", "#fffefc", "#ece5f1", "#d6cbe1"
PINK, BLUSH, ROSE, AMBER = "#f5b0b4", "#fbd4d6", "#d66e7c", "#f2a630"
KEY = {
    "#": INK, ".": WHITE, "l": SHADE, "p": PINK, "r": ROSE, "A": AMBER, "h": "#ec788c",
    "u": "#8678cc", "d": "#6458a8", "s": "#e2e8f2", "g": "#8c94a6",
    "1": "#96522a", "2": "#e4a05c", "3": "#c4763a",
}  # fmt: skip
EYES = {
    "open": [" ## ", "#.##", "####", "AAAA"],
    "shut": ["    ", "    ", "####", "    "],
    "happy": ["    ", " ## ", "#  #", "    "],
}
MOUTH = ["# # #", " # # "]
FLOOR = 84  # where she sits, in scene pixels


def sample(sheet, column, row, kind):
    """One 64x64 frame with its colours swapped for Ira's."""
    out = {}
    for x in range(64):
        for y in range(64):
            r, g, b, a = sheet.getpixel((column * 64 + x, row * 64 + y))
            if a < 40:
                continue
            hue, sat, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            hue *= 360
            pinkish = hue < 16 or hue > 325
            if kind == "sit" and 200 < hue < 235 and sat > 0.45:
                colour = WHITE  # blue eyes, redrawn later
            elif 195 < hue < 235 and sat > 0.3 and val > 0.6:
                colour = f"#{r:02x}{g:02x}{b:02x}"  # tears
            elif val < (0.2 if kind == "sleep" else 0.3):
                colour = INK
            elif pinkish and sat > 0.32:
                colour = PINK if val > 0.6 else ROSE
            elif (hue < 20 or hue > 325) and sat > 0.05 and val > 0.9:
                colour = BLUSH
            elif kind == "sleep" and val < 0.6:
                colour = WHITE if val > 0.335 else SHADE
            elif kind == "cry" and sat > 0.2:
                colour = WHITE if val > 0.77 else SHADE
            elif kind == "sit":
                colour = WHITE if val > 0.9 else SHADE if val > 0.84 else DEEP
            else:
                colour = WHITE if val > 0.94 else SHADE
            out[x, y] = colour
    return out


def islands(pixels):
    """Connected groups of pixels, smallest first."""
    left, groups = set(pixels), []
    while left:
        group = stack = [left.pop()]
        group = set(group)
        while stack:
            x, y = stack.pop()
            for near in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if near in left:
                    left.remove(near)
                    group.add(near)
                    stack.append(near)
        groups.append(group)
    return sorted(groups, key=len)


def largest(pixels):
    return {k: pixels[k] for k in islands(pixels)[-1]}


def plume(pixels, left, top, sway, floor):
    """Fatten the tail into an Angora's brush and lean it, behind her body."""
    tail = {k for k in pixels if k[0] >= left and k[1] >= top}
    core = {k for k in tail if pixels[k] != INK}
    body = {k: c for k, c in pixels.items() if k not in tail}
    tip = min(y for _, y in core)
    fur = set()
    for x, y in core:
        height = (floor - y) / (floor - tip)
        lean = round(sway * height * height)
        reach = 1 + (height > 0.25) + (height > 0.55)
        for dx in range(-1, reach + 1):
            for dy in range(-(2 if height > 0.8 else 1), 1):
                fur.add((x + lean + dx, min(y + dy, floor - 1)))
    out = {(x + i, y + j): INK for x, y in fur for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    for x, y in fur:
        edge = (x + 1, y) not in fur or (x + 2, y) not in fur or y > floor - 4
        out[x, y] = SHADE if edge else WHITE
    for y in range(tip + 3, floor - 6, 5):  # flicks of fur down the outer edge
        edge = max((x for x, row in fur if row == y), default=None)
        if edge is not None:
            out.update({(edge + 1, y): SHADE, (edge + 2, y): INK, (edge + 1, y + 1): INK})
    return {**out, **body}


def face(pixels, eyes, glance=0):
    for left in (16, 27):
        pixels.update(box(left, 30, 4, 4, WHITE))
        pixels.update(stamp(EYES[eyes], left - glance, 30, KEY))
    pixels[23, 33] = ROSE


def eating(sheet, frame):
    out = largest(sample(sheet, 0, 1, "sit"))
    face(out, "happy")
    for (x, y), colour in list(out.items()):
        if 34 < y < 38 and 19 < x < 27 and colour not in (INK, WHITE, SHADE, BLUSH):
            out[x, y] = WHITE
    out.update(stamp(["#rrr#"], 21, 35, KEY) if frame % 2 else stamp(["#   #", " ### "], 21, 34, KEY))
    out.update(stamp([" 23 ", "3231", "1331", "   1"], 21, 36, KEY))
    out = plume(out, 40, 41, SWAY[frame % 8] * 2 - 3, 62)
    out.update(stamp([" h h ", "hhhhh", "hhhhh", " hhh ", "  h  "], 38, 8 - frame % 4, KEY))
    return out


def seated(sheet):
    """Sitting up, no face yet: a chest, collar and front legs replace the raised paws."""
    out = largest(sample(sheet, 0, 1, "sit"))
    for y in range(35, 38):
        for x in range(15, 34):
            if out.get((x, y), BLUSH) != BLUSH:
                out[x, y] = WHITE
    for y in range(38, 50):
        for x in range(12, 17):
            out.pop((x, y), None)
    for y, left, right in ((38, 15, 34), (39, 16, 33)):
        out.update(box(left, y, right - left + 1, 1, WHITE))
        out[left, y] = out[right, y] = INK
    out.update(box(17, 40, 16, 1, INK))
    for y in range(41, 53):
        right = 33 if y < 43 else 34 if y < 46 else 35
        for x in range(16, 40):
            out.pop((x, y), None)
        left = 17 if y < 46 else 16
        out.update(box(left, y, right - left, 1, WHITE))
        out.update({(left, y): INK, (right, y): INK, (right - 1, y): SHADE, (right - 2, y): SHADE})
    for x in (18, 23, 28):
        out.update(box(x, 53, 1, 10, INK))
    for x in (19, 24):
        out.update(box(x, 53, 4, 8, WHITE))
        out.update(box(x, 61, 4, 2, SHADE))
    out.update(box(18, 41, 15, 1, KEY["u"]))
    out.update(box(18, 42, 15, 1, KEY["d"]))
    out.update(stamp(["l         l", " l       l ", "  l     l  ", "           ", "   l l     ", "    l      "], 19, 45, KEY))
    out.update(stamp([" ss ", "ssgs", "s##s", " gg "], 22, 42, KEY))
    return out


def with_tail(pixels, frame):
    return plume(pixels, 40, 41, SWAY[frame % 8] * 2 - 3, 62)


def limb(*joints):
    """A raised front leg through these points, left open where it joins the body."""
    path = []
    for (x0, y0), (x1, y1) in zip(joints, joints[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0))
        path += [(round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps)) for i in range(steps + 1)]
    fur = {}
    for i, (x, y) in enumerate(path):
        fur.update(disc(x, y, 2.3 if i < len(path) - 3 else 2.9, WHITE))
    (x0, y0), (x1, y1) = path[0], path[-1]
    out = {}
    for x, y in fur:
        for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if near not in fur and (near[0] - x0) ** 2 + (near[1] - y0) ** 2 > 10:
                out[near] = INK
    out.update(fur)
    out.update({(x1 + 2, y1 + i): SHADE for i in (0, 1)})
    return out


def three_legged(sheet):
    """Seated with the left front paw off the ground."""
    out = seated(sheet)
    out.update(box(18, 53, 5, 9, WHITE))
    out.update(box(18, 60, 5, 2, SHADE))
    return out


def sitting(sheet, frame):
    out = seated(sheet)
    face(out, "shut" if frame == 13 else "open", glance=frame < 8)
    out.update(stamp(MOUTH, 21, 34, KEY))
    return with_tail(out, frame)


def grooming(sheet, frame):
    """Licks a paw, then washes behind her ear with it."""
    out = three_legged(sheet)
    face(out, "happy")
    if frame < 9:
        out.update(limb((19, 48), (12, 45), (18, 38 - frame % 2)))
        out.update(stamp([" hh", "hh "] if frame % 2 else ["hhh"], 21, 35, KEY))
    else:
        out.update(stamp(MOUTH, 21, 34, KEY))
        out.update(limb((19, 48), (11, 43), (13, (33, 30, 27, 25, 27, 30, 33)[frame - 9])))
    return with_tail(out, frame)


def playing(sheet, frame):
    """Bats at a butterfly that is always a little too quick."""
    out = three_legged(sheet)
    face(out, "open", glance=1)
    out.update(stamp([" # ", "#r#", " # "], 22, 34, KEY))
    paw = ((8, 37), (8, 36), (7, 33), (5, 29), (4, 27), (6, 31), (8, 35), (8, 37))[frame % 8]
    out.update(limb((18, 46), paw))
    x, y = ((0, 22), (-1, 21), (0, 19), (2, 15), (5, 13), (4, 14), (2, 17), (1, 20))[frame % 8]
    wings = ["oo oo", "oo#oo", " o#o "] if frame % 2 else ["  o  ", " o#o ", "  #  "]
    out.update(stamp(wings, x, y, {"o": "#ef7f45", "#": "#5a3426"}))
    return with_tail(out, frame)


def watching(sheet, frame):
    """Her back to us, looking out of the window."""
    whole = seated(sheet)
    body = {k: c for k, c in whole.items() if k[0] < 40}
    out = {}
    for x, y in body:
        edge = any(near not in body for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        shaded = (x + 3, y) not in body or (y > 58 and (x, y + 3) not in body)
        out[x, y] = INK if edge else SHADE if shaded else WHITE
    out.update(box(18, 40, 14, 1, INK))
    out.update(box(18, 41, 15, 1, KEY["u"]))
    out.update(box(18, 42, 15, 1, KEY["d"]))
    out.update(stamp(["  ##", " #  ", "#   ", "#   ", "#   ", "#   ", " #  "], 14, 53, KEY))
    out.update(stamp(["##  ", "  # ", "   #", "   #", "   #", "   #", "  # "], 31, 53, KEY))
    for x, y in ((25, 46), (24, 49), (25, 52), (24, 55)):  # a few strokes of fur down her back
        out.update(box(x, y, 1, 2, SHADE))
    for left in (15, 29):  # backs of her ears
        out.update(stamp([" ll ", "llll", "llll"], left, 23, KEY))
    turn = (0, 0, 0, -1, -2, -2, -2, -1, 0, 0, 1, 2, 2, 2, 1, 0)[frame]
    head = {k: out.pop(k) for k in list(out) if k[1] < 40}
    out.update({(x + turn, y): c for (x, y), c in head.items()})
    if frame in (1, 9):  # an ear flicks
        for x in range(30, 34):
            out.pop((x + turn, 20), None)
            if (x + turn, 21) in out:
                out[x + turn, 21] = INK
    tail = {k: c for k, c in whole.items() if k[0] >= 40}
    return with_tail({**tail, **out}, frame)


def crying(sheet, frame):
    out = largest(sample(sheet, frame % 4, 0, "cry"))
    for (x, y), colour in list(out.items()):
        if y < 33 and 18 < x < 34 and colour == SHADE:
            out[x, y] = WHITE
    puddle = {k: c for k, c in out.items() if k[1] > 57 and int(c[5:], 16) > int(c[1:3], 16) + 60}
    dry = {k: c for k, c in out.items() if k not in puddle}
    return {**puddle, **plume(dry, 45, 40, (0, 0, 1, 1)[frame % 4], 59)}


def sleeping(sheet, frame, snore=True, peek=False):
    pose = frame // 2 % 4
    everything = sample(sheet, pose, 2, "sleep")
    *letters, body = islands(everything)
    out = {k: everything[k] for k in body}
    if snore:
        out.update({k: "#faf4e2" for group in letters for k in group})
    if peek:
        for (x, y), colour in list(out.items()):
            if colour == INK and 18 <= x <= 22 and 37 <= y <= 43:
                out[x, y] = WHITE
        out.update(stamp([" ## ", "##.A", "###A", " AA "], 19, 39 if pose else 38, KEY))
    return out


def napping(sheet, frame):
    """A daytime nap on a cushion."""
    out = sleeping(sheet, frame)
    out = {k: "#6d6288" if c == "#faf4e2" else c for k, c in out.items()}
    cushion = box(5, 59, 57, 6, "#d9705f")
    cushion.update(box(5, 63, 57, 2, "#b9544a"))
    cushion.update({(x, 61): "#f7d58a" for x in range(7, 61, 4)})
    cushion.update(box(5, 58, 57, 1, INK))
    cushion.update(box(5, 65, 57, 1, INK))
    cushion.update(box(4, 59, 1, 6, INK))
    cushion.update(box(62, 59, 1, 6, INK))
    return {**cushion, **{(x, y - 1): c for (x, y), c in out.items()}}


def on_keyboard(sheet, frame):
    return sleeping(sheet, frame, snore=False, peek=8 < frame < 15)


def keyboard(x, y):
    out = box(x, y, 72, 12, "#262030")
    out.update(box(x + 1, y + 1, 70, 10, "#3a3246"))
    pink = {(0, 3), (1, 1), (1, 14), (2, 15), (0, 11)}
    for row in range(3):
        for i in range(17):
            out.update(box(x + 2 + i * 4, y + 2 + row * 3, 3, 2, "#f05acd" if (row, i) in pink else "#685e7c"))
    return out


def window():
    cream, light, dark = "#f6ecdc", "#fffaf0", "#cdbfb0"
    out = {}
    for x, y, width, height in ((7, 3, 166, 4), (7, 3, 4, 78), (169, 3, 4, 78), (72, 7, 3, 74)):
        out.update(box(x, y, width, height, cream))
    out.update(box(7, 3, 166, 1, light))
    out.update(box(74, 7, 1, 74, dark))
    out.update(box(3, 80, 174, 9, cream))
    out.update(box(3, 80, 174, 1, light))
    out.update(box(3, 89, 174, 2, dark))
    return out


SWAY = (0, 1, 2, 3, 3, 2, 1, 0)
# activity: pose, frames, where her frame's left edge goes, lowest row of the pose, lift
ACTIVITIES = {
    "eating": (eating, 8, 88, 64, 0),
    "grooming": (grooming, 16, 88, 64, 0),
    "playing": (playing, 8, 88, 64, 0),
    "watching": (watching, 16, 88, 64, 0),
    "napping": (napping, 8, 86, 66, 0),
    "sitting": (sitting, 16, 88, 64, 0),
    "crying": (crying, 8, 86, 63, 0),
    "sleeping": (sleeping, 8, 86, 64, 0),
    "keyboard": (on_keyboard, 16, 86, 64, 3),
}


def scene(sheet, activity):
    pose, count, left, bottom, lift = ACTIVITIES[activity]
    still = window()
    if activity == "keyboard":
        still.update(keyboard(82, FLOOR - 4))
    top = FLOOR + 2 - bottom - lift
    frames = [{(x + left, y + top): c for (x, y), c in pose(sheet, i).items()} for i in range(count)]
    # Pixels that never change are drawn once; each frame only holds the rest.
    shared = {k: c for k, c in frames[0].items() if all(f.get(k) == c for f in frames)}
    out = to_paths({**still, **shared})
    for i, frame in enumerate(frames):
        moving = {k: c for k, c in frame.items() if k not in shared}
        delay = (i - count) * 0.26
        first = " first" if i == 0 else ""
        out += f'\n<g class="f f{count}{first}" style="animation-delay:{delay:.2f}s">{to_paths(moving)}</g>'
    return out + "\n"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with zipfile.ZipFile(sys.argv[1]) as pack:
        sheet = Image.open(io.BytesIO(pack.read("RetroCatsFree.png"))).convert("RGBA")
    target = Path(__file__).parents[1] / "ira" / "scenes"
    target.mkdir(exist_ok=True)
    for activity in ACTIVITIES:
        (target / f"{activity}.svg").write_text(scene(sheet, activity), encoding="utf-8", newline="\n")
        print(activity, (target / f"{activity}.svg").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
