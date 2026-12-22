"""The surveyor's suit: a slim field-survey suit with a visored long helmet, limbs as separate objects."""
import math
import os
import sys

from mathutils import Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, R, T, rounded_rect, run  # noqa: E402

META = {
    "order": 4,
    "scale": "human",
    "based_on": "A light planetary walking suit in the line of NASA's Mark III and Z-2 prototypes and the "
                "Apollo A7LB: a hard upper torso over soft limbs with convoluted (bellows) joints, a low "
                "slim backpack, and the Apollo lunar visor assembly's gold sun visor pulled half down over "
                "the pressure visor; the survey fittings (helmet scope, chest slate, hip sample case) are "
                "the game's own",
    "references": [
        "https://en.wikipedia.org/wiki/Mark_III_(space_suit)",
        "https://en.wikipedia.org/wiki/Z_series_space_suits",
        "https://en.wikipedia.org/wiki/Apollo/Skylab_spacesuit",
    ],
    "notes": "Faces +Y, 1.83 m tall, the slimmest of the three crew suits. No armature: `ArmLeft`, `ArmRight`, "
             "`LegLeft` and `LegRight` have their origins at the shoulder and hip, and `ForearmLeft`, "
             "`ForearmRight`, `ShinLeft` and `ShinRight` are their children with origins at the elbow and "
             "knee; rotate them to pose the figure. `Markings` holds the surveyor's teal on the body (chest "
             "sash and satchel strap, satchel flap, backpack band); the teal forearm sleeves and knee "
             "patches are faces of the forearm and shin objects so that they follow the joints. The scope, "
             "satchel and wrist unit are all on the figure's left.",
}

HIP_Z = 0.92
KNEE_Z = 0.5
SHOULDER_Z = 1.4
ELBOW_Z = 1.1
SHOULDER_X = 0.27
HIP_X = 0.11

NECK_Z = 1.495
HELMET_LEAN = 10.0          # degrees the helmet tips forward
TORSO_SEGS = 24
VISOR_FACETS = (0, 1, 2, 3, 4, 20, 21, 22, 23)   # the nine front facets of the 24-sided helmet: a 135 degree wrap
HELMET_FINE = 3             # rows the helmet is rounded with, per row of HELMET

# (z, half width, half depth, y centre) sections, bottom to top
PELVIS = [(0.83, 0.09, 0.085, 0.0), (0.88, 0.168, 0.115, 0.0), (0.96, 0.178, 0.12, 0.0), (1.03, 0.16, 0.112, 0.0)]
TORSO = [
    (1.02, 0.16, 0.112, 0.0), (1.045, 0.15, 0.104, 0.0), (1.07, 0.159, 0.111, 0.0), (1.095, 0.149, 0.104, 0.0),
    (1.13, 0.162, 0.114, 0.005), (1.24, 0.18, 0.128, 0.012), (1.36, 0.188, 0.128, 0.008),
    (1.44, 0.165, 0.118, 0.0), (1.49, 0.115, 0.105, -0.005),
]
# helmet sections in the helmet's own frame (origin at the neck ring, before the forward lean)
HELMET = [
    (0.01, 0.112, 0.118, 0.005), (0.045, 0.136, 0.165, 0.02), (0.12, 0.15, 0.2, 0.034),
    (0.21, 0.15, 0.2, 0.03), (0.285, 0.124, 0.162, 0.012), (0.325, 0.068, 0.09, 0.0), (0.337, 0.0, 0.0, 0.0),
]
SUN_VISOR_Z = (0.14, 0.285)         # helmet-frame heights the gold visor covers, bottom and top
SUN_VISOR_ROWS = 7


def _angle(k, segs):
    """Angle of vertex column k, placed so that facet 0 is flat towards +Y (as Mesh.lathe does)."""
    step = 2 * math.pi / segs
    return math.pi / 2 - step / 2 + k * step


