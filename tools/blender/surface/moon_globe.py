"""Moon globe: the whole moon seen from orbit, a cratered faceted ball, for the intro."""
import math
import os
import random
import sys

from mathutils import Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, run  # noqa: E402

META = {
    "order": 6,
    "lift": 50.0,
    "based_on": "Airless cratered moons photographed from orbit (the lunar far side, Callisto, Mimas): overlapping "
                "bowl craters with raised rims on a grey ball, and darker plains where old basins filled in",
    "references": [
        "https://en.wikipedia.org/wiki/Far_side_of_the_Moon",
        "https://en.wikipedia.org/wiki/Callisto_(moon)",
        "https://en.wikipedia.org/wiki/Impact_crater",
    ],
    "notes": "For the intro only (`scenes/intro/crash_intro.tscn`). A ball 100 m across with its origin at the "
             "centre, not the base; the scene scales it up to stand in for the moon below the ship. No collision.",
}

RADIUS = 50.0
SUBDIVISIONS = 5
CRATERS = 140
PLAINS = 7


def icosphere(levels):
    """Unit icosphere as (points, triangles)."""
    t = (1.0 + math.sqrt(5.0)) / 2.0
    points = [Vector(p).normalized() for p in (
        (-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
        (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
             (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
             (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(levels):
        middle = {}

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in middle:
                points.append((points[a] + points[b]).normalized())
                middle[key] = len(points) - 1
            return middle[key]

        split = []
        for a, b, c in faces:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            split += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        faces = split
    return points, faces


def build():
    rng = random.Random(23)

    def direction():
        while True:
            v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            if 0.05 < v.length <= 1.0:
                return v.normalized()

    # (centre, angular radius, depth as a share of the globe's radius)
    craters = [(direction(), r, r * rng.uniform(0.12, 0.2)) for r in (rng.uniform(0.025, 0.13) for _ in range(CRATERS))]
    plains = [(direction(), rng.uniform(0.25, 0.55)) for _ in range(PLAINS)]

    points, faces = icosphere(SUBDIVISIONS)
    verts = []
    for p in points:
        height = 0.0
        for centre, radius, depth in craters:
            d = p.angle(centre) / radius
            if d < 1.0:
                height -= depth * (1.0 - d * d)              # the bowl
            elif d < 1.35:
                height += depth * 0.3 * (1.35 - d) / 0.35    # the raised rim
        verts.append(p * RADIUS * (1.0 + height))

    mats = []
    for a, b, c in faces:
        centre = (points[a] + points[b] + points[c]).normalized()
        shade = "regolith"
        if any(centre.angle(at) < radius for at, radius in plains):
            shade = "dark_grey"
        mats.append(shade)

    m = Mesh()
    m.add(verts, faces, mats, smooth=False)
    return m.obj("MoonGlobe")


if __name__ == "__main__":
    run(__file__, build, META)
