"""Airlock door: frame with chamfered opening, hinged pressure leaf with porthole and hand wheel."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 4,
    "scale": "human",
    "based_on": "ISS common hatch (about 1.27 m square opening with rounded corners, a viewport and a rotating "
                "latch handle) and the Apollo lunar module hatches, stretched to the ship's 1.4 x 2.1 m doorway",
    "references": [
        "https://en.wikipedia.org/wiki/Common_Berthing_Mechanism",
        "https://www.nasa.gov/wp-content/uploads/2023/12/ochmo-tb-028-vehicle-hatches.pdf",
        "https://www.xmission.com/~jwindley/lmdoors.html",
    ],
    "notes": "Fits the greybox doorways (1.4 x 2.1 m; the bulkhead doorway is 1.2 m wide, so scale or rebuild "
             "for that one). `Leaf` pivots about its local Z at the hinge edge; `Wheel` (child of `Leaf`) spins "
             "about its local Y; `StatusLight` is emissive.",
}

HW, Z0, Z1 = 0.5, 0.1, 1.95   # opening half-width, bottom, top


def build():
    m = Mesh()
    for sx in (-1, 1):
        m.box((0.2, 0.3, 2.1), (sx * 0.6, 0, 1.05), "panel_grey")
        m.box((0.06, 0.012, 1.3), (sx * 0.6, 0.154, 1.0), "warning")
    m.box((1.0, 0.3, 0.15), (0, 0, 2.025), "panel_grey")
    m.box((1.0, 0.3, 0.1), (0, 0, 0.05), "dark_grey")
    c = 0.16
    for sx in (-1, 1):                    # corner gussets give the rounded-square opening
        for z, sz in ((Z0, 1), (Z1, -1)):
            m.prism([(sx * HW, z), (sx * (HW - c), z), (sx * HW, z + sz * c)], 0.3, "panel_grey")
    for z in (0.5, 1.55):                 # hinges
        m.box((0.08, 0.06, 0.16), (-HW - 0.01, 0.08, z), "dark_grey")
    m.box((0.3, 0.02, 0.09), (0, 0.155, 2.025), "charcoal")
    root = m.obj("AirlockDoor")

    s = Mesh()
    s.box((0.2, 0.02, 0.045), (0, 0.17, 2.025), "emit_red")
    s.obj("StatusLight", root, origin=(0, 0.16, 2.025))

    leaf = Mesh()
    lw, lz0, lz1 = HW - 0.015, Z0 + 0.015, Z1 - 0.015
    zc = (lz0 + lz1) / 2
    leaf.prism(octagon(2 * lw, lz1 - lz0, c - 0.01), 0.1, "hull_white", xf=T(0, 0, zc))
    for side in (1, -1):
        leaf.prism(octagon(0.74, 1.5, 0.1), 0.03, "panel_grey", xf=T(0, side * 0.06, zc))
        leaf.cyl(0.15, 0.03, (0, side * 0.08, 1.5), "dark_grey", axis="Y", segs=8)
        leaf.cyl(0.11, 0.03, (0, side * 0.085, 1.5), "glass_dark", axis="Y", segs=8)
        leaf.box((0.6, 0.012, 0.1), (0, side * 0.078, 0.42), "warning")
    leaf.box((0.86, 0.03, 0.06), (0, 0.085, 1.0), "dark_grey")    # latch bars
    leaf.box((0.06, 0.03, 0.8), (0, 0.085, 0.9), "dark_grey")
    leaf.cyl(0.07, 0.05, (0, 0.1, 1.0), "charcoal", axis="Y", segs=8)
    leaf.box((0.04, 0.05, 0.3), (0.3, -0.09, 1.0), "charcoal")    # outer pull handle
    leaf_ob = leaf.obj("Leaf", root, origin=(-lw, 0, lz0))

    wheel = Mesh()
    ring = [(0.17, -0.015), (0.2, -0.015), (0.2, 0.015), (0.17, 0.015), (0.17, -0.015)]
    wxf = T(0, 0.15, 1.0) @ R("X", -90)
    wheel.lathe(ring, "warning", segs=8, xf=wxf)
    for a in (0, 60, 120):
        wheel.box((0.36, 0.02, 0.03), (0, 0.15, 1.0), "metal_light", rot=(0, a, 0))
    wheel.cyl(0.04, 0.05, (0, 0.14, 1.0), "metal_light", axis="Y", segs=8)
    wheel.obj("Wheel", leaf_ob, origin=(0, 0.15, 1.0))
    return root


if __name__ == "__main__":
    run(__file__, build, META)

