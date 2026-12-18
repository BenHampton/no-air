"""Captain's suit: the old command-grade suit, broad and squared, with limbs as separate objects for posing."""
import math
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, T, octagon, run  # noqa: E402

META = {
    "order": 3,
    "scale": "human",
    "based_on": "An Apollo A7L-era suit crossed with the hard upper torso and waist ring of the later EMU: bubble "
                "helmet under a rear shell, chest control unit, a squared PLSS-sized backpack with an antenna "
                "mast, and the commander's stripes NASA added from Apollo 13 on, in the game's warning orange",
    "references": [
        "https://en.wikipedia.org/wiki/Apollo/Skylab_spacesuit",
        "https://en.wikipedia.org/wiki/Extravehicular_Mobility_Unit",
        "https://en.wikipedia.org/wiki/Primary_life_support_system",
        "https://www.nasa.gov/history/alsj/alsj-CDRStripes.html",
    ],
    "notes": "The captain. Faces +Y, 1.94 m to the helmet crest, antenna mast to 2.14 m. No armature: `ArmLeft`, "
             "`ArmRight`, `LegLeft` and `LegRight` have their origins at the shoulder and hip, and `ForearmLeft`, "
             "`ForearmRight`, `ShinLeft` and `ShinRight` are their children with origins at the elbow and knee; "
             "rotate them to pose the figure. `Markings` holds the command stripes fixed to the body (helmet "
             "crest, shoulder caps, backpack stripe); the bands on the upper arms and thighs are "
             "`MarkingsArmLeft`, `MarkingsArmRight`, `MarkingsLegLeft` and `MarkingsLegRight`, children of the "
             "limbs so they follow a pose.",
}

HIP_Z = 0.92
KNEE_Z = 0.5
SHOULDER_Z = 1.4
ELBOW_Z = 1.1
SHOULDER_X = 0.29
HIP_X = 0.11

HELMET_Z = 1.715      # centre of the bubble
HELMET_R = 0.185
PACK_Y = -0.275       # centre of the backpack
MAST_TOP_Z = 2.14

BOX_FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def loft(m, sections, mat, x=0.0, y=0.0):
    """Stacked chamfered-rectangle sections (z, width, depth, chamfer[, y offset]), skinned and capped."""
    verts = []
    for sec in sections:
        z, w, d, c = sec[:4]
        dy = sec[4] if len(sec) > 4 else 0.0
        verts += [(x + px, y + dy + py, z) for px, py in octagon(w, d, c)]
    faces = []
    for i in range(len(sections) - 1):
        a, b = i * 8, (i + 1) * 8
        faces += [(a + k, a + (k + 1) % 8, b + (k + 1) % 8, b + k) for k in range(8)]
    faces.append(tuple(range(8)))
    faces.append(tuple(range((len(sections) - 1) * 8, len(sections) * 8)))
    m.add(verts, faces, mat)


def loft_x(m, sections, mat, sx):
    """As loft, but stacked sideways: sections are (x, depth, height, chamfer, z), mirrored by sx."""
    verts = []
    for x, d, h, c, z in sections:
        verts += [(sx * x, py, z + pz) for py, pz in octagon(d, h, c)]
    faces = []
    for i in range(len(sections) - 1):
        a, b = i * 8, (i + 1) * 8
        faces += [(a + k, a + (k + 1) % 8, b + (k + 1) % 8, b + k) for k in range(8)]
    faces.append(tuple(range(8)))
    faces.append(tuple(range((len(sections) - 1) * 8, len(sections) * 8)))
    m.add(verts, faces, mat)


def ball(m, center, r, mat, segs=8):
    k = 0.7071
    m.lathe([(0.0, -r), (r * k, -r * k), (r, 0.0), (r * k, r * k), (0.0, r)], mat, segs=segs, xf=T(*center))


def hose(m, points, r, mat, segs=6):
    for p1, p2 in zip(points, points[1:]):
        m.tube(p1, p2, r, mat, segs=segs)


