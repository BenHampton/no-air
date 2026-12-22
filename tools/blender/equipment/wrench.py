"""Adjustable wrench, lying flat with the jaws towards +Y."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, run  # noqa: E402,F401

META = {
    "order": 3,
    "scale": "cube",
    "based_on": "12 inch (300 mm) adjustable wrench: about 300 to 311 mm long, 38 to 44 mm jaw capacity, "
                "head about 80 mm wide and 17 mm thick",
    "references": [
        "https://www.kleintools.com/catalog/adjustable-wrenches/adjustable-wrench-extra-capacity-12-inch",
        "https://www.dewalt.com/en-us/product/dwht80269/12-all-steel-adjustable-wrench",
        "https://www.toolstop.co.uk/milwaukee-48227412-adjustable-wrench-12-inch-300mm-p80160/",
    ],
    "notes": "Below the usual triangle range because the item is tiny in view.",
}

HEAD_T = 0.017
EDGE = 0.003             # how far the forged edges are rounded off
WORM_R = 0.0105
REST = WORM_R * 0.9239   # the 8-sided worm screw is the thickest part and rests on a flat


def build():
    m = Mesh()
    mid = T(0, 0, REST)
    handle = [(-0.009, -0.15), (0.009, -0.15), (0.017, -0.14), (0.014, 0.06), (-0.014, 0.06), (-0.017, -0.14)]
    m.prism(handle, 0.011, "metal_light", plane="XY", xf=mid, bevel=EDGE)
    grip = [(-0.011, -0.152), (0.011, -0.152), (0.019, -0.141), (0.018, -0.03), (-0.018, -0.03), (-0.019, -0.141)]
    m.prism(grip, 0.016, "warning", plane="XY", xf=mid, bevel=EDGE)
    head = [(-0.014, 0.05), (0.014, 0.05), (0.04, 0.072), (0.04, 0.098), (-0.006, 0.098), (-0.006, 0.15),
            (-0.03, 0.15), (-0.04, 0.132), (-0.04, 0.075)]
    m.prism(head, HEAD_T, "metal_light", plane="XY", xf=mid, bevel=EDGE)
    jaw = [(0.016, 0.1), (0.04, 0.1), (0.04, 0.132), (0.032, 0.15), (0.016, 0.15)]
    m.prism(jaw, HEAD_T, "metal_light", plane="XY", xf=mid, bevel=EDGE)
    m.cyl(WORM_R, 0.022, (0.016, 0.082, REST), "charcoal", axis="X", segs=8)   # worm screw
    return m.obj("Wrench")


if __name__ == "__main__":
    run(__file__, build, META)

