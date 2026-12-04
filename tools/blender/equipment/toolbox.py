"""Toolbox: steel cantilever toolbox, closed, with twin carry handles."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402,F401

META = {
    "order": 2,
    "scale": "cube",
    "based_on": "5-tray steel cantilever toolbox, 530 x 200 x 200 mm closed (two lidded top trays over two "
                "trays and a base tub, linked by pivot arms on each end)",
    "references": [
        "https://lasertools.co.uk/Product/1310/Tool-Box-5-Tray-525mm-22inch",
        "https://products.elora.de/en/Cantilever-Tool-Box-with-5-trays-800L-810L.html",
        "https://hoffmann-group.com/p/693460-5%402F530",
    ],
}


def build():
    m = Mesh()
    L = 0.53
    m.box((L, 0.2, 0.095), (0, 0, 0.0475), "warning")                # base tub
    m.box((L - 0.01, 0.19, 0.01), (0, 0, 0.1), "charcoal")           # shadow gap
    for sy in (-1, 1):
        m.box((L, 0.097, 0.042), (0, sy * 0.0505, 0.126), "warning")  # middle trays
        m.box((L - 0.01, 0.09, 0.008), (0, sy * 0.0505, 0.151), "charcoal")
        m.box((L, 0.097, 0.042), (0, sy * 0.0505, 0.176), "warning")  # lidded top trays
        m.box((L - 0.06, 0.07, 0.006), (0, sy * 0.0505, 0.2), "dark_grey")  # lid pressing
        # folding handle on each lid, meeting over the centre seam
        y = sy * 0.012
        m.tube((-0.1, y, 0.245), (0.1, y, 0.245), 0.007, "metal_light", segs=6)
        for sx in (-1, 1):
            m.tube((sx * 0.1, sy * 0.03, 0.197), (sx * 0.1, y, 0.245), 0.006, "metal_light", segs=6)
        for sx in (-1, 1):                                           # cantilever arms on the ends
            x = sx * (L / 2 + 0.004)
            m.tube((x, sy * 0.075, 0.035), (x, sy * 0.02, 0.175), 0.009, "metal_light", segs=4)
            m.tube((x, sy * 0.03, 0.06), (x, sy * 0.085, 0.13), 0.009, "metal_light", segs=4)
    for sx in (-1, 1):
        m.box((0.05, 0.012, 0.05), (sx * 0.15, 0.103, 0.1), "charcoal")  # front latches
    return m.obj("Toolbox")


if __name__ == "__main__":
    run(__file__, build, META)