def wedge(m, profile, start, end, segs, mat):
    """Part of a lathe: (radius, z) points ending in a pole, swept from start to end degrees (0 is +Y,
    90 is +X) and closed on the inside, so it reads as a shell over whatever it wraps."""
    rows, verts = [], []
    for r, z in profile[:-1]:
        row = []
        for k in range(segs + 1):
            a = math.radians(start + (end - start) * k / segs)
            row.append(len(verts))
            verts.append((r * math.sin(a), r * math.cos(a), z))
        rows.append(row)
    pole = len(verts)
    verts.append((0.0, 0.0, profile[-1][1]))
    faces = []
    for a, b in zip(rows, rows[1:]):
        faces += [(a[k], a[k + 1], b[k + 1], b[k]) for k in range(segs)]
    faces += [(rows[-1][k], rows[-1][k + 1], pole) for k in range(segs)]
    faces += [(rows[0][k + 1], rows[0][k], pole) for k in range(segs)]      # underside
    faces.append(tuple(row[0] for row in rows) + (pole,))                    # the two cut faces
    faces.append(tuple(row[-1] for row in rows) + (pole,))
    m.add(verts, faces, mat)


def crest(m, arc, width, inner, mat):
    """A ridge over the helmet: arc is (degrees forward of straight up, outer radius) from front to back."""
    for (a1, r1), (a2, r2) in zip(arc, arc[1:]):
        verts = []
        for sx in (-width / 2, width / 2):
            for a, r in ((a1, r1), (a2, r2)):
                s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
                verts += [(sx, inner * s, HELMET_Z + inner * c), (sx, r * s, HELMET_Z + r * c)]
        m.add(verts, BOX_FACES, mat)


