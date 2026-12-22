"""Pry bar: gooseneck wrecking bar, lying flat with the hooked claw towards +Y."""
import math
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, run  # noqa: E402,F401

META = {
    "order": 5,
    "scale": "cube",
    "based_on": "30 inch (750 mm) gooseneck wrecking bar: hexagonal 19 to 22 mm steel stock, a hooked claw at "
                "one end and an angled chisel at the other",
    "references": [
        "https://en.wikipedia.org/wiki/Crowbar_(tool)",
    ],
    "notes": "Below the usual triangle range because the item is thin in view. The stock is drawn a little "
             "heavier than a real bar so it reads when carried.",
}

RADIUS = 0.013
REST = RADIUS * math.cos(math.pi / 6)   # a hexagonal bar rests on a flat
SHAFT_X = -0.045


def build():
    m = Mesh()
    z = REST

    def p(x, y):
        return (SHAFT_X + x, y, z)

    m.tube(p(0, -0.3), p(0, 0.27), RADIUS, "dark_grey", segs=6, bevel=0.0)
    m.tube(p(0, -0.14), p(0, 0.1), RADIUS + 0.002, "warning", segs=6, bevel=0.0)         # painted grip
    # gooseneck: the hook lies in the ground plane
    neck = [p(0, 0.27), p(0.012, 0.325), p(0.045, 0.36), p(0.09, 0.368), p(0.118, 0.345)]
    for a, b in zip(neck, neck[1:]):
        m.tube(a, b, RADIUS, "dark_grey", segs=6, bevel=0.0)
    m.prism([(0.118, 0.358), (0.104, 0.336), (0.118, 0.29), (0.134, 0.296)], 0.02, "metal_light", plane="XY",
            xf=T(SHAFT_X, 0, z))                                              # claw, worn bright
    # chisel end, cranked a little off the shaft
    m.tube(p(0, -0.3), p(-0.014, -0.345), RADIUS, "dark_grey", segs=6, bevel=0.0)
    m.prism([(-0.004, -0.34), (-0.026, -0.345), (-0.034, -0.382), (-0.018, -0.382)], 0.022, "metal_light",
            plane="XY", xf=T(SHAFT_X, 0, z))
    return m.obj("PryBar")


if __name__ == "__main__":
    run(__file__, build, META)
