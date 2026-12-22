"""The captain's suit: an empty-looking suit sat on the ground, leaning back, legs out."""
import math
import os
import sys

from mathutils import Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, arc, run  # noqa: E402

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


BODY_ROUND = 0.07     # corner radius of the torso, hips and backpack blocks
BODY_SEGS = 3
LIMB_ROUND = 0.045    # how far the ends of the limb segments are rounded
LIMB_SEGS = 3


def block(m, size, center, mat, xf=None):
    """One of the big rounded blocks of the body."""
    m.box(size, center, mat, xf=xf, bevel=BODY_ROUND, bevel_segs=BODY_SEGS)


def limb(m, p1, p2, r, r2):
    """A limb segment, rounded off at both ends."""
    m.tube(p1, p2, r, "hull_white", r2=r2, bevel=LIMB_ROUND, bevel_segs=LIMB_SEGS)


def helmet(m, z, crown, xf):
    """Bubble helmet with its neck at height z and a crown `crown` high, and the visor set into its front."""
    m.lathe(arc(0.045, z + 0.08, -90, 0, 4, centre=0.13, height=0.08) + arc(0.175, z + 0.2, 0, 90, 8, height=crown),
            "hull_white", xf=xf)
    visor = (arc(0.04, z + 0.095, -90, 0, 4, centre=0.125, height=0.05)
             + arc(0.045, z + 0.205, 0, 90, 4, centre=0.12, height=0.055))
    m.lathe(visor, "glass_dark", xf=xf @ T(0, 0.05, 0))


def build():
    m = Mesh()
    lean = T(0, -0.3, 0.14) @ R("X", 14)       # torso frame: origin at the hips, +Z up the spine

    def at(x, y, z):
        return lean @ Vector((x, y, z))

    block(m, (0.4, 0.3, 0.2), (0, -0.28, 0.11), "hull_white")                                   # hips
    block(m, (0.44, 0.27, 0.46), (0, 0, 0.27), "hull_white", xf=lean)                           # torso
    m.box((0.22, 0.07, 0.16), (0, 0.16, 0.3), "panel_grey", xf=lean)                 # chest control unit
    m.box((0.05, 0.03, 0.05), (0.06, 0.2, 0.33), "warning", xf=lean)
    m.cyl(0.15, 0.05, (0, 0.01, 0.52), "dark_grey", xf=lean)                 # neck ring
    helmet(m, 0.54, 0.13, lean @ T(0, 0.01, 0))
    block(m, (0.46, 0.25, 0.66), (0, -0.25, 0.3), "panel_grey", xf=lean)                        # backpack
    block(m, (0.46, 0.2, 0.2), (0, -0.225, 0.73), "hull_white", xf=lean)                        # purge unit
    m.box((0.47, 0.02, 0.06), (0, -0.37, 0.45), "warning", xf=lean)
    m.tube(at(0.12, 0.2, 0.26), at(0.25, -0.2, 0.2), 0.022, "charcoal")      # hose
    for sx in (-1, 1):
        shoulder, elbow = at(sx * 0.27, 0.0, 0.42), Vector((sx * 0.36, -0.18, 0.2))
        hand = Vector((sx * 0.25, 0.1, 0.2))
        limb(m, shoulder, elbow, 0.075, 0.065)
        limb(m, elbow, hand, 0.065, 0.055)
        m.cyl(0.062, 0.03, hand, "warning", axis="Y")                        # wrist ring
        m.box((0.1, 0.13, 0.07), hand + Vector((0, 0.07, -0.01)), "dark_grey",
              bevel=0.03, bevel_segs=3)                                              # glove
        hip, knee, ankle = Vector((sx * 0.11, -0.2, 0.12)), Vector((sx * 0.13, 0.28, 0.13)), Vector((sx * 0.14, 0.7, 0.09))
        limb(m, hip, knee, 0.095, 0.085)
        limb(m, knee, ankle, 0.08, 0.068)
        m.box((0.14, 0.13, 0.3), (sx * 0.14, 0.76, 0.15), "panel_grey", rot=(0, 0, -sx * 12),
              bevel=0.045, bevel_segs=3)                                             # boot
        m.box((0.14, 0.03, 0.3), (sx * 0.14, 0.83, 0.15), "charcoal", rot=(0, 0, -sx * 12))     # sole
    root = m.obj("PilotSuit")

    c = Mesh()
    c.box((0.09, 0.02, 0.04), (-0.04, 0.2, 0.33), "emit_red", xf=lean)
    c.obj("ChestDisplay", root, origin=at(-0.04, 0.2, 0.33))
    return root


if __name__ == "__main__":
    run(__file__, build, META)