def build_body():
    m = Mesh()
    # pelvis, soft waist, hard upper torso
    loft(m, [(0.83, 0.26, 0.22, 0.07), (0.9, 0.4, 0.27, 0.06), (1.02, 0.41, 0.27, 0.05), (1.05, 0.37, 0.25, 0.05)],
         "hull_white")
    loft(m, [(1.04, 0.35, 0.24, 0.05), (1.06, 0.385, 0.265, 0.05), (1.08, 0.35, 0.24, 0.05),
             (1.1, 0.385, 0.265, 0.05), (1.12, 0.35, 0.24, 0.05)], "suit_tan")           # waist bellows
    loft(m, [(1.112, 0.42, 0.3, 0.06), (1.148, 0.42, 0.3, 0.06)], "dark_grey")            # waist ring
    loft(m, [(1.14, 0.4, 0.28, 0.05), (1.22, 0.43, 0.31, 0.05), (1.4, 0.47, 0.32, 0.05),
             (1.47, 0.46, 0.3, 0.08), (1.51, 0.36, 0.28, 0.1)], "hull_white")
    loft(m, [(0.975, 0.425, 0.285, 0.06), (1.015, 0.425, 0.285, 0.06)], "panel_grey")     # belt
    m.box((0.08, 0.03, 0.07), (0, 0.14, 0.995), "dark_grey")
    m.box((0.1, 0.05, 0.1), (-0.13, 0.15, 0.965), "suit_tan")                             # belt pouch
    m.box((0.105, 0.055, 0.03), (-0.13, 0.15, 1.005), "dark_grey")

    # collar and helmet
    m.lathe([(0.16, 1.495), (0.185, 1.51), (0.185, 1.535)], "dark_grey", segs=10)
    m.lathe([(0.172, 1.53), (0.178, 1.575), (0.15, 1.585)], "metal_light", segs=10)
    m.lathe([(0.14, 1.57), (0.178, 1.63), (HELMET_R, HELMET_Z), (0.165, 1.8), (0.11, 1.87), (0.0, 1.9)],
            "glass_dark", segs=10)
    wedge(m, [(0.165, 1.57), (0.192, 1.63), (0.199, HELMET_Z), (0.178, 1.805), (0.119, 1.879), (0.0, 1.91)],
          98, 262, 5, "hull_white")                                                        # rear shell
    for sx in (-1, 1):
        m.cyl(0.04, 0.03, (sx * 0.195, -0.01, 1.7), "panel_grey", axis="X", segs=6)       # shell pivots

    # chest control unit
    m.box((0.25, 0.08, 0.18), (0, 0.185, 1.285), "panel_grey")
    m.box((0.21, 0.015, 0.06), (0, 0.23, 1.33), "charcoal")
    for x, key in ((-0.06, "emit_green"), (0.0, "emit_green"), (0.06, "emit_amber")):
        m.box((0.03, 0.012, 0.028), (x, 0.24, 1.33), key)
    m.cyl(0.028, 0.03, (-0.065, 0.235, 1.245), "metal_light", axis="Y", segs=6)           # dial
    m.box((0.09, 0.025, 0.035), (0.055, 0.233, 1.245), "dark_grey")                       # switch guard
    for sx in (-1, 1):                                                                    # hoses to the backpack
        m.cyl(0.032, 0.05, (sx * 0.135, 0.185, 1.235), "metal_light", axis="X", segs=6)
        hose(m, [(sx * 0.15, 0.185, 1.235), (sx * 0.2, 0.15, 1.19), (sx * 0.215, 0.02, 1.165),
                 (sx * 0.2, -0.16, 1.1)], 0.02, "charcoal")

    # backpack
    m.box((0.5, 0.25, 0.66), (0, PACK_Y, 1.25), "panel_grey")
    m.box((0.44, 0.19, 0.15), (0, PACK_Y - 0.03, 1.655), "hull_white")                    # top unit
    m.box((0.52, 0.27, 0.035), (0, PACK_Y, 1.585), "dark_grey")                           # seam frames
    m.box((0.52, 0.27, 0.035), (0, PACK_Y, 0.935), "dark_grey")
    m.cyl(0.07, 0.42, (0, PACK_Y, 0.875), "metal_light", axis="X", segs=8)                # bottom tank
    for sx in (-1, 1):
        m.box((0.14, 0.02, 0.26), (sx * 0.165, PACK_Y - 0.13, 1.4), "dark_grey")          # recessed panels
        for i in range(2):
            m.box((0.13, 0.025, 0.04), (sx * 0.165, PACK_Y - 0.13, 1.05 + i * 0.09), "charcoal")  # vent slats
    m.cyl(0.045, 0.44, (0.275, PACK_Y, 1.28), "metal_light", segs=8)                      # side canister
    m.cyl(0.05, 0.03, (0.275, PACK_Y, 1.5), "dark_grey", segs=8)
    m.box((0.06, 0.06, 0.26), (-0.27, PACK_Y - 0.03, 1.52), "dark_grey")                  # antenna mount
    m.cyl(0.03, 0.08, (-0.27, PACK_Y - 0.03, 1.68), "metal_light", segs=6)
    m.cyl(0.011, MAST_TOP_Z - 1.7, (-0.27, PACK_Y - 0.03, (MAST_TOP_Z + 1.7) / 2), "metal_light", segs=5)
    m.cyl(0.02, 0.05, (-0.27, PACK_Y - 0.03, MAST_TOP_Z - 0.025), "charcoal", segs=5)
    return m.obj("SuitCaptain")


def build_markings(root):
    s = Mesh()
    crest(s, [(34, 0.2), (12, 0.216), (-14, 0.22), (-46, 0.22), (-80, 0.216), (-112, 0.208)], 0.075, 0.17, "warning")
    for sx in (-1, 1):                                                                    # shoulder caps
        loft_x(s, [(0.185, 0.25, 0.14, 0.04, 1.44), (0.33, 0.26, 0.14, 0.045, 1.44),
                   (0.405, 0.2, 0.08, 0.03, 1.405)], "warning", sx)
    s.box((0.13, 0.02, 0.6), (0, PACK_Y - 0.13, 1.25), "warning")                         # backpack stripe
    s.box((0.13, 0.02, 0.11), (0, PACK_Y - 0.12, 1.66), "warning")
    s.obj("Markings", root)


def band(parent, name, origin, r, z, height):
    s = Mesh()
    s.cyl(r, height, (origin[0], 0, z), "warning", segs=8)
    s.obj(name, parent, origin=origin)


