"""Wall-mounted emergency light: caged bulkhead fitting with an emissive lens."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, rounded_rect, run  # noqa: E402,F401

META = {
    "order": 5,
    "scale": "cube",
    "lift": 0.3,
    "wall": True,
    "based_on": "oval caged marine bulkhead light (real fittings run about 175 x 130 x 100 mm to 254 x 118 mm): "
                "cast back plate, lens dome and a wire guard",
    "references": [
        "https://www.aquafax.co.uk/products/ag-oval-caged-bulkhead-light-in-brass-no-bulb-vl-112",
        "https://uk.rs-online.com/web/p/bulkhead-lights/7055470",
    ],
    "notes": "Wall-mounted, so the origin is the centre of the mounting face (the back, on the XZ plane) and the "
             "fitting projects along +Y. The preview shows it on a stand-in wall panel. `Lens` is emissive.",
}


def build():
    m = Mesh()
    m.prism(rounded_rect(0.25, 0.14, 0.04), 0.015, "charcoal", xf=T(0, 0.0075, 0))
    m.prism(rounded_rect(0.21, 0.11, 0.035), 0.035, "panel_grey", xf=T(0, 0.0325, 0))
    m.box((0.05, 0.035, 0.03), (0, 0.0275, 0.062), "dark_grey")       # cable gland
    bar = 0.008
    for x in (-0.05, 0.0, 0.05):                                      # guard hoops
        m.box((bar, bar, 0.1), (x, 0.1, 0), "charcoal")
        for sz in (-1, 1):
            m.box((bar, 0.058, bar), (x, 0.075, sz * 0.046), "charcoal")
    m.box((0.2, bar, bar), (0, 0.1, 0), "charcoal")
    for sx in (-1, 1):
        m.box((bar, 0.058, bar), (sx * 0.096, 0.075, 0), "charcoal")
    root = m.obj("EmergencyLight")

    lens = Mesh()
    lens.prism(rounded_rect(0.18, 0.08, 0.03), 0.04, "emit_red", taper=0.8, xf=T(0, 0.07, 0))
    lens.obj("Lens", root, origin=(0, 0.05, 0))
    return root


if __name__ == "__main__":
    run(__file__, build, META)

