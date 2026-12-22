"""Cockpit control console: sloped keyboard shelf, three displays, flight stick."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, arc, run  # noqa: E402

META = {
    "order": 2,
    "scale": "human",
    "based_on": "Soyuz descent-module cosmonaut console (Neptun family): one front panel carrying multifunction "
                "displays above rows of keys and guarded switches, here widened into a two-seat cockpit desk",
    "references": [
        "https://web.mit.edu/slava/space/essays/essay-tiapchenko4.htm",
        "https://en.wikipedia.org/wiki/Information_display_systems",
        "https://spectrum.ieee.org/digital-soyuz-return-could-be-rocky",
    ],
    "notes": "The operator stands or sits on the +Y side. `Screen` is the centre display (the ship computer terminal).",
}

W = 1.5
LIP = (0.375, 0.74)     # (y, z) front edge of the shelf
BREAK = (0.08, 0.80)    # where the shelf meets the display panel
TOP = (-0.2, 1.05)      # top edge of the display panel


def slope(a, b):
    """Frame for a sloped face from front point a to back point b (y, z): returns (xf, length) where
    local +Y runs down the slope towards a and local +Z is the face normal."""
    import math
    length = math.hypot(a[0] - b[0], a[1] - b[1])
    angle = math.degrees(math.atan2(a[1] - b[1], a[0] - b[0]))
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return T(0, mid[0], mid[1]) @ R("X", angle), length


def build():
    m = Mesh()
    m.box((W - 0.1, 0.6, 0.08), (0, -0.03, 0.04), "dark_grey")
    body = [(-0.375, 0.08), (0.2, 0.08), (0.2, 0.66), LIP[0:1] + (0.68,), LIP, BREAK, TOP, (-0.375, 1.05)]
    m.prism(body, W, "hull_white", plane="YZ")
    m.box((W + 0.04, 0.04, 0.06), (0, 0.375, 0.71), "dark_grey")           # front grab rail
    for sx in (-1, 1):                                                     # side access panels
        m.box((0.01, 0.4, 0.45), (sx * (W / 2 + 0.005), -0.1, 0.4), "panel_grey")
    m.box((0.5, 0.01, 0.4), (0, 0.205, 0.38), "panel_grey")                # knee panel
    m.box((0.5, 0.012, 0.05), (0, 0.206, 0.6), "warning")

    panel, plen = slope(BREAK, TOP)
    m.box((W - 0.08, plen - 0.04, 0.02), (0, 0, 0.005), "accent_dark", xf=panel)
    for sx in (-1, 1):
        m.box((0.36, 0.26, 0.02), (sx * 0.5, 0, 0.012), "glass_dark", xf=panel)
        m.box((0.05, 0.05, 0.02), (sx * 0.5 - 0.1, -0.02, 0.016), "emit_amber", xf=panel)

    shelf, slen = slope(LIP, BREAK)
    m.box((W - 0.08, slen - 0.05, 0.02), (0, 0, 0.002), "panel_grey", xf=shelf)
    m.box((0.46, 0.17, 0.02), (0, 0.0, 0.012), "charcoal", xf=shelf)       # keyboard
    for i in range(5):                                                     # guarded switches
        m.box((0.045, 0.06, 0.035), (-0.62 + i * 0.07, -0.04, 0.025), "warning" if i == 4 else "dark_grey", xf=shelf)
    m.box((0.1, 0.1, 0.03), (-0.5, 0.07, 0.02), "dark_grey", xf=shelf)     # throttle
    m.tube((-0.5, 0.07, 0.02), (-0.5, 0.03, 0.14), 0.014, "metal_light", xf=shelf)
    m.cyl(0.02, 0.07, (-0.5, 0.03, 0.15), "charcoal", axis="X", xf=shelf)
    m.box((0.12, 0.12, 0.03), (0.5, 0.02, 0.02), "dark_grey", xf=shelf)    # flight stick
    m.tube((0.5, 0.02, 0.03), (0.5, 0.0, 0.2), 0.018, "charcoal", xf=shelf)
    m.lathe(arc(0.025, 0.21, -90, 0, 3) + arc(0.025, 0.23, 0, 90, 3), "charcoal", xf=shelf @ T(0.5, -0.003, 0))
    m.box((0.03, 0.03, 0.02), (0.36, -0.06, 0.02), "emit_red", xf=shelf)
    m.box((0.03, 0.03, 0.02), (0.31, -0.06, 0.02), "emit_green", xf=shelf)
    root = m.obj("ControlConsole")

    s = Mesh()
    s.box((0.52, 0.3, 0.02), (0, 0, 0.014), "emit_green", xf=panel)
    s.obj("Screen", root, origin=panel @ __import__("mathutils").Vector((0, 0, 0.014)))
    return root


if __name__ == "__main__":
    run(__file__, build, META)

