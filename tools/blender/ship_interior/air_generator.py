"""Air generator: a life-support rack with an electrolysis cell stack and the big pump button."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, arc, run  # noqa: E402

META = {
    "order": 1,
    "scale": "human",
    "based_on": "ISS Oxygen Generation System rack (a 2.0 x 1.05 x 0.86 m standard payload rack holding an "
                "electrolysis cell stack in a pressure dome, plumbing and a power supply), laid out as a "
                "skid-mounted industrial unit with a hand pump pedestal",
    "references": [
        "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/Node-3_Cupola/Oxygen_Generation_System_Rack",
        "https://en.wikipedia.org/wiki/International_Standard_Payload_Rack",
        "https://ntrs.nasa.gov/api/citations/20150016494/downloads/20150016494.pdf",
    ],
    "notes": "`Button` moves down along its local Z. `GaugeFill` has its origin at the bottom of the bar, "
             "so scaling it on Z shows charge. `StatusLight` and `AlarmLight` are emissive and can be recoloured.",
}

CAB_X = -0.3      # cabinet centre
CAB_FRONT = 0.14  # y of the cabinet front face
DOME_STEPS = 6    # profile steps round the pressure dome
TANK_STEPS = 4    # profile steps round each end of the accumulator tank


def build():
    m = Mesh()
    # skid
    m.box((1.56, 0.96, 0.1), (0, 0, 0.05), "dark_grey")
    m.box((1.6, 1.0, 0.03), (0, 0, 0.075), "warning")

    # rack cabinet
    m.box((0.95, 0.62, 1.75), (CAB_X, -0.17, 0.975), "hull_white")
    m.box((0.85, 0.02, 0.5), (CAB_X, CAB_FRONT + 0.005, 1.55), "accent_dark")       # instrument panel
    m.box((0.12, 0.02, 0.42), (CAB_X - 0.3, CAB_FRONT + 0.015, 1.55), "glass_dark")  # gauge slot
    m.box((0.3, 0.02, 0.2), (CAB_X + 0.2, CAB_FRONT + 0.015, 1.63), "glass_dark")    # readout
    for i in range(4):                                                              # switches
        m.box((0.05, 0.03, 0.07), (CAB_X + 0.08 + i * 0.08, CAB_FRONT + 0.02, 1.42), "warning" if i == 0 else "panel_grey")
    for i in range(3):                                                              # vent slats
        m.box((0.85, 0.03, 0.04), (CAB_X, CAB_FRONT + 0.005, 1.1 + i * 0.07), "dark_grey")
    for sx in (-1, 1):                                                              # lower side panels
        m.box((0.16, 0.02, 0.8), (CAB_X + sx * 0.36, CAB_FRONT + 0.005, 0.55), "panel_grey")
    m.box((0.4, 0.4, 0.15), (CAB_X + 0.15, -0.17, 1.925), "dark_grey")              # exhaust duct
    m.cyl(0.14, 0.02, (CAB_X + 0.15, -0.17, 2.0), "charcoal")
    m.cyl(0.07, 0.04, (CAB_X - 0.3, -0.17, 1.87), "dark_grey")              # alarm lamp base

    # pump pedestal
    m.box((0.5, 0.36, 0.9), (CAB_X, CAB_FRONT + 0.18, 0.55), "panel_grey")
    m.box((0.42, 0.01, 0.12), (CAB_X, CAB_FRONT + 0.365, 0.86), "warning")
    m.cyl(0.18, 0.03, (CAB_X, CAB_FRONT + 0.18, 1.015), "warning")
    m.cyl(0.15, 0.05, (CAB_X, CAB_FRONT + 0.18, 1.025), "charcoal")

    # electrolysis cell stack in its pressure dome
    sx, sy = 0.48, -0.14
    dome = arc(0.2, 1.1, 0, 90, DOME_STEPS, centre=0.04)
    m.lathe([(0.24, 0.1), (0.24, 0.55), (0.24, 0.72)] + dome + [(0.0, 1.3)],
            ["panel_grey", "warning"] + ["panel_grey"] * (DOME_STEPS + 2), xf=T(sx, sy, 0))
    for z in (0.2, 1.08):
        m.cyl(0.28, 0.05, (sx, sy, z), "dark_grey")
    # pipes: stack top to cabinet, stack to accumulator
    m.pipe([(sx, sy, 1.28), (sx, sy, 1.54), (CAB_X + 0.47, sy, 1.54)], 0.04, "dark_grey")
    m.cyl(0.06, 0.03, (CAB_X + 0.49, sy, 1.54), "metal_light", axis="X")
    # accumulator tank on the skid in front of the stack
    ax, ay, az = 0.42, 0.3, 0.3
    m.lathe(arc(0.06, -0.22, -90, 0, TANK_STEPS, centre=0.09) + arc(0.06, 0.22, 0, 90, TANK_STEPS, centre=0.09),
            "hull_white", xf=T(ax, ay, az) @ R("Y", 90))
    m.cyl(0.155, 0.06, (ax + 0.12, ay, az), "warning", axis="X")
    for dx in (-0.18, 0.2):
        m.box((0.05, 0.26, 0.14), (ax + dx, ay, 0.17), "dark_grey")
    m.pipe([(ax - 0.1, ay, az + 0.12), (ax - 0.1, ay, 0.68), (CAB_X + 0.25, ay, 0.68)], 0.03, "dark_grey")
    m.tube((ax + 0.1, ay - 0.1, az), (sx, sy + 0.2, 0.4), 0.03, "dark_grey")
    root = m.obj("AirGenerator")

    b = Mesh()
    b.cyl(0.12, 0.07, (CAB_X, CAB_FRONT + 0.18, 1.085), "emit_red")
    b.obj("Button", root, origin=(CAB_X, CAB_FRONT + 0.18, 1.05))

    g = Mesh()
    g.box((0.08, 0.015, 0.38), (CAB_X - 0.3, CAB_FRONT + 0.03, 1.55), "emit_green")
    g.obj("GaugeFill", root, origin=(CAB_X - 0.3, CAB_FRONT + 0.03, 1.36))

    s = Mesh()
    s.cyl(0.045, 0.03, (CAB_X - 0.1, CAB_FRONT + 0.03, 1.66), "emit_green", axis="Y")
    s.obj("StatusLight", root, origin=(CAB_X - 0.1, CAB_FRONT + 0.015, 1.66))

    a = Mesh()
    a.lathe([(0.055, 1.89)] + arc(0.03, 1.95, 0, 90, 3, centre=0.02), "emit_red",
            xf=T(CAB_X - 0.3, -0.17, 0))
    a.obj("AlarmLight", root, origin=(CAB_X - 0.3, -0.17, 1.89))
    return root


if __name__ == "__main__":
    run(__file__, build, META)
