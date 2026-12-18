"""Engineer: the Kestrel's engineer, a stocky maintenance robot, limbs as separate objects."""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, octagon, run  # noqa: E402

META = {
    "order": 5,
    "scale": "human",
    "based_on": "A worn maintenance robot in the proportions of a heavy work suit: the exposed pivot discs, box "
                "limbs and actuator struts of industrial arms and humanoid test rigs such as Robonaut 2 and "
                "Valkyrie, a flat sensor head with an optic bar on a bare neck actuator, three-digit grippers, "
                "pad feet, and a rear power and air plant with pipework, a valve wheel and a hand pump",
    "references": [
        "https://en.wikipedia.org/wiki/Robonaut",
        "https://en.wikipedia.org/wiki/Valkyrie_(robot)",
        "https://en.wikipedia.org/wiki/Primary_life_support_system",
    ],
    "notes": "Faces +Y, 1.8 m tall. Same rig as `crew_suit`: no armature; `ArmLeft`, `ArmRight`, `LegLeft` and "
             "`LegRight` have their origins at the shoulder and hip, and `ForearmLeft`, `ForearmRight`, "
             "`ShinLeft` and `ShinRight` are their children with origins at the elbow and knee; rotate them to "
             "pose the figure. `Markings` holds the engineer's ochre on the body (head band, chest rails, "
             "pelvis band, backpack frame); the ochre forearm and shin plates are part of the limb meshes so "
             "that they move with them. The lamp is on the figure's right (+X).",
}

HIP_Z = 0.92
KNEE_Z = 0.5
SHOULDER_Z = 1.4
ELBOW_Z = 1.1
SHOULDER_X = 0.3
HIP_X = 0.12

PACK_Y = -0.27          # centre of the backpack
PACK_BACK_Y = -0.38     # rear face of the backpack
CHEST_FRONT_Y = 0.17    # front face of the torso
TORSO = [(-0.19, -0.2), (0.19, -0.2), (0.25, -0.08), (0.25, 0.14), (0.2, 0.2), (-0.2, 0.2), (-0.25, 0.14),
         (-0.25, -0.08)]  # front outline of the torso about z = 1.3


def pipe(m, points, r, mat, segs=4):
    for a, b in zip(points, points[1:]):
        m.tube(a, b, r, mat, segs=segs)


