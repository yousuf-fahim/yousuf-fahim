"""Fluffy shapes: closed curves whose edges break into overlapping locks of fur."""

import math
import random


def _spline(points, u):
    """Closed Catmull-Rom curve through points of any dimension; u runs 0..1."""
    count = len(points)
    i = int(u * count) % count
    t = u * count - int(u * count)
    p0, p1, p2, p3 = (points[(i + k) % count] for k in (-1, 0, 1, 2))
    return [
        0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
        for a, b, c, d in zip(p0, p1, p2, p3)
    ]


def fluff(points, locks, seed=1):
    """Path data for a furry outline.

    Each point is (x, y, tuft) or (x, y, tuft, flow_x, flow_y): how long the fur is
    there and which way it falls (down, unless told otherwise). The same number of
    points and locks always gives the same path commands, so shapes can be morphed.
    """
    rng = random.Random(seed)
    full = [tuple(p) if len(p) == 5 else (*p, 0, 1) for p in points]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(full, full[1:] + full[:1]))
    turn = 1 if area > 0 else -1
    samples = [_spline(full, i / 400) for i in range(401)]
    lengths = [0.0]
    for a, b in zip(samples, samples[1:]):
        lengths.append(lengths[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def at(fraction):
        target = fraction % 1 * lengths[-1]
        index = next(i for i, v in enumerate(lengths) if v >= target)
        return samples[index]

    marks = [(i + rng.uniform(-0.28, 0.28)) / locks for i in range(locks)]
    out = ""
    for i, mark in enumerate(marks):
        after = marks[i + 1] if i + 1 < locks else marks[0] + 1
        a, mid, b = at(mark), at((mark + after) / 2), at(after)
        size = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = turn * (b[1] - a[1]) / size, -turn * (b[0] - a[0]) / size
        tuft = max(mid[2], 0) * rng.uniform(0.7, 1.25)
        tip = (mid[0] + nx * tuft * 0.6 + mid[3] * tuft * 0.8, mid[1] + ny * tuft * 0.6 + mid[4] * tuft * 0.8)
        bulge = 0.12 * size
        if (tip[0] - mid[0]) * (b[0] - a[0]) + (tip[1] - mid[1]) * (b[1] - a[1]) >= 0:
            c1 = (mid[0] + nx * (bulge + tuft * 0.45), mid[1] + ny * (bulge + tuft * 0.45))
            c2 = (b[0] + nx * tuft * 0.2, b[1] + ny * tuft * 0.2)
        else:
            c1 = (a[0] + nx * tuft * 0.2, a[1] + ny * tuft * 0.2)
            c2 = (mid[0] + nx * (bulge + tuft * 0.45), mid[1] + ny * (bulge + tuft * 0.45))
        if not out:
            out = f"M{a[0]:.1f},{a[1]:.1f}"
        out += f"Q{c1[0]:.1f},{c1[1]:.1f} {tip[0]:.1f},{tip[1]:.1f}Q{c2[0]:.1f},{c2[1]:.1f} {b[0]:.1f},{b[1]:.1f}"
    return out + "Z"


def mirrored(points):
    """Complete a left half (top to bottom, both ends on x=0) into a full outline."""
    return points + [(-x, y, tuft) for x, y, tuft in reversed(points[1:-1])]


def strands(box, count, length, seed=1, spread=0.25):
    """Loose hairs inside an ellipse (cx, cy, rx, ry), falling down and outwards."""
    rng = random.Random(seed)
    cx, cy, rx, ry = box
    out = ""
    for _ in range(count):
        angle, reach = rng.uniform(0, math.tau), math.sqrt(rng.random())
        x, y = cx + rx * reach * math.cos(angle), cy + ry * reach * math.sin(angle)
        lean = (x - cx) / rx * 0.6 + rng.uniform(-spread, spread)
        size = length * rng.uniform(0.6, 1.2)
        dx, dy = math.sin(lean) * size, math.cos(lean) * size
        out += f"M{x:.1f},{y:.1f}q{dx * 0.2:.1f},{dy * 0.6:.1f} {dx:.1f},{dy:.1f}"
    return out


def brush(spine, width, locks=34, seed=5):
    """A bushy tail around a cubic spine of four (x, y) points, rump to tip."""

    def at(t):
        u = 1 - t
        w = (u**3, 3 * u * u * t, 3 * u * t * t, t**3)
        d = (3 * u * u, 6 * u * t, 3 * t * t)
        x, y = (sum(k * p[i] for k, p in zip(w, spine)) for i in (0, 1))
        dx, dy = (sum(k * (q[i] - p[i]) for k, p, q in zip(d, spine, spine[1:])) for i in (0, 1))
        size = math.hypot(dx, dy) or 1
        return x, y, dx / size, dy / size

    stops = ((0, 0.45), (0.2, 0.62), (0.42, 0.88), (0.64, 1), (0.82, 0.86), (0.94, 0.5))
    sides = []
    for side in (1, -1):
        row = []
        for t, half in stops:
            x, y, dx, dy = at(t)
            tuft = width * (0.14 + 0.24 * t)
            row.append((x - dy * side * half * width, y + dx * side * half * width, tuft, dx, dy))
        sides.append(row)
    x, y, dx, dy = at(1)
    return fluff(sides[0] + [(x, y, width * 0.3, dx, dy)] + sides[1][::-1], locks, seed)
