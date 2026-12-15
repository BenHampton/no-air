"""Ship in flight: the Kestrel's hull before the crash, for the intro. Built by ship_exterior.py."""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import run  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "ship_exterior", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ship_exterior.py"))
ship_exterior = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ship_exterior)

META = {
    "order": 4,
    "scale": "human",
    "based_on": "The same lifting-body shuttle as `ship_exterior` (Dream Chaser, HL-20), before the crash: "
                "both wings, every plate in place, the nose and the engine bells straight",
    "references": ship_exterior.META["references"],
    "notes": "For the intro only (`scenes/intro/crash_intro.tscn`). Same coordinates and size as "
             "`ship_exterior`, so the nose is at +Y. The hull is plugged with a dark box, so the cockpit window "
             "reads as glass and nothing shows through. `TornWing` is the wing the crash tears off, a separate "
             "object with its origin at the wing root; `ExteriorLight` is the lamp over the airlock door.",
}


def build():
    return ship_exterior.build(intact=True)


if __name__ == "__main__":
    run(__file__, build, META)
