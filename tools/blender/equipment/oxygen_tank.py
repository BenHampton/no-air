"""Oxygen tank: composite breathing-gas cylinder with valve, hand wheel and gauge."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, arc, run  # noqa: E402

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


FOOT_STEPS = 3        # profile steps round the bottom edge of the cylinder
SHOULDER_STEPS = 6    # profile steps over the shoulder, up to the neck


def build():
    m = Mesh()
    m.cyl(0.086, 0.06, (0, 0, 0.03), "charcoal")            # rubber boot
    r = 0.079
    foot = arc(0.02, 0.06, -90, 0, FOOT_STEPS, centre=r - 0.02)
    shoulder = arc(r - 0.024, 0.42, 0, 90, SHOULDER_STEPS, centre=0.024, height=0.1)
    m.lathe(foot + [(r, 0.3), (r, 0.37)] + shoulder + [(0.024, 0.55)],
            ["hull_white"] * (FOOT_STEPS + 1) + ["warning"] + ["hull_white"] * (SHOULDER_STEPS + 1)
            + ["metal_light"])
    m.box((0.05, 0.05, 0.05), (0, 0, 0.57), "metal_light")           # valve block
    m.tube((0, 0.02, 0.57), (0, 0.065, 0.57), 0.014, "metal_light")      # outlet
    m.tube((0.02, 0, 0.57), (0.05, 0, 0.57), 0.008, "metal_light")       # hand wheel stem
    m.cyl(0.032, 0.018, (0.058, 0, 0.57), "warning", axis="X")
    m.cyl(0.026, 0.02, (-0.035, 0, 0.57), "dark_grey", axis="X")         # gauge
    m.cyl(0.02, 0.006, (-0.047, 0, 0.57), "glass_dark", axis="X")
    return m.obj("OxygenTank")


if __name__ == "__main__":
    run(__file__, build, META)

