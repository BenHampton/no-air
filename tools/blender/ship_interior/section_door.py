"""Section door: interior pressure door for the aft rooms, a frame with a hinged, ribbed and worn leaf."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 8,
    "scale": "human",
    "based_on": "Hinged joiner and watertight doors between ship compartments: a steel leaf with pressed "
                "stiffening panels, a small sight glass, a lever latch and one dogging bar, lighter than the "
                "airlock hatch and worn from use",
    "references": [
        "https://en.wikipedia.org/wiki/Compartment_(ship)",
        "https://en.wikipedia.org/wiki/Bulkhead_(partition)",
    ],
    "notes": "Fits a 1.4 x 2.1 m doorway in a 0.2 m partition, with a 1.0 m clear opening and no sill. The front "
             "is +Y (the corridor side). `Frame`, `Leaf` and `StatusLight` are children of the root; `Leaf` "
             "pivots about its local Z at the hinge edge (its origin, on the floor at the -X jamb); "
             "`StatusLight` is emissive and shows on both faces of the header.",
}

HW, TOP = 0.5, 1.95            # opening half-width and height
DEPTH = 0.2
LEAF_T = 0.07
GAP = 0.012


def build():
    m = Mesh()
    for z in (0.45, 1.0, 1.55):               # hinge barrels, on the corridor side
        m.cyl(0.022, 0.16, (-HW + 0.004, DEPTH / 2 + 0.012, z), "metal_light", axis="Z", segs=6)
    root = m.obj("SectionDoor")

    f = Mesh()
    for sx in (-1, 1):
        f.box((0.2, DEPTH, 2.1), (sx * 0.6, 0, 1.05), "dark_grey")
        f.box((0.05, 0.008, 0.9), (sx * 0.6, DEPTH / 2 + 0.004, 1.05), "warning")
        f.box((0.05, 0.008, 0.9), (sx * 0.6, -DEPTH / 2 - 0.004, 1.05), "warning")
        f.prism([(sx * HW, TOP), (sx * (HW - 0.09), TOP), (sx * HW, TOP - 0.09)], DEPTH, "dark_grey")   # gussets
        f.box((0.012, 0.05, TOP - 0.1), (sx * (HW - 0.006), -0.06, (TOP - 0.1) / 2), "charcoal")        # seal
    f.box((1.0, DEPTH, 0.15), (0, 0, 2.025), "dark_grey")
    f.box((1.0 - 0.18, 0.05, 0.012), (0, -0.06, TOP - 0.006), "charcoal")
    for side in (1, -1):
        f.box((0.32, 0.012, 0.085), (0, side * (DEPTH / 2 + 0.006), 2.025), "charcoal")                  # lamp plate
    f.box((0.07, 0.03, 0.14), (HW + 0.03, DEPTH / 2 + 0.015, 1.02), "metal_light")                      # strike plate
    f.obj("Frame", root)

    s = Mesh()
    for side in (1, -1):
        s.box((0.2, 0.014, 0.04), (0, side * (DEPTH / 2 + 0.018), 2.025), "emit_red")
    s.obj("StatusLight", root, origin=(0, 0, 2.025))

    leaf = Mesh()
    lw = HW - GAP
    z0, z1 = 0.012, TOP - GAP
    zc = (z0 + z1) / 2
    leaf.prism(octagon(2 * lw, z1 - z0, 0.085), LEAF_T, "panel_grey", xf=T(0, 0, zc))
    for side in (1, -1):
        y = side * (LEAF_T / 2 + 0.009)
        leaf.prism(octagon(0.78, 0.6, 0.06), 0.018, "hull_white", xf=T(0, y, 1.5))        # pressed panels
        leaf.prism(octagon(0.78, 0.62, 0.06), 0.018, "hull_white", xf=T(0, y, 0.72))
        leaf.box((0.34, 0.03, 0.2), (0, side * (LEAF_T / 2 + 0.018), 1.52), "dark_grey")   # sight glass
        leaf.box((0.27, 0.034, 0.13), (0, side * (LEAF_T / 2 + 0.018), 1.52), "glass_dark")
        leaf.box((0.86, 0.008, 0.2), (0, side * (LEAF_T / 2 + 0.004), 0.14), "metal_light")  # kick plate
        leaf.box((0.1, 0.02, 0.22), (lw - 0.1, side * (LEAF_T / 2 + 0.01), 1.02), "dark_grey")  # latch plate
        leaf.box((0.22, 0.03, 0.035), (lw - 0.19, side * (LEAF_T / 2 + 0.045), 1.04), "charcoal")  # lever
        leaf.box((0.035, 0.035, 0.035), (lw - 0.1, side * (LEAF_T / 2 + 0.028), 1.04), "charcoal")
    front = LEAF_T / 2
    leaf.box((0.9, 0.028, 0.06), (-0.02, front + 0.014, 1.12), "dark_grey")          # dogging bar
    for x in (-0.4, 0.36):
        leaf.box((0.07, 0.04, 0.11), (x, front + 0.02, 1.12), "charcoal")
    leaf.box((0.5, 0.009, 0.07), (0, front + 0.0225, 0.52), "warning")               # stencil band
    # wear: paint rubbed to metal by hands and boots, streaks under the glass and the hinges
    leaf.box((0.1, 0.004, 0.16), (lw - 0.2, front + 0.02, 0.9), "panel_grey", rot=(0, 6, 0))
    leaf.box((0.05, 0.004, 0.34), (-0.07, front + 0.02, 1.25), "rust", rot=(0, -2, 0))
    leaf.box((0.03, 0.004, 0.2), (0.09, front + 0.02, 1.3), "rust")
    leaf.box((0.09, 0.004, 0.42), (-lw + 0.09, front + 0.002, 1.3), "rust", rot=(0, 2, 0))
    leaf.box((0.3, 0.004, 0.05), (-0.18, front + 0.0102, 0.2), "dark_grey", rot=(0, 14, 0))
    leaf.box((0.22, 0.004, 0.04), (0.2, front + 0.0102, 0.12), "dark_grey", rot=(0, -9, 0))
    leaf.box((0.16, 0.004, 0.2), (0.15, -front - 0.02, 0.62), "stain", rot=(0, 20, 0))
    leaf.obj("Leaf", root, origin=(-lw, 0, 0))
    return root


if __name__ == "__main__":
    run(__file__, build, META)
