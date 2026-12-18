"""Fuse: large cartridge fuse, standing on one end cap."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 6,
    "scale": "cube",
    "based_on": "Industrial high-rupturing-capacity cartridge fuses (large ferrule types run 50 to 80 mm across "
                "and up to 200 mm long): a ceramic barrel between two metal end caps, with an indicator window",
    "references": [
        "https://en.wikipedia.org/wiki/Fuse_(electrical)",
    ],
    "notes": "Stands upright so it drops into the `Socket` of `ship_interior/fuse_box` at that object's origin. "
             "Below the usual triangle range because the item is tiny in view.",
}

CAP_R, BODY_R, LENGTH, CAP = 0.04, 0.033, 0.2, 0.045


def build():
    m = Mesh()
    profile = [(0.0, 0.0), (CAP_R - 0.006, 0.0), (CAP_R, 0.006), (CAP_R, CAP), (BODY_R, CAP),
               (BODY_R, 0.085), (BODY_R, 0.115), (BODY_R, LENGTH - CAP), (CAP_R, LENGTH - CAP),
               (CAP_R, LENGTH - 0.006), (CAP_R - 0.006, LENGTH), (0.0, LENGTH)]
    mats = ["metal_light"] * 4 + ["hull_white", "warning", "hull_white"] + ["metal_light"] * 4
    m.lathe(profile, mats, segs=8)
    m.box((0.022, 0.008, 0.03), (0, BODY_R - 0.004, 0.14), "glass_dark")      # indicator window
    return m.obj("Fuse")


if __name__ == "__main__":
    run(__file__, build, META)
