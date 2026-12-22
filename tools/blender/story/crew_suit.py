"""Crew suit: a suited crew member standing with arms at the sides, limbs as separate objects, for the intro."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, T, arc, run  # noqa: E402

META = {
    "order": 2,
    "scale": "human",
    "based_on": "The same Apollo A7L-type suit as `pilot_suit` (bubble helmet with a dark visor, chest control "
                "unit, PLSS-sized backpack), worn and upright, with the red commander's stripes NASA added "
                "from Apollo 13 on done in the game's one warning colour",
    "references": [
        "https://en.wikipedia.org/wiki/Apollo/Skylab_spacesuit",
        "https://en.wikipedia.org/wiki/Primary_life_support_system",
        "https://www.nasa.gov/history/alsj/alsj-CDRStripes.html",
    ],
    "notes": "Faces +Y, 1.84 m tall. No armature: `ArmLeft`, `ArmRight`, `LegLeft` and `LegRight` have their "
             "origins at the shoulder and hip, and `ForearmLeft`, `ForearmRight`, `ShinLeft` and `ShinRight` "
             "are their children with origins at the elbow and knee; rotate them to pose the figure. "
             "`CommandStripe` is the captain's marking (helmet crest, shoulder caps, chest and backpack "
             "bands); hide it for any other crew member.",
}

HIP_Z = 0.92
KNEE_Z = 0.5
SHOULDER_Z = 1.4
ELBOW_Z = 1.1
SHOULDER_X = 0.29
HIP_X = 0.11
BODY_ROUND = 0.07     # corner radius of the torso, hips and backpack blocks
BODY_SEGS = 3
LIMB_ROUND = 0.045    # how far the ends of the limb segments are rounded
LIMB_SEGS = 3


def block(m, size, center, mat, xf=None):
    """One of the big rounded blocks of the body."""
    m.box(size, center, mat, xf=xf, bevel=BODY_ROUND, bevel_segs=BODY_SEGS)


def limb(m, p1, p2, r, r2):
    """A limb segment, rounded off at both ends."""
    m.tube(p1, p2, r, "hull_white", r2=r2, bevel=LIMB_ROUND, bevel_segs=LIMB_SEGS)


def helmet(m, z, crown, xf):
    """Bubble helmet with its neck at height z and a crown `crown` high, and the visor set into its front."""
    m.lathe(arc(0.045, z + 0.08, -90, 0, 4, centre=0.13, height=0.08) + arc(0.175, z + 0.2, 0, 90, 8, height=crown),
            "hull_white", xf=xf)
    visor = (arc(0.04, z + 0.095, -90, 0, 4, centre=0.125, height=0.05)
             + arc(0.045, z + 0.205, 0, 90, 4, centre=0.12, height=0.055))
    m.lathe(visor, "glass_dark", xf=xf @ T(0, 0.05, 0))


def build():
    m = Mesh()
    block(m, (0.42, 0.28, 0.2), (0, 0, 0.98), "hull_white")                                     # hips
    block(m, (0.46, 0.28, 0.44), (0, 0, 1.26), "hull_white")                                    # torso
    m.box((0.22, 0.07, 0.16), (0, 0.165, 1.27), "panel_grey")                         # chest control unit
    m.box((0.05, 0.03, 0.05), (0.06, 0.2, 1.3), "emit_green")
    m.cyl(0.15, 0.05, (0, 0.01, 1.5), "dark_grey")                            # neck ring
    helmet(m, 1.52, 0.12, T(0, 0, 0))
    block(m, (0.46, 0.25, 0.62), (0, -0.26, 1.24), "panel_grey")                                # backpack
    block(m, (0.46, 0.2, 0.18), (0, -0.235, 1.64), "hull_white")                                # purge unit
    m.tube((0.12, 0.2, 1.24), (0.25, -0.2, 1.16), 0.022, "charcoal")          # hose
    root = m.obj("CrewSuit")

    s = Mesh()
    s.box((0.07, 0.3, 0.03), (0, 0.0, 1.835), "warning")                              # helmet crest
    s.box((0.07, 0.03, 0.16), (0, -0.165, 1.76), "warning")
    s.box((0.48, 0.3, 0.09), (0, 0, 1.43), "warning")                                 # shoulder yoke
    for sx in (-1, 1):
        s.box((0.2, 0.24, 0.12), (sx * SHOULDER_X, 0, 1.44), "warning")               # shoulder caps
    s.box((0.47, 0.3, 0.07), (0, 0, 1.08), "warning")                                 # waist band
    s.box((0.14, 0.02, 0.6), (0, -0.39, 1.24), "warning")                             # backpack stripe
    s.obj("CommandStripe", root)

    for sx, side in ((-1, "Left"), (1, "Right")):
        x = sx * SHOULDER_X
        arm = Mesh()
        limb(arm, (x, 0, SHOULDER_Z), (x, 0, ELBOW_Z), 0.078, 0.068)
        arm_ob = arm.obj("Arm" + side, root, origin=(x, 0, SHOULDER_Z))
        fore = Mesh()
        limb(fore, (x, 0, ELBOW_Z), (x, 0, 0.84), 0.066, 0.056)
        fore.cyl(0.063, 0.03, (x, 0, 0.83), "dark_grey")                      # wrist ring
        fore.box((0.1, 0.08, 0.14), (x, 0.01, 0.75), "dark_grey", bevel=0.035, bevel_segs=3)                   # glove
        fore.obj("Forearm" + side, arm_ob, origin=(x, 0, ELBOW_Z))

        x = sx * HIP_X
        leg = Mesh()
        limb(leg, (x, 0, HIP_Z), (x, 0, KNEE_Z), 0.097, 0.085)
        leg_ob = leg.obj("Leg" + side, root, origin=(x, 0, HIP_Z))
        shin = Mesh()
        limb(shin, (x, 0, KNEE_Z), (x, 0, 0.12), 0.082, 0.07)
        shin.box((0.14, 0.3, 0.13), (x, 0.05, 0.065), "panel_grey", bevel=0.045, bevel_segs=3)                 # boot
        shin.box((0.14, 0.3, 0.03), (x, 0.05, 0.015), "charcoal")                     # sole
        shin.obj("Shin" + side, leg_ob, origin=(x, 0, KNEE_Z))
    return root


if __name__ == "__main__":
    run(__file__, build, META)
