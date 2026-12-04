"""Storage crate: ribbed hard transit case with hinged lid, latches and end handles."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 6,
    "scale": "human",
    "based_on": "ISS Cargo Transfer Bag sizing (a single CTB is about 0.50 x 0.42 x 0.25 m; this is roughly a "
                "double) built as a ribbed hard-shell transit case",
    "references": [
        "https://ntrs.nasa.gov/api/citations/20160002631/downloads/20160002631.pdf",
        "https://spacearchitect.org/pubs/AIAA-2012-3599.pdf",
    ],
    "notes": "`Lid` pivots about its local X at the back hinge line.",
}


def build():
    m = Mesh()
    m.box((0.78, 0.48, 0.28), (0, 0, 0.16), "hull_white")
    m.box((0.8, 0.5, 0.03), (0, 0, 0.305), "dark_grey")              # rim seal
    for sx in (-1, 1):
        m.box((0.05, 0.5, 0.28), (sx * 0.2, 0, 0.16), "panel_grey")  # ribs
        m.box((0.06, 0.025, 0.1), (sx * 0.2, 0.26, 0.31), "warning")  # latches
        m.box((0.012, 0.22, 0.1), (sx * 0.396, 0, 0.2), "dark_grey")  # handle plate
        m.box((0.025, 0.16, 0.025), (sx * 0.41, 0, 0.2), "charcoal")  # handle
        for sy in (-1, 1):
            m.box((0.1, 0.1, 0.04), (sx * 0.35, sy * 0.2, 0.02), "charcoal")  # feet
    root = m.obj("StorageCrate")

    lid = Mesh()
    lid.box((0.78, 0.48, 0.1), (0, 0, 0.37), "hull_white")
    for sx in (-1, 1):
        lid.box((0.05, 0.5, 0.11), (sx * 0.2, 0, 0.375), "panel_grey")
    lid.box((0.26, 0.3, 0.012), (0, 0, 0.424), "warning")            # label plate
    lid.box((0.2, 0.05, 0.014), (0, 0.06, 0.426), "charcoal")
    lid.obj("Lid", root, origin=(0, -0.24, 0.32))
    return root


if __name__ == "__main__":
    run(__file__, build, META)

