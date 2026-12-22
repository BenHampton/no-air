"""Keypad: wall-mounted code lock with twelve keys and a small display."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, rounded_rect, run  # noqa: E402,F401

META = {
    "order": 10,
    "scale": "cube",
    "lift": 0.3,
    "wall": True,
    "based_on": "Surface-mounted access control keypads (about 120 x 75 mm on a real door), enlarged to read at "
                "arm's length in first person: a sealed housing, a 3 x 4 key grid and a one-line display",
    "references": [
        "https://en.wikipedia.org/wiki/Keypad",
        "https://en.wikipedia.org/wiki/Electronic_lock",
    ],
    "notes": "Wall-mounted, so the origin is the centre of the mounting face (the back, on the XZ plane) and the "
             "keypad projects along +Y. `Body` and `Screen` are children of the root; `Screen` is emissive.",
}

W, H, D = 0.2, 0.3, 0.04
PITCH = 0.05
KEY = 0.036


def build():
    m = Mesh()
    m.box((W + 0.03, 0.008, H + 0.03), (0, 0.004, 0), "charcoal")             # wall plate
    root = m.obj("Keypad")

    b = Mesh()
    b.prism(rounded_rect(W, H, 0.02), D - 0.008, "dark_grey", xf=T(0, 0.008 + (D - 0.008) / 2, 0))
    b.box((0.17, 0.006, 0.07), (0, D + 0.003, 0.095), "charcoal")             # display bezel
    b.box((0.17, 0.004, 0.215), (0, D + 0.002, -0.0525), "accent_dark")       # key field
    for row in range(4):
        for col in range(3):
            mat = "panel_grey"
            if row == 3 and col != 1:
                mat = "warning" if col == 0 else "metal_light"                # clear and enter
            b.box((KEY, 0.008, KEY), ((col - 1) * PITCH, D + 0.006, 0.0225 - row * PITCH), mat)
    b.obj("Body", root)

    s = Mesh()
    s.box((0.145, 0.004, 0.046), (0, D + 0.007, 0.095), "emit_amber")
    s.obj("Screen", root, origin=(0, D + 0.005, 0.095))
    return root


if __name__ == "__main__":
    run(__file__, build, META)
