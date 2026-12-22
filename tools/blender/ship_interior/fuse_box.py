"""Fuse box: wall-mounted power distribution box with one cartridge fuse holder and a reroute lever."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, rounded_rect, run  # noqa: E402,F401

META = {
    "order": 9,
    "scale": "cube",
    "lift": 0.4,
    "wall": True,
    "based_on": "Open-fronted marine distribution boards and fused knife-switch disconnects: a steel tray with a "
                "clip holder for one large cartridge fuse, a throw lever, breakers and a pilot lamp",
    "references": [
        "https://en.wikipedia.org/wiki/Distribution_board",
        "https://en.wikipedia.org/wiki/Knife_switch",
        "https://en.wikipedia.org/wiki/Fuse_(electrical)",
    ],
    "notes": "Wall-mounted, so the origin is the centre of the mounting face (the back, on the XZ plane) and the "
             "box projects along +Y. `Box`, `Socket`, `Lever` and `StatusLight` are children of the root. "
             "`Socket` is the empty fuse holder; its origin is where the base of `equipment/fuse` goes, with "
             "the fuse upright. `Lever` is modelled down (off) and pivots about its local X at its origin. "
             "`StatusLight` is emissive.",
}

W, H = 0.4, 0.5
TRAY, RIM = 0.05, 0.12          # depth of the tray floor and of the rim
FUSE_X, FUSE_Y, FUSE_LEN = -0.09, 0.09, 0.2
LEVER = (0.1, 0.075, -0.02)


def build():
    m = Mesh()
    m.box((0.1, 0.05, 0.035), (0, 0.035, H / 2 + 0.017), "charcoal")         # conduit gland
    for sx in (-1, 1):                                                        # mounting ears
        for sz in (-1, 1):
            m.box((0.05, 0.012, 0.05), (sx * (W / 2 + 0.012), 0.006, sz * 0.19), "metal_light")
    root = m.obj("FuseBox")

    b = Mesh()
    b.box((W, TRAY, H), (0, TRAY / 2, 0), "dark_grey")
    t = 0.022
    for sx in (-1, 1):
        b.box((t, RIM - TRAY, H), (sx * (W / 2 - t / 2), (RIM + TRAY) / 2, 0), "dark_grey")
    for sz in (-1, 1):
        b.box((W - 2 * t, RIM - TRAY, t), (0, (RIM + TRAY) / 2, sz * (H / 2 - t / 2)), "dark_grey")
    b.box((W - 2 * t, 0.004, H - 2 * t), (0, TRAY + 0.002, 0), "charcoal")    # back plate
    b.box((0.012, 0.03, 0.34), (0.005, TRAY + 0.017, -0.02), "panel_grey")    # divider
    # soot round the blown fuse holder
    b.prism(rounded_rect(0.15, 0.3, 0.045), 0.003, "glass_dark", xf=T(FUSE_X + 0.005, TRAY + 0.0055, 0.03))
    for k in range(3):                                                        # breakers
        b.box((0.035, 0.03, 0.06), (0.06 + k * 0.045, TRAY + 0.019, -0.17), "panel_grey")
        b.box((0.016, 0.02, 0.02), (0.06 + k * 0.045, TRAY + 0.044, -0.185), "charcoal")
    b.box((0.13, 0.006, 0.035), (0.105, TRAY + 0.007, 0.115), "warning")      # label
    b.box((0.05, 0.014, 0.05), (0.105, TRAY + 0.011, 0.185), "charcoal")      # lamp base
    b.box((0.07, 0.02, 0.05), (LEVER[0], TRAY + 0.012, LEVER[2]), "panel_grey")  # switch base
    for sx in (-1, 1):
        b.box((0.01, 0.045, 0.05), (LEVER[0] + sx * 0.03, TRAY + 0.0225, LEVER[2] + 0.1), "metal_light")  # jaws
    b.obj("Box", root)

    s = Mesh()
    for sz in (-1, 1):
        z = sz * (FUSE_LEN / 2 - 0.022)
        s.box((0.1, 0.012, 0.04), (FUSE_X, TRAY + 0.01, z), "panel_grey")
        for sx in (-1, 1):
            s.box((0.008, 0.06, 0.03), (FUSE_X + sx * 0.045, TRAY + 0.034, z), "metal_light")   # clips
    s.box((0.03, 0.01, FUSE_LEN - 0.09), (FUSE_X, TRAY + 0.009, 0), "charcoal")
    s.obj("Socket", root, origin=(FUSE_X, FUSE_Y, -FUSE_LEN / 2))

    lev = Mesh()
    down = T(*LEVER) @ R("X", -35)                                            # arm points out and down
    lev.box((0.05, 0.03, 0.03), (0, 0, 0), "metal_light", xf=T(*LEVER))
    lev.box((0.012, 0.15, 0.022), (0, 0.075, 0), "metal_light", xf=down)
    lev.box((0.07, 0.035, 0.035), (0, 0.165, 0), "warning", xf=down)
    lev.obj("Lever", root, origin=LEVER)

    lamp = Mesh()
    lamp.cyl(0.018, 0.02, (0.105, TRAY + 0.028, 0.185), "emit_red", axis="Y")
    lamp.obj("StatusLight", root, origin=(0.105, TRAY + 0.02, 0.185))
    return root


if __name__ == "__main__":
    run(__file__, build, META)