def build_body():
    m = Mesh()
    m.box((0.32, 0.22, 0.13), (0, 0, 0.93), "dark_grey")                                # pelvis block
    for sx in (-1, 1):
        m.box((0.09, 0.05, 0.09), (sx * 0.09, 0.13, 0.93), "panel_grey")                # bolted tool boxes
        m.tube((sx * 0.11, 0.0, 0.99), (sx * 0.13, 0.0, 1.11), 0.015, "charcoal", segs=4)   # waist actuators
        m.cyl(0.07, 0.1, (sx * 0.27, 0, SHOULDER_Z), "metal_light", axis="X", segs=8)   # shoulder mounts
        m.tube((sx * 0.07, -0.06, 1.5), (sx * 0.06, -0.05, 1.62), 0.013, "charcoal", segs=4)  # neck cables
    m.cyl(0.075, 0.13, (0, 0, 1.05), "metal_light", segs=8)                             # waist swivel
    m.cyl(0.125, 0.035, (0, 0, 1.09), "dark_grey", segs=8)                              # swivel ring
    m.prism(TORSO, 0.34, "hull_white", xf=T(0, 0, 1.3))                                  # torso chassis
    m.box((0.2, 0.02, 0.23), (0, CHEST_FRONT_Y + 0.008, 1.33), "panel_grey")            # chest hatch
    m.box((0.07, 0.05, 0.17), (-0.05, CHEST_FRONT_Y + 0.035, 1.34), "dark_grey")        # control unit
    m.box((0.03, 0.02, 0.025), (-0.05, CHEST_FRONT_Y + 0.065, 1.395), "emit_green")
    m.cyl(0.02, 0.03, (-0.05, CHEST_FRONT_Y + 0.065, 1.31), "charcoal", axis="Y", segs=6)    # dial
    for z in (1.27, 1.31, 1.35):
        m.box((0.075, 0.016, 0.02), (0.045, CHEST_FRONT_Y + 0.02, z), "charcoal")       # hatch vent slats
    for sx in (-1, 1):
        m.box((0.03, 0.1, 0.05), (sx * 0.2, 0, 1.52), "dark_grey")                      # lifting lugs

    m.cyl(0.11, 0.03, (0, 0, 1.515), "dark_grey", segs=8)                               # neck collar
    m.cyl(0.055, 0.13, (0, 0, 1.56), "metal_light", segs=6)                             # neck actuator
    m.prism(octagon(0.37, 0.19, 0.045), 0.3, "hull_white", xf=T(0, 0.03, 1.7))          # sensor head
    m.box((0.3, 0.03, 0.08), (0, 0.185, 1.68), "glass_dark")                            # optic bar
    m.cyl(0.042, 0.05, (-0.085, 0.205, 1.68), "dark_grey", axis="Y", segs=8)            # lens barrel
    m.cyl(0.03, 0.012, (-0.085, 0.232, 1.68), "glass_dark", axis="Y", segs=8)
    m.cyl(0.011, 0.012, (-0.085, 0.24, 1.68), "emit_green", axis="Y", segs=6)           # the one live point
    for x in (0.03, 0.075, 0.12):
        m.box((0.02, 0.016, 0.06), (x, 0.2, 1.68), "dark_grey")                         # sensor grille
    m.box((0.39, 0.08, 0.03), (0, 0.185, 1.745), "dark_grey")                           # brow hood
    m.box((0.02, 0.14, 0.07), (-0.195, 0.02, 1.68), "charcoal")                         # side vent
    m.box((0.22, 0.05, 0.11), (0, -0.14, 1.69), "panel_grey")                           # rear head housing
    m.cyl(0.045, 0.13, (0.232, 0.1, 1.7), "dark_grey", axis="Y", segs=8)                # lamp
    m.cyl(0.036, 0.012, (0.232, 0.169, 1.7), "emit_amber", axis="Y", segs=8)            # lamp lens
    pipe(m, [(-0.08, -0.2, 1.56), (-0.08, -0.18, 1.64), (-0.06, -0.16, 1.69)], 0.018, "charcoal")  # head cable

    m.box((0.42, 0.22, 0.54), (0, PACK_Y, 1.27), "panel_grey")                           # power and air plant
    m.box((0.34, 0.17, 0.045), (0, PACK_Y, 1.56), "dark_grey")                            # pack lid
    m.cyl(0.075, 0.4, (0, PACK_Y, 0.955), "metal_light", axis="X", segs=8)              # air tank
    m.box((0.2, 0.016, 0.17), (-0.07, PACK_BACK_Y - 0.008, 1.42), "dark_grey")          # access panel
    for z in (1.39, 1.45):
        m.box((0.15, 0.016, 0.03), (-0.07, PACK_BACK_Y - 0.02, z), "charcoal")          # vent slats
    m.box((0.13, 0.016, 0.1), (-0.09, PACK_BACK_Y - 0.008, 1.12), "suit_tan")           # replacement plate

    wheel = T(0.09, PACK_BACK_Y - 0.05, 1.16) @ R("X", 90)                              # valve wheel
    m.lathe([(0.052, -0.009), (0.07, -0.009), (0.07, 0.009), (0.052, 0.009), (0.052, -0.009)], "rust", segs=6,
            xf=wheel)
    for angle in (0, 90):
        m.box((0.11, 0.014, 0.018), (0.09, PACK_BACK_Y - 0.05, 1.16), "rust", rot=(0, angle + 45, 0))
    m.cyl(0.022, 0.06, (0.09, PACK_BACK_Y - 0.03, 1.16), "metal_light", axis="Y", segs=6)
    y = PACK_BACK_Y - 0.018
    pipe(m, [(0.09, y, 1.16), (0.09, y, 1.34), (0.15, y, 1.42), (0.15, y, 1.57), (0.15, -0.255, 1.6)], 0.018,
         "metal_light")                                                                 # pipe up to the lid
    pipe(m, [(0.09, y, 1.16), (0.09, y, 0.99)], 0.018, "metal_light")                   # down to the tank

    m.tube((0.24, PACK_Y, 1.0), (0.24, PACK_Y, 1.2), 0.03, "metal_light", segs=6)       # hand pump barrel
    m.box((0.05, 0.07, 0.05), (0.235, PACK_Y, 1.21), "dark_grey")                       # pump pivot
    m.tube((0.25, PACK_Y, 1.21), (0.265, -0.315, 1.47), 0.016, "dark_grey", segs=6)      # pump lever
    m.tube((0.2635, -0.311, 1.445), (0.2685, -0.326, 1.53), 0.022, "charcoal", segs=6)  # lever grip

    m.box((0.1, 0.12, 0.19), (-0.262, PACK_Y, 1.3), "charcoal")                         # spare cell
    for z in (1.2, 1.4):
        m.box((0.115, 0.135, 0.03), (-0.262, PACK_Y, z), "hull_white")                  # cell end caps
    m.box((0.016, 0.07, 0.03), (-0.31, PACK_Y, 1.265), "emit_green")                    # cell charge bar
    return m.obj("SuitEngineer")


def build_markings(root):
    s = Mesh()
    s.box((0.38, 0.31, 0.03), (0, 0.03, 1.737), "crew_ochre")                           # head band
    s.box((0.33, 0.23, 0.04), (0, 0, 0.965), "crew_ochre")                              # pelvis band
    front = CHEST_FRONT_Y + 0.008
    for sx in (-1, 1):
        s.box((0.04, 0.02, 0.33), (sx * 0.15, front, 1.31), "crew_ochre")               # chest rails
        s.box((0.03, 0.03, 0.68), (sx * 0.195, PACK_BACK_Y - 0.015, 1.27), "crew_ochre")  # pack frame uprights
    s.box((0.34, 0.02, 0.04), (0, front, 1.165), "crew_ochre")                          # chest cross rail
    for z in (0.945, 1.24, 1.595):
        s.box((0.42, 0.03, 0.03), (0, PACK_BACK_Y - 0.015, z), "crew_ochre")            # pack frame rails
    s.obj("Markings", root)


