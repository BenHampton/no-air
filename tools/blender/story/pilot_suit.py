"""The captain's suit: an empty-looking suit sat on the ground, leaning back, legs out."""
import math
import os
import sys

from mathutils import Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 1,
    "scale": "human",
    "based_on": "Apollo A7L-type extravehicular suit: bubble helmet with a dark outer visor, chest control "
                "unit, and a backpack sized like the Apollo PLSS (66 x 46 x 25 cm) with the oxygen purge unit "
                "on top, posed sitting as the story's static suit on the ridge",
    "references": [
        "https://en.wikipedia.org/wiki/Primary_life_support_system",
        "https://www.nasa.gov/wp-content/uploads/static/history/alsj/alsj-flightplss.pdf",
        "https://www.nasa.gov/wp-content/uploads/static/history/alsj/plss.html",
    ],
    "notes": "Faces +Y; the backpack is meant to rest against a rock. `ChestDisplay` is emissive (the suit clock).",
}


def build():
    m = Mesh()
    lean = T(0, -0.3, 0.14) @ R("X", 14)       # torso frame: origin at the hips, +Z up the spine

    def at(x, y, z):
        return lean @ Vector((x, y, z))

    m.box((0.4, 0.3, 0.2), (0, -0.28, 0.11), "hull_white")                           # hips
    m.box((0.44, 0.27, 0.46), (0, 0, 0.27), "hull_white", xf=lean)                   # torso
    m.box((0.22, 0.07, 0.16), (0, 0.16, 0.3), "panel_grey", xf=lean)                 # chest control unit
    m.box((0.05, 0.03, 0.05), (0.06, 0.2, 0.33), "warning", xf=lean)
    m.cyl(0.15, 0.05, (0, 0.01, 0.52), "dark_grey", segs=8, xf=lean)                 # neck ring
    m.lathe([(0.13, 0.54), (0.175, 0.62), (0.175, 0.74), (0.12, 0.84), (0.0, 0.87)], "hull_white",
            segs=8, xf=lean @ T(0, 0.01, 0))
    m.lathe([(0.125, 0.585), (0.165, 0.635), (0.165, 0.745), (0.12, 0.8)], "glass_dark",
            segs=8, xf=lean @ T(0, 0.06, 0))                                         # visor
    m.box((0.46, 0.25, 0.66), (0, -0.25, 0.3), "panel_grey", xf=lean)                # backpack
    m.box((0.46, 0.2, 0.2), (0, -0.225, 0.73), "hull_white", xf=lean)                # purge unit
    m.box((0.47, 0.02, 0.06), (0, -0.37, 0.45), "warning", xf=lean)
    m.tube(at(0.12, 0.2, 0.26), at(0.25, -0.2, 0.2), 0.022, "charcoal", segs=6)      # hose
    for sx in (-1, 1):
        shoulder, elbow = at(sx * 0.27, 0.0, 0.42), Vector((sx * 0.36, -0.18, 0.2))
        hand = Vector((sx * 0.25, 0.1, 0.2))
        m.tube(shoulder, elbow, 0.075, "hull_white", segs=6, r2=0.065)
        m.tube(elbow, hand, 0.065, "hull_white", segs=6, r2=0.055)
        m.cyl(0.062, 0.03, hand, "warning", axis="Y", segs=6)                        # wrist ring
        m.box((0.1, 0.13, 0.07), hand + Vector((0, 0.07, -0.01)), "dark_grey")       # glove
        hip, knee, ankle = Vector((sx * 0.11, -0.2, 0.12)), Vector((sx * 0.13, 0.28, 0.13)), Vector((sx * 0.14, 0.7, 0.09))
        m.tube(hip, knee, 0.095, "hull_white", segs=6, r2=0.085)
        m.tube(knee, ankle, 0.08, "hull_white", segs=6, r2=0.068)
        m.box((0.14, 0.13, 0.3), (sx * 0.14, 0.76, 0.15), "panel_grey", rot=(0, 0, -sx * 12))   # boot
        m.box((0.14, 0.03, 0.3), (sx * 0.14, 0.83, 0.15), "charcoal", rot=(0, 0, -sx * 12))     # sole
    root = m.obj("PilotSuit")

    c = Mesh()
    c.box((0.09, 0.02, 0.04), (-0.04, 0.2, 0.33), "emit_red", xf=lean)
    c.obj("ChestDisplay", root, origin=at(-0.04, 0.2, 0.33))
    return root


if __name__ == "__main__":
    run(__file__, build, META)

