"""Oxygen tank: composite breathing-gas cylinder with valve, hand wheel and gauge."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 1,
    "scale": "cube",
    "based_on": "6.8 litre 300 bar composite SCBA breathing cylinder (about 155 to 162 mm diameter and 550 to "
                "650 mm long with its valve)",
    "references": [
        "https://survitecgroup.com/media/346490/s_compositecylinders_datasheets.pdf",
        "https://www.draeger.com/en_uk/Products/Compressed-Air-Breathing-Cylinders",
        "https://www.viking-life.com/products/firefighting-equipment/breathing-and-respiratory/cylinders/cylinder-68-liter-300-bar-composite-full-scott-safety/",
    ],
}


def build():
    m = Mesh()
    m.cyl(0.086, 0.06, (0, 0, 0.03), "charcoal", segs=10)            # rubber boot
    r = 0.079
    m.lathe([(0.06, 0.04), (r, 0.06), (r, 0.3), (r, 0.37), (r, 0.42), (0.062, 0.48), (0.03, 0.515), (0.024, 0.52), (0.024, 0.55)],
            ["hull_white", "hull_white", "warning", "hull_white", "hull_white", "hull_white", "metal_light", "metal_light"],
            segs=10)
    m.box((0.05, 0.05, 0.05), (0, 0, 0.57), "metal_light")           # valve block
    m.tube((0, 0.02, 0.57), (0, 0.065, 0.57), 0.014, "metal_light", segs=6)      # outlet
    m.tube((0.02, 0, 0.57), (0.05, 0, 0.57), 0.008, "metal_light", segs=6)       # hand wheel stem
    m.cyl(0.032, 0.018, (0.058, 0, 0.57), "warning", axis="X", segs=8)
    m.cyl(0.026, 0.02, (-0.035, 0, 0.57), "dark_grey", axis="X", segs=8)         # gauge
    m.cyl(0.02, 0.006, (-0.047, 0, 0.57), "glass_dark", axis="X", segs=8)
    return m.obj("OxygenTank")


if __name__ == "__main__":
    run(__file__, build, META)