def section_at(sections, z):
    """Interpolated (half width, half depth, y centre) of a section list at height z."""
    for a, b in zip(sections, sections[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
    edge = sections[0] if z < sections[0][0] else sections[-1]
    return edge[1:]


def rounded(sections, fine):
    """The same sections with `fine` rows per row, on a smooth curve through the originals."""
    def point(i):
        return sections[min(max(i, 0), len(sections) - 1)]

    out = []
    for i in range(len(sections) - 1):
        p0, p1, p2, p3 = point(i - 1), point(i), point(i + 1), point(i + 2)
        for j in range(fine):
            t = j / fine
            out.append(tuple(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(sections[-1])
    return out


def surface_point(sections, z, angle, offset=0.0):
    rx, ry, cy = section_at(sections, z)
    return Vector(((rx + offset) * math.cos(angle), cy + (ry + offset) * math.sin(angle), z))


def loft(m, sections, mat, segs=TORSO_SEGS, xf=None):
    """Stack of elliptical sections. mat is one key, one key per band, or a function of (band, facet)."""
    rows, verts = [], []
    for z, rx, ry, cy in sections:
        if rx < 1e-6:
            rows.append([len(verts)])
            verts.append((0, cy, z))
        else:
            rows.append(list(range(len(verts), len(verts) + segs)))
            verts += [(rx * math.cos(_angle(k, segs)), cy + ry * math.sin(_angle(k, segs)), z) for k in range(segs)]
    faces, mats = [], []

    def key(band, facet):
        if callable(mat):
            return mat(band, facet)
        return mat if isinstance(mat, str) else mat[band]

    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        for k in range(segs):
            k2 = (k + 1) % segs
            if len(b) == 1:
                faces.append((a[k], a[k2], b[0]))
            elif len(a) == 1:
                faces.append((a[0], b[k2], b[k]))
            else:
                faces.append((a[k], a[k2], b[k2], b[k]))
            mats.append(key(i, k))
    for row, band in ((rows[0], 0), (rows[-1], len(rows) - 2)):
        if len(row) > 1:
            faces.append(tuple(row))
            mats.append(key(band, 0))
    m.add(verts, faces, mats, xf)


def shell(m, outer, inner, mat, wrap=False, xf=None):
    """Closed thin shell between two point grids (rows of columns). wrap joins the last column to the first."""
    n_rows, n_cols = len(outer), len(outer[0])
    verts = [p for row in outer for p in row] + [p for row in inner for p in row]

    def o(r, c):
        return r * n_cols + c % n_cols

    def i(r, c):
        return n_rows * n_cols + r * n_cols + c % n_cols

    faces = []
    for c in range(n_cols if wrap else n_cols - 1):
        for r in range(n_rows - 1):
            faces.append((o(r, c), o(r, c + 1), o(r + 1, c + 1), o(r + 1, c)))
            faces.append((i(r, c), i(r + 1, c), i(r + 1, c + 1), i(r, c + 1)))
        faces.append((o(0, c), i(0, c), i(0, c + 1), o(0, c + 1)))
        faces.append((o(n_rows - 1, c), o(n_rows - 1, c + 1), i(n_rows - 1, c + 1), i(n_rows - 1, c)))
    if not wrap:
        for r in range(n_rows - 1):
            faces.append((o(r, 0), o(r + 1, 0), i(r + 1, 0), i(r, 0)))
            faces.append((o(r, n_cols - 1), i(r, n_cols - 1), i(r + 1, n_cols - 1), o(r + 1, n_cols - 1)))
    m.add(verts, faces, mat, xf)


def build_body():
    m = Mesh()
    loft(m, PELVIS, ["suit_tan", "hull_white", "hull_white"])
    loft(m, [(1.0, 0.172, 0.123, 0.0), (1.04, 0.172, 0.123, 0.0)], "dark_grey")                 # belt
    m.box((0.07, 0.03, 0.05), (0, 0.118, 1.02), "metal_light")                                  # buckle
    loft(m, TORSO, ["suit_tan"] * 4 + ["hull_white"] * 4)                                       # soft waist, hard chest
    for sx in (-1, 1):
        m.cyl(0.066, 0.07, (sx * 0.195, 0, SHOULDER_Z), "metal_light", axis="X")   # shoulder bearing

    # chest slate, high on the left chest, and the air inlet low on the right
    slate = T(-0.078, 0.128, 1.335) @ R("Z", 20) @ R("X", -8)
    m.box((0.14, 0.05, 0.105), (0, -0.005, 0), "dark_grey", xf=slate)
    m.box((0.105, 0.016, 0.07), (-0.008, 0.024, 0.006), "glass_dark", xf=slate)
    m.box((0.018, 0.016, 0.018), (0.056, 0.024, 0.03), "emit_green", xf=slate)
    m.cyl(0.032, 0.05, (0.158, 0.035, 1.17), "metal_light", axis="X")
    m.pipe([(0.186, 0.035, 1.17), (0.19, -0.06, 1.12), (0.13, -0.15, 1.09)], 0.02, "charcoal")

    # backpack: slim, tapered to the rear, worn low
    m.prism(rounded_rect(0.3, 0.42, 0.06), 0.18, "panel_grey", taper=0.84, xf=T(0, -0.18, 1.19) @ R("Z", 180))
    m.cyl(0.048, 0.25, (0, -0.165, 1.42), "metal_light", axis="X")             # top tank
    m.box((0.17, 0.02, 0.17), (0, -0.272, 1.15), "dark_grey")                                   # radiator panel
    for z in (1.115, 1.185):
        m.box((0.13, 0.02, 0.022), (0, -0.282, z), "charcoal")
    m.pipe([(0.085, -0.2, 1.42), (0.11, -0.245, 1.53), (0.045, -0.2, 1.6)], 0.02, "charcoal")

    # helmet: long, tipped forward, wrap-around visor with the gold sun visor half down
    head = T(0, 0, NECK_Z) @ R("X", -HELMET_LEAN)
    m.cyl(0.128, 0.04, (0, 0.004, 0.0), "metal_light", segs=TORSO_SEGS, xf=head)                # neck ring
    helmet = rounded(HELMET, HELMET_FINE)
    loft(m, helmet, lambda band, facet: ("glass_dark" if band // HELMET_FINE in (1, 2) and facet in VISOR_FACETS
                                         else "hull_white"), xf=head)
    columns = [_angle(k, TORSO_SEGS) for k in range(-4, 6)]
    low, high = SUN_VISOR_Z
    rows = [low + (high - low) * j / (SUN_VISOR_ROWS - 1) for j in range(SUN_VISOR_ROWS)]
    shell(m, [[surface_point(helmet, z, a, 0.016) for a in columns] for z in rows],
          [[surface_point(helmet, z, a, 0.002) for a in columns] for z in rows], "visor_gold", xf=head)
    m.box((0.13, 0.05, 0.1), (0, -0.165, 0.1), "panel_grey", xf=head)                           # rear vent
    m.cyl(0.04, 0.03, (0.15, 0.03, 0.17), "metal_light", axis="X", xf=head)     # visor pivot

    # scope pod on the left of the helmet
    m.box((0.04, 0.06, 0.05), (-0.168, 0.03, 0.195), "dark_grey", xf=head)
    m.tube((-0.2, -0.05, 0.215), (-0.2, 0.12, 0.215), 0.03, "dark_grey", xf=head)
    m.tube((-0.2, 0.12, 0.215), (-0.2, 0.165, 0.215), 0.038, "metal_light", xf=head)
    m.tube((-0.2, 0.15, 0.215), (-0.2, 0.171, 0.215), 0.028, "glass_dark", xf=head)
    m.box((0.035, 0.05, 0.035), (-0.192, 0.085, 0.16), "panel_grey", xf=head)                   # range lamp
    m.box((0.022, 0.014, 0.022), (-0.192, 0.113, 0.16), "emit_amber", xf=head)

    # sample satchel on the left hip, behind the arm
    satchel = T(-0.228, -0.15, 0.93) @ R("Z", 10)
    m.box((0.085, 0.19, 0.17), (0, 0, 0), "panel_grey", xf=satchel)
    m.box((0.02, 0.05, 0.035), (-0.05, 0, -0.005), "metal_light", xf=satchel)                   # clasp
    return m.obj("SuitSurveyor"), satchel


def build_markings(root, satchel):
    m = Mesh()
    # sash: a tilted band round the chest, high on the right shoulder and low on the left hip
    outer, inner = [[], []], [[], []]
    for k in range(TORSO_SEGS):
        a = _angle(k, TORSO_SEGS)
        z = 1.265
        for _ in range(4):
            z = 1.265 + 0.8 * section_at(TORSO, z)[0] * math.cos(a)
        for row, dz in enumerate((-0.032, 0.032)):
            outer[row].append(surface_point(TORSO, z + dz, a, 0.01))
            inner[row].append(surface_point(TORSO, z + dz, a, -0.02))
    shell(m, outer, inner, "crew_teal", wrap=True)
    m.tube((-0.16, -0.02, 1.14), satchel @ Vector((0.01, 0.03, 0.08)), 0.02, "crew_teal")   # satchel strap
    m.box((0.095, 0.2, 0.025), (0, 0, 0.09), "crew_teal", xf=satchel)                           # satchel flap
    m.box((0.02, 0.2, 0.09), (-0.045, 0, 0.045), "crew_teal", xf=satchel)
    m.box((0.262, 0.02, 0.055), (0, -0.267, 1.33), "crew_teal")                                 # backpack band
    m.obj("Markings", root)


def build_arm(root, sx, side):
    x = sx * SHOULDER_X
    arm = Mesh()
    arm.sphere(0.072, (x, 0, SHOULDER_Z), "hull_white")
    arm.lathe(
        [(0.056, 1.37), (0.066, 1.345), (0.055, 1.32), (0.061, 1.315), (0.055, 1.16), (0.05, 1.15), (0.061, 1.125),
         (0.05, 1.1)],
        ["suit_tan"] * 2 + ["hull_white"] * 2 + ["suit_tan"] * 3, xf=T(x, 0, 0))
    arm.sphere(0.054, (x, 0, ELBOW_Z), "suit_tan")
    arm_ob = arm.obj("Arm" + side, root, origin=(x, 0, SHOULDER_Z))

    fore = Mesh()
    fore.lathe(
        [(0.05, 1.1), (0.06, 1.075), (0.05, 1.05), (0.056, 1.045), (0.048, 0.875), (0.046, 0.85), (0.04, 0.815)],
        ["suit_tan"] * 2 + ["crew_teal"] * 2 + ["dark_grey"] * 2, xf=T(x, 0, 0))
    fore.cyl(0.054, 0.03, (x, 0, 0.862), "metal_light")                         # wrist ring
    fore.box((0.046, 0.086, 0.085), (x, 0.006, 0.785), "dark_grey")                             # palm
    fore.box((0.04, 0.08, 0.075), (x - sx * 0.008, 0.012, 0.715), "charcoal", rot=(8, sx * 12, 0))   # mitt
    fore.box((0.03, 0.035, 0.065), (x - sx * 0.012, 0.058, 0.768), "charcoal", rot=(24, 0, 0))  # thumb
    if sx < 0:
        fore.box((0.03, 0.062, 0.075), (x + sx * 0.052, 0, 0.955), "dark_grey")                 # wrist unit
        fore.box((0.014, 0.046, 0.052), (x + sx * 0.068, 0, 0.955), "glass_dark")
    fore.obj("Forearm" + side, arm_ob, origin=(x, 0, ELBOW_Z))


def build_leg(root, sx, side):
    x = sx * HIP_X
    leg = Mesh()
    leg.sphere(0.09, (x, 0, HIP_Z), "suit_tan")
    leg.lathe(
        [(0.09, 0.905), (0.092, 0.85), (0.087, 0.845), (0.072, 0.575), (0.065, 0.565), (0.077, 0.535), (0.064, 0.5)],
        ["suit_tan"] + ["hull_white"] * 2 + ["suit_tan"] * 3, xf=T(x, 0, 0))
    leg.sphere(0.068, (x, 0, KNEE_Z), "suit_tan")
    if sx > 0:
        leg.box((0.03, 0.095, 0.13), (x + 0.07, 0, 0.72), "suit_tan", rot=(0, -3, 0))           # thigh pocket
    leg_ob = leg.obj("Leg" + side, root, origin=(x, 0, HIP_Z))

    shin = Mesh()
    shin.lathe(
        [(0.064, 0.5), (0.076, 0.47), (0.064, 0.44), (0.07, 0.435), (0.072, 0.36), (0.055, 0.17), (0.064, 0.15),
         (0.055, 0.125)],
        ["suit_tan"] * 2 + ["hull_white"] * 3 + ["suit_tan"] * 2, xf=T(x, 0, 0))
    shin.box((0.072, 0.03, 0.1), (x, 0.057, 0.385), "crew_teal", rot=(-2, 0, 0))                # knee patch
    boot = T(x, 0, 0)
    shin.prism([(-0.078, 0.03), (0.165, 0.03), (0.182, 0.065), (0.13, 0.105), (0.065, 0.135), (-0.078, 0.135)],
               0.108, "panel_grey", plane="YZ", xf=boot)
    shin.box((0.116, 0.035, 0.05), (x, 0.168, 0.055), "dark_grey")                              # toe cap
    shin.box((0.118, 0.275, 0.024), (x, 0.05, 0.024), "charcoal")                               # sole
    shin.box((0.126, 0.075, 0.02), (x, -0.05, 0.01), "charcoal")                                # heel
    for y in (0.06, 0.14):
        shin.box((0.126, 0.04, 0.02), (x, y, 0.01), "charcoal")                                # treads
    shin.obj("Shin" + side, leg_ob, origin=(x, 0, KNEE_Z))


def build():
    root, satchel = build_body()
    build_markings(root, satchel)
    for sx, side in ((-1, "Left"), (1, "Right")):
        build_arm(root, sx, side)
        build_leg(root, sx, side)
    return root


if __name__ == "__main__":
    run(__file__, build, META)
