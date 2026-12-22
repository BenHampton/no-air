"""Escape pod: bell-shaped capsule on landing legs with side hatch, portholes and a power cell socket."""
import math
import os
import sys

from mathutils import Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, rounded_rect, run  # noqa: E402,F401

META = {
    "order": 1,
    "scale": "human",
    "based_on": "Soyuz descent module (a 2.2 m diameter, 2.1 m tall 'headlight' capsule: shallow heat shield, "
                "bell-shaped hull narrowing to a top hatch, small portholes), stood on landing legs over a "
                "launch engine",
    "references": [
        "https://russianspaceweb.com/soyuz_sa.html",
        "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/The_Russian_Soyuz_spacecraft",
        "https://en.wikipedia.org/wiki/Reentry_capsule",
    ],
    "notes": "`Hatch` pivots about its local Z-ish hinge edge (the hull leans 10 degrees there). `PowerSocket` "
             "is where the power cell is installed; `SocketLight` and `Beacon` are emissive.",
}

SEGS = 24
FLAT = math.cos(math.pi / 12)    # the hull is drawn as twelve flats: a flat sits at this share of the radii below
ROUND = FLAT / math.cos(math.pi / SEGS)   # scales the round hull so that it touches the middle of each flat
BASE = 0.45                      # hull lift above the ground (legs, engine)
BELT_R, BELT_Z = 1.1, BASE + 0.5  # widest ring
MID_R, MID_Z = 0.95, BASE + 1.3
TOP_R, TOP_Z = 0.56, BASE + 1.95


def facet(angle, z, out=0.0):
    """Frame on the lower hull facet facing `angle` degrees (90 is +Y) at height z: local +Y is the
    outward normal, local +Z runs up the hull."""
    t = (z - BELT_Z) / (MID_Z - BELT_Z)
    inradius = (BELT_R + (MID_R - BELT_R) * t) * FLAT
    lean = math.degrees(math.atan2((BELT_R - MID_R) * FLAT, MID_Z - BELT_Z))
    return R("Z", angle - 90) @ T(0, inradius, z) @ R("X", lean) @ T(0, out, 0)


def build():
    m = Mesh()
    hull = [(0.0, BASE), (0.8, BASE + 0.04), (1.06, BASE + 0.2), (BELT_R, BASE + 0.36), (BELT_R, BELT_Z),
            (MID_R, MID_Z), (TOP_R, TOP_Z), (0.46, TOP_Z + 0.12), (0.0, TOP_Z + 0.12)]
    m.lathe(
        [(r * ROUND, z) for r, z in hull],
        ["charcoal", "charcoal", "dark_grey", "warning", "hull_white", "hull_white", "panel_grey", "panel_grey"],
        segs=SEGS)
    m.cyl(0.34, 0.06, (0, 0, TOP_Z + 0.15), "dark_grey")              # top hatch ring
    m.tube((0, 0, BASE + 0.05), (0, 0, 0.08), 0.22, "dark_grey", r2=0.36)  # launch engine bell
    for a in (45, 135, 225, 315):                                            # landing legs
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        foot = Vector((1.38 * ca, 1.38 * sa, 0.0))
        m.tube((1.0 * ca, 1.0 * sa, BASE + 0.3), foot + Vector((0, 0, 0.05)), 0.045, "metal_light")
        m.tube((0.7 * ca, 0.7 * sa, BASE + 0.05), foot + Vector((0, 0, 0.05)), 0.03, "metal_light")
        m.cyl(0.16, 0.05, foot + Vector((0, 0, 0.025)), "dark_grey")
    for a in (0, 180):                                                       # thruster blocks
        xf = facet(a, BELT_Z + 0.15)
        m.box((0.2, 0.08, 0.16), (0, 0.03, 0), "dark_grey", xf=xf)
        for sx in (-1, 1):
            m.tube((sx * 0.05, 0.07, 0), (sx * 0.12, 0.14, 0), 0.025, "charcoal", r2=0.04, xf=xf)
    for a in (60, 120):                                                      # portholes
        xf = facet(a, BELT_Z + 0.5)
        m.cyl(0.15, 0.06, (0, 0.0, 0), "dark_grey", axis="Y", xf=xf)
        m.cyl(0.11, 0.06, (0, 0.012, 0), "glass_dark", axis="Y", xf=xf)
    hatch_xf = facet(90, BELT_Z + 0.42)
    m.prism(rounded_rect(0.52, 0.72, 0.1), 0.06, "dark_grey", xf=hatch_xf)        # hatch frame
    m.box((0.3, 0.05, 0.05), (0, 0.02, 0.2), "panel_grey", xf=facet(90, BASE + 0.25))   # step
    m.tube((0.2, 0, TOP_Z + 0.1), (0.42, -0.1, TOP_Z + 0.75), 0.012, "metal_light")  # whip antenna
    sock_xf = facet(30, BELT_Z + 0.4)
    m.box((0.4, 0.06, 0.5), (0, 0.0, 0), "warning", xf=sock_xf)              # socket surround
    root = m.obj("EscapePod")

    h = Mesh()
    h.prism(rounded_rect(0.44, 0.64, 0.08), 0.05, "hull_white", xf=hatch_xf @ T(0, 0.05, 0))
    h.cyl(0.1, 0.03, (0, 0.07, 0.12), "glass_dark", axis="Y", xf=hatch_xf)
    h.box((0.22, 0.04, 0.04), (0, 0.09, -0.12), "warning", xf=hatch_xf)
    h.obj("Hatch", root, origin=hatch_xf @ Vector((-0.22, 0.05, 0)))

    s = Mesh()
    s.box((0.32, 0.03, 0.42), (0, 0.025, 0), "charcoal", xf=sock_xf)
    for sx in (-1, 1):
        s.box((0.04, 0.03, 0.2), (sx * 0.09, 0.035, -0.03), "metal_light", xf=sock_xf)
    sock = s.obj("PowerSocket", root, origin=sock_xf @ Vector((0, 0.03, 0)))
    li = Mesh()
    li.box((0.1, 0.02, 0.04), (0, 0.05, 0.15), "emit_red", xf=sock_xf)
    li.obj("SocketLight", sock, origin=sock_xf @ Vector((0, 0.05, 0.15)))

    b = Mesh()
    b.cyl(0.06, 0.1, (0, 0, TOP_Z + 0.23), "emit_red", r2=0.04)
    b.obj("Beacon", root, origin=(0, 0, TOP_Z + 0.18))
    return root


if __name__ == "__main__":
    run(__file__, build, META)