def build_arm(root, sx, side):
    x = sx * SHOULDER_X
    arm = Mesh()
    cowl = "suit_tan" if sx < 0 else "hull_white"                                       # left cowl is a replacement
    arm.prism(octagon(0.2, 0.2, 0.055), 0.13, cowl, plane="YZ", xf=T(x + sx * 0.02, 0, SHOULDER_Z + 0.01))
    arm.cyl(0.045, 0.02, (x + sx * 0.09, 0, SHOULDER_Z), "dark_grey", axis="X", segs=6)  # pivot cap
    arm.prism(octagon(0.14, 0.14, 0.035), 0.22, "panel_grey", plane="XY", xf=T(x, 0, 1.22))  # upper arm
    arm.box((0.02, 0.09, 0.1), (x + sx * 0.066, 0, 1.23), "dark_grey")                  # service hatch
    arm.cyl(0.075, 0.17, (x, 0, ELBOW_Z), "metal_light", axis="X", segs=8)              # elbow pivot
    arm_ob = arm.obj("Arm" + side, root, origin=(x, 0, SHOULDER_Z))

    fore = Mesh()
    fore.prism(octagon(0.155, 0.155, 0.035), 0.2, "dark_grey", plane="XY", xf=T(x, 0, 0.97))  # forearm
    fore.box((0.17, 0.17, 0.07), (x, 0, 0.99), "crew_ochre")                            # abrasion plate
    fore.tube((x, -0.105, 1.06), (x, -0.105, 0.9), 0.014, "metal_light", segs=4)        # actuator rod
    fore.tube((x, -0.105, 0.95), (x, -0.105, 0.885), 0.024, "charcoal", segs=6)         # actuator sleeve
    fore.cyl(0.05, 0.05, (x, 0, 0.855), "metal_light", segs=6)                          # wrist
    fore.box((0.07, 0.12, 0.065), (x, 0, 0.805), "dark_grey")                           # palm
    for y in (-0.038, 0.038):
        fore.box((0.028, 0.034, 0.11), (x + sx * 0.024, y, 0.73), "panel_grey", rot=(0, -sx * 8, 0))  # digits
    fore.box((0.028, 0.04, 0.095), (x - sx * 0.024, 0, 0.735), "panel_grey", rot=(0, sx * 8, 0))  # opposing digit
    fore.obj("Forearm" + side, arm_ob, origin=(x, 0, ELBOW_Z))


def build_leg(root, sx, side):
    x = sx * HIP_X
    leg = Mesh()
    leg.cyl(0.09, 0.15, (x + sx * 0.03, 0, HIP_Z), "metal_light", axis="X", segs=8)     # hip pivot
    leg.prism(octagon(0.175, 0.175, 0.04), 0.34, "hull_white", plane="XY", taper=1.12, xf=T(x, 0, 0.72))  # thigh
    leg.box((0.19, 0.19, 0.025), (x, 0, 0.6), "dark_grey")                              # thigh seam band
    leg.cyl(0.082, 0.2, (x, 0, KNEE_Z), "metal_light", axis="X", segs=8)                # knee pivot
    if sx < 0:
        leg.box((0.1, 0.016, 0.12), (x - 0.005, 0.098, 0.74), "suit_tan")               # replacement plate
    else:
        leg.box((0.07, 0.03, 0.05), (x, 0.1, 0.75), "dark_grey")                        # tool clamp
        leg.box((0.035, 0.018, 0.2), (x, 0.118, 0.74), "metal_light")                   # racked wrench
        leg.box((0.07, 0.02, 0.045), (x, 0.118, 0.85), "metal_light")
    leg_ob = leg.obj("Leg" + side, root, origin=(x, 0, HIP_Z))

    shin = Mesh()
    shin.prism(octagon(0.165, 0.165, 0.035), 0.32, "dark_grey", plane="XY", taper=1.08, xf=T(x, 0, 0.3))  # shin
    shin.box((0.15, 0.045, 0.13), (x, 0.095, KNEE_Z), "panel_grey")                     # knee guard
    shin.box((0.115, 0.025, 0.17), (x, 0.093, 0.3), "crew_ochre")                       # shin plate
    shin.tube((x, -0.1, 0.44), (x, -0.115, 0.05), 0.016, "metal_light", segs=4)         # heel strut
    shin.tube((x, -0.101, 0.4), (x, -0.108, 0.24), 0.027, "charcoal", segs=6)           # strut sleeve
    shin.cyl(0.05, 0.19, (x, 0, 0.105), "metal_light", axis="X", segs=6)                # ankle pivot
    shin.box((0.14, 0.33, 0.06), (x, 0.04, 0.065), "panel_grey")                        # foot frame
    shin.box((0.15, 0.06, 0.07), (x, 0.225, 0.07), "dark_grey")                         # toe guard
    shin.box((0.19, 0.24, 0.035), (x, 0.15, 0.0175), "charcoal")                        # toe pad
    shin.box((0.17, 0.11, 0.035), (x, -0.1, 0.0175), "charcoal")                        # heel pad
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
