"""Soft furry shapes: smooth curves with a few deliberate locks of fur."""

import math

TIP = True  # marks a sharp point: the end of a lock, or the nick between two


def soft(points):
    """Closed path through points of (x, y) or (x, y, TIP).

    Plain points are rounded; TIP points are sharp, with curved sides. The same kinds of
    points always give the same path commands, so shapes can be morphed.
    """
    count = len(points)

    def handle(i, direction):
        x, y = points[i][:2]
        if len(points[i]) == 3:
            return x, y
        (ax, ay), (bx, by) = points[i - 1][:2], points[(i + 1) % count][:2]
        nx, ny = points[(i + direction) % count][:2]
        length = math.hypot(bx - ax, by - ay) or 1
        reach = direction * math.hypot(nx - x, ny - y) * 0.36 / length
        return x + (bx - ax) * reach, y + (by - ay) * reach

    out = f"M{points[0][0]:.1f},{points[0][1]:.1f}"
    for i in range(count):
        j = (i + 1) % count
        (ax, ay), (bx, by), (x, y) = handle(i, 1), handle(j, -1), points[j][:2]
        out += f"C{ax:.1f},{ay:.1f} {bx:.1f},{by:.1f} {x:.1f},{y:.1f}"
    return out + "Z"


def mirrored(points):
    """Complete a left half (top to bottom, both ends on x=0) into a full outline."""
    return points + [(-p[0], *p[1:]) for p in reversed(points[1:-1])]


def brush(spine, width):
    """A plumed tail around a cubic spine of four (x, y) points, rump to tip."""

    def at(t, off):
        u = 1 - t
        w = (u**3, 3 * u * u * t, 3 * u * t * t, t**3)
        d = (3 * u * u, 6 * u * t, 3 * t * t)
        x, y = (sum(k * p[i] for k, p in zip(w, spine)) for i in (0, 1))
        dx, dy = (sum(k * (q[i] - p[i]) for k, p, q in zip(d, spine, spine[1:])) for i in (0, 1))
        size = math.hypot(dx, dy) or 1
        return x - dy / size * off * width, y + dx / size * off * width

    # (how far along, half-width, is it the nick between two locks?)
    outer = ((0, 0.42, 0), (0.2, 0.68, 0), (0.42, 1.02, 0), (0.6, 1.14, 0), (0.69, 0.98, 1), (0.78, 1.0, 0), (0.92, 0.62, 0))
    inner = ((0, 0.42, 0), (0.18, 0.62, 0), (0.36, 0.94, 0), (0.46, 0.86, 1), (0.6, 1.08, 0), (0.78, 0.98, 0), (0.92, 0.56, 0))
    sides = [
        [(*at(t, side * half), TIP) if tip else at(t, side * half) for t, half, tip in row]
        for side, row in ((1, outer), (-1, inner))
    ]
    return soft(sides[0] + [(*spine[3], TIP)] + sides[1][::-1])
