"""Comet: a small irregular lump of dirty ice with bright venting faces, for the intro."""
import math
import os
import random
import sys

from mathutils import Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, run  # noqa: E402

META = {
    "order": 7,
    "scale": "human",
    "lift": 1.4,
    "based_on": "Comet nuclei photographed close up (67P/Churyumov-Gerasimenko, 103P/Hartley): a lumpy two-lobed "
                "body of dark dirty ice with a few bright patches where fresh ice is venting",
    "references": [
        "https://en.wikipedia.org/wiki/67P/Churyumov%E2%80%93Gerasimenko",
        "https://en.wikipedia.org/wiki/103P/Hartley",
        "https://en.wikipedia.org/wiki/Comet_nucleus",
    ],
    "notes": "For the intro only (`scenes/intro/crash_intro.tscn`). About 3 m long along Y, origin at its centre, "
             "not its base. The bright faces are emissive; the tail is particles and a cone in the scene.",
}

LOBES = (((0.0, 0.75, 0.0), 1.0), ((0.1, -0.7, 0.15), 0.8))   # (centre, radius): the two lumps of the body


def lump(rng, centre, radius):
    """A jittered icosahedron split once: 80 faces, none of them regular."""
    t = (1.0 + math.sqrt(5.0)) / 2.0
    points = [Vector(p).normalized() for p in (
        (-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
        (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
             (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
             (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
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
    verts = [Vector(centre) + p * radius * rng.uniform(0.72, 1.12) for p in points]
    return verts, split


def build():
    rng = random.Random(41)
    m = Mesh()
    for centre, radius in LOBES:
        verts, faces = lump(rng, centre, radius)
        mats = []
        for _ in faces:
            roll = rng.random()
            mats.append("emit_ice" if roll < 0.22 else "ice" if roll < 0.7 else "panel_grey")
        m.add(verts, faces, mats, smooth=False)
    return m.obj("Comet")


if __name__ == "__main__":
    run(__file__, build, META)
