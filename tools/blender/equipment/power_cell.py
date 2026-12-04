"""Power cell: hand-carried battery module with frame, cooling fins, connector and charge indicator."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 4,
    "scale": "cube",
    "based_on": "spacesuit and station battery modules (the EMU Long Life lithium-ion battery and ISS battery "
                "replacement units): a sealed cell block in a handling frame with a carry handle and one connector. "
                "No published dimensions were found, so the size is set for one-handed carrying",
    "references": [
        "https://ntrs.nasa.gov/citations/20100030503",
        "https://ntrs.nasa.gov/api/citations/20100030503/downloads/20100030503.pdf",
    ],
    "notes": "`ChargeIndicator` is four emissive bars on the front.",
}


def build():
    m = Mesh()
    m.box((0.26, 0.15, 0.26), (0, 0, 0.17), "charcoal")              # cell block
    for z in (0.025, 0.315):
        m.box((0.3, 0.18, 0.05), (0, 0, z), "hull_white")            # end caps
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box((0.03, 0.03, 0.24), (sx * 0.135, sy * 0.075, 0.17), "panel_grey")  # corner posts
        m.box((0.035, 0.035, 0.045), (sx * 0.09, 0, 0.3575), "warning")              # handle posts
    m.box((0.215, 0.035, 0.028), (0, 0, 0.386), "warning")           # handle
    for i in range(5):                                               # cooling fins on the back
        m.box((0.018, 0.02, 0.22), (-0.08 + i * 0.04, -0.08, 0.17), "dark_grey")
    m.box((0.17, 0.012, 0.2), (0.015, 0.079, 0.17), "glass_dark")    # indicator window
    m.box((0.03, 0.012, 0.2), (-0.095, 0.079, 0.17), "warning")
    m.cyl(0.04, 0.03, (0.14, 0, 0.17), "metal_light", axis="X", segs=8)   # connector
    m.cyl(0.028, 0.012, (0.156, 0, 0.17), "charcoal", axis="X", segs=8)
    root = m.obj("PowerCell")

    c = Mesh()
    for i in range(4):
        c.box((0.13, 0.008, 0.034), (0.015, 0.088, 0.101 + i * 0.046), "emit_green")
    c.obj("ChargeIndicator", root, origin=(0.015, 0.085, 0.17))
    return root


if __name__ == "__main__":
    run(__file__, build, META)