def build_arm(root, sx, side):
    x = sx * SHOULDER_X
    arm = Mesh()
    ball(arm, (x, 0, SHOULDER_Z), 0.098, "suit_tan", segs=6)
    arm.tube((x, 0, SHOULDER_Z - 0.04), (x, 0, ELBOW_Z + 0.03), 0.083, "hull_white", segs=8, r2=0.074)
    ball(arm, (x, 0, ELBOW_Z), 0.079, "suit_tan", segs=6)
    arm_ob = arm.obj("Arm" + side, root, origin=(x, 0, SHOULDER_Z))
    band(arm_ob, "MarkingsArm" + side, (x, 0, SHOULDER_Z), 0.087, 1.24, 0.065)

    fore = Mesh()
    fore.tube((x, 0, ELBOW_Z - 0.02), (x, 0, 0.875), 0.074, "hull_white", segs=8, r2=0.064)
    fore.cyl(0.07, 0.035, (x, 0, 0.86), "metal_light", segs=8)                            # wrist ring
    fore.tube((x, 0, 0.845), (x, 0, 0.8), 0.062, "dark_grey", segs=8, r2=0.05)            # gauntlet
    loft(fore, [(0.685, 0.045, 0.075, 0.015), (0.72, 0.06, 0.1, 0.02), (0.8, 0.065, 0.1, 0.02)], "dark_grey",
         x=x, y=0.005)                                                                     # mitt
    fore.box((0.04, 0.04, 0.08), (x - sx * 0.012, 0.062, 0.765), "charcoal", rot=(-28, 0, 0))  # thumb
    if side == "Left":                                                                    # wrist checklist
        fore.box((0.025, 0.085, 0.1), (x + sx * 0.072, 0, 0.97), "panel_grey")
        fore.box((0.012, 0.06, 0.06), (x + sx * 0.085, 0, 0.975), "glass_dark")
    fore.obj("Forearm" + side, arm_ob, origin=(x, 0, ELBOW_Z))


def build_leg(root, sx, side):
    x = sx * HIP_X
    leg = Mesh()
    ball(leg, (x, 0, HIP_Z), 0.108, "suit_tan", segs=6)
    leg.tube((x, 0, HIP_Z - 0.05), (x, 0, KNEE_Z + 0.03), 0.107, "hull_white", segs=8, r2=0.093)
    ball(leg, (x, 0, KNEE_Z), 0.096, "suit_tan", segs=6)
    if side == "Left":                                                                    # thigh pocket
        leg.box((0.035, 0.12, 0.15), (x + sx * 0.1, 0.005, 0.6), "suit_tan")
    leg_ob = leg.obj("Leg" + side, root, origin=(x, 0, HIP_Z))
    band(leg_ob, "MarkingsLeg" + side, (x, 0, HIP_Z), 0.106, 0.72, 0.07)

    shin = Mesh()
    shin.tube((x, 0, KNEE_Z - 0.02), (x, 0, 0.2), 0.093, "hull_white", segs=8, r2=0.083)
    shin.box((0.12, 0.035, 0.13), (x, 0.082, 0.47), "panel_grey")                         # knee pad
    shin.cyl(0.093, 0.04, (x, 0, 0.22), "dark_grey", segs=8)                               # boot cuff
    loft(shin, [(0.03, 0.165, 0.32, 0.045, 0.05), (0.1, 0.165, 0.31, 0.05, 0.05), (0.15, 0.16, 0.21, 0.045, 0.005),
                (0.21, 0.165, 0.19, 0.045, 0.0)], "panel_grey", x=x)                      # boot
    shin.box((0.175, 0.335, 0.025), (x, 0.05, 0.026), "charcoal")                         # sole
    for i in range(3):
        shin.box((0.175, 0.065, 0.016), (x, -0.085 + i * 0.135, 0.008), "charcoal")       # treads
    shin.obj("Shin" + side, leg_ob, origin=(x, 0, KNEE_Z))


def build():
    root = build_body()
    build_markings(root)
    for sx, side in ((-1, "Left"), (1, "Right")):
        build_arm(root, sx, side)
        build_leg(root, sx, side)
    return root


if __name__ == "__main__":
    run(__file__, build, META)
