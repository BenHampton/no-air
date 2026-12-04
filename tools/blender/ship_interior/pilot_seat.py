"""Pilot seat: shock-mounted couch shell with moulded liner, harness and armrests."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 3,
    "scale": "human",
    "based_on": "Soyuz Kazbek shock-absorbing couch (a rigid shell with raised sides and head wings holding a "
                "body-moulded liner, mounted on a damper strut), set upright as a cockpit seat",
    "references": [
        "https://www.russianspaceweb.com/cheget.html",
        "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/MagISStra/Facts_about_the_Soyuz",
        "https://www.nasa.gov/history/SP-4225/nasa1/photo/nasa1-photo-39.htm",
    ],
    "notes": "The occupant faces +Y.",
}


def build():
    m = Mesh()
    # floor mount and damper
    m.box((0.5, 0.62, 0.04), (0, -0.02, 0.02), "dark_grey")
    for sx in (-1, 1):
        m.box((0.05, 0.62, 0.04), (sx * 0.2, -0.02, 0.06), "panel_grey")
    m.tube((0, 0, 0.04), (0, 0.02, 0.4), 0.075, "dark_grey", segs=8, r2=0.06)
    m.tube((0, -0.3, 0.07), (0, -0.2, 0.52), 0.03, "warning", segs=6)

    # seat pan, tilted nose-up
    pan = T(0, 0.04, 0.44) @ R("X", -6)
    m.box((0.56, 0.52, 0.07), (0, 0, 0), "hull_white", xf=pan)
    m.box((0.42, 0.46, 0.07), (0, 0.01, 0.06), "accent_dark", xf=pan)
    for sx in (-1, 1):
        m.box((0.07, 0.52, 0.13), (sx * 0.245, 0, 0.065), "hull_white", xf=pan)

    # backrest, reclined
    back = T(0, -0.2, 0.47) @ R("X", 12)
    m.box((0.56, 0.07, 0.72), (0, -0.035, 0.36), "hull_white", xf=back)
    m.box((0.42, 0.06, 0.62), (0, 0.025, 0.36), "accent_dark", xf=back)
    for sx in (-1, 1):
        m.box((0.07, 0.15, 0.72), (sx * 0.245, 0.03, 0.36), "hull_white", xf=back)
        m.box((0.045, 0.012, 0.5), (sx * 0.1, 0.06, 0.42), "warning", xf=back)      # harness straps
    m.box((0.1, 0.03, 0.08), (0, 0.065, 0.16), "metal_light", xf=back)              # buckle
    # headrest with wings
    m.box((0.34, 0.07, 0.24), (0, -0.035, 0.84), "hull_white", xf=back)
    m.box((0.24, 0.05, 0.18), (0, 0.02, 0.84), "accent_dark", xf=back)
    for sx in (-1, 1):
        m.box((0.05, 0.14, 0.24), (sx * 0.17, 0.02, 0.84), "hull_white", xf=back)

    # armrests
    for sx in (-1, 1):
        m.box((0.07, 0.38, 0.045), (sx * 0.315, 0.02, 0.7), "charcoal")
        m.box((0.05, 0.06, 0.2), (sx * 0.315, -0.13, 0.59), "dark_grey")
    return m.obj("PilotSeat")


if __name__ == "__main__":
    run(__file__, build, META)

