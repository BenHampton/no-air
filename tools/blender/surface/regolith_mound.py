"""Regolith mound: a heap of ploughed-up ground, for the crash scar around the ship."""
import math
import os
import random
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, run  # noqa: E402

META = {
    "order": 4,
    "scale": "human",
    "based_on": "Ejecta and spoil heaps: the loose regolith a skidding hull pushes up ahead of it and to "
                "either side",
    "references": [
        "https://en.wikipedia.org/wiki/Lunar_regolith",
        "https://en.wikipedia.org/wiki/Ejecta_blanket",
    ],
    "notes": "The object is named `RegolithMound-col`, so Godot imports it with matching collision. The base "
             "is sunk 0.5 m below the origin so the mound can sit on uneven ground. Its colour matches the "
             "terrain material in `scenes/main.tscn`.",
}

SEGS = 9
STRETCH = 1.5                    # along X
SUNK = 0.5
# (radius, height) of each ring, bottom to top
RINGS = [(1.7, -SUNK), (1.45, 0.05), (0.95, 0.42), (0.4, 0.6)]
APEX = 0.66
JITTER = 0.14


def build():
    rng = random.Random(11)
    verts, faces = [], []
    for r, z in RINGS:
        for k in range(SEGS):
            a = 2 * math.pi * k / SEGS
            radius = r * (1 + rng.uniform(-JITTER, JITTER))
            lift = 0.0 if z < 0 else rng.uniform(-0.05, 0.05)
            verts.append((STRETCH * radius * math.cos(a), radius * math.sin(a), z + lift))
    apex = len(verts)
    verts.append((0.1, -0.05, APEX))
    for i in range(len(RINGS) - 1):
        a, b = i * SEGS, (i + 1) * SEGS
        for k in range(SEGS):                                 # triangles, so every face is flat
            k2 = (k + 1) % SEGS
            faces += [(a + k, a + k2, b + k2), (a + k, b + k2, b + k)]
    top = (len(RINGS) - 1) * SEGS
    faces += [(top + k, top + (k + 1) % SEGS, apex) for k in range(SEGS)]
    faces.append(tuple(range(SEGS)))
    m = Mesh()
    m.add(verts, faces, "regolith", smooth=False)
    return m.obj("RegolithMound-col")


if __name__ == "__main__":
    run(__file__, build, META)
