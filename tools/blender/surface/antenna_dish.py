"""Radio antenna: tripod mast with an electronics box and a steerable parabolic dish."""
import math
import os
import sys

from mathutils import Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, run  # noqa: E402,F401

META = {
    "order": 2,
    "scale": "human",
    "based_on": "Apollo erectable S-band antenna (a 3 m parabolic dish on a tripod, set up beside the lunar "
                "module) and the lunar module's steerable S-band dish, at about half the erectable's size",
    "references": [
        "https://nasa.gov/wp-content/uploads/static/history/alsj/WOTM/WOTM-Erectable-S-Band.html",
        "https://airandspace.si.edu/collection-objects/antenna-assembly-s-band-lunar-module-2/nasm_A19711598018",
        "https://spectrum.ieee.org/apollo-communications",
    ],
    "notes": "`Dish` (reflector, feed and struts) has its origin at the gimbal on top of the mast and is "
             "exported aimed 40 degrees above the horizon along +Y; rotate it to steer. `StatusLight` is emissive.",
}

PIVOT = (0.0, 0.0, 1.62)
ELEVATION = 40.0
DISH_R = 0.75         # of the reflector, before its rim
DISH_RINGS = 8        # rings the parabola of the reflector is drawn with


def build():
    m = Mesh()
    apex = Vector((0, 0, 1.15))
    feet = []
    for a in (90, 210, 330):
        f = Vector((0.78 * math.cos(math.radians(a)), 0.78 * math.sin(math.radians(a)), 0.0))
        feet.append(f)
        m.tube(f + Vector((0, 0, 0.03)), apex, 0.028, "metal_light")
        m.cyl(0.08, 0.03, f + Vector((0, 0, 0.015)), "dark_grey")
    for i in range(3):                                                # spreader bars
        a, b = feet[i].lerp(apex, 0.4), feet[(i + 1) % 3].lerp(apex, 0.4)
        m.tube(a, b, 0.014, "metal_light")
    m.tube((0, 0, 0.95), (0, 0, 1.56), 0.045, "panel_grey")   # mast
    m.cyl(0.09, 0.08, (0, 0, 1.15), "dark_grey")              # tripod head
    m.box((0.14, 0.14, 0.1), (0, 0, 1.57), "dark_grey")               # gimbal yoke
    m.box((0.26, 0.16, 0.3), (0, -0.14, 1.32), "hull_white")          # electronics box
    m.box((0.27, 0.165, 0.04), (0, -0.14, 1.4), "warning")
    m.tube((0.08, -0.14, 1.17), (0.25, -0.2, 0.05), 0.012, "charcoal")   # cable to the ground
    root = m.obj("AntennaDish")

    s = Mesh()
    s.box((0.05, 0.02, 0.05), (-0.08, -0.23, 1.28), "emit_red")
    s.obj("StatusLight", root, origin=(-0.08, -0.22, 1.28))

    d = Mesh()
    xf = T(*PIVOT) @ R("X", ELEVATION - 90)                           # dish axis is local +Z
    f, t, hub = 0.45, 0.02, 0.1
    rs = [DISH_R * k / DISH_RINGS for k in range(DISH_RINGS + 1)]
    front = [(r, hub + t + r * r / (4 * f)) for r in rs]
    back = [(r, hub + r * r / (4 * f)) for r in reversed(rs)]
    back[0] = (rs[-1] + 0.01, back[0][1])
    d.lathe(front + back, ["hull_white"] * DISH_RINGS + ["dark_grey"] + ["panel_grey"] * DISH_RINGS, xf=xf)
    d.tube((0, 0, 0.0), (0, 0, hub + 0.04), 0.09, "dark_grey", r2=0.13, xf=xf)
    feed = Vector((0, 0, hub + f + 0.05))
    for a in (90, 210, 330):
        r = 0.6
        p = Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), hub + t + r * r / (4 * f)))
        d.tube(p, feed, 0.012, "metal_light", xf=xf)
    d.tube(feed + Vector((0, 0, -0.07)), feed + Vector((0, 0, 0.05)), 0.07, "warning", r2=0.045, xf=xf)
    d.obj("Dish", root, origin=PIVOT)
    return root


if __name__ == "__main__":
    run(__file__, build, META)

