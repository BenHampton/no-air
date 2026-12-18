"""Interior dressing: the wreck damage that lines the greybox cockpit and main bay of the crashed ship."""
import math
import os
import random
import sys

from mathutils import Matrix, Vector

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import Mesh, run  # noqa: E402

META = {
    "order": 7,
    "scale": "human",
    "based_on": "Spacecraft and submarine interiors after a casualty: exposed frames and ceiling beams, pipe and "
                "conduit runs, a dropped air duct, pulled wall panels, a blown junction box and a suit rack with "
                "one suit gone (ISS module racks and standoffs, flooded-compartment photographs)",
    "references": [
        "https://en.wikipedia.org/wiki/International_Standard_Payload_Rack",
        "https://en.wikipedia.org/wiki/Destiny_(ISS_module)",
        "https://en.wikipedia.org/wiki/Bulkhead_(partition)",
    ],
    "notes": "Visual dressing only, written in the coordinates of `scenes/ship/ship.tscn` (x along the ship, nose "
             "at -x; y up; the airlock on the +z side) for the interior x -5.7..5.7, y 0.05..3.0, z -2.7..2.7. "
             "The nose is at +Y, so the scene turns it to face -X, like the exterior. Nothing is emissive: the "
             "wreck is dead apart from the scene's lights and spark points. The airlock chamber, both doorways "
             "and the walking routes are left clear, and nothing overhead hangs below 2.1 m where the player can "
             "walk. The archway to the aft corridor in the end wall (1.2 wide, 2.1 high) is framed and left open. "
             "The suit rack, the fallen duct and the toppled locker get collision boxes in the scene.",
}

# The interior this dresses, in the ship scene's coordinates. Matches Hull/Interior in ship.tscn.
X0, X1 = -5.7, 5.7
FLOOR, CEILING = 0.05, 3.0
SIDE = 2.7
BULKHEAD = (-2.1, -1.9)          # west and east faces of the wall between cockpit and main bay
CHAMBER_X = (2.1, 3.9)           # outer faces of the airlock chamber walls
CHAMBER_Z = 0.9
RIB_X = [-5.0, -3.0, -1.0, 1.0, 3.0, 5.0]
RIB_WIDTH = 0.12
PANEL = 0.03                     # thickness of a wall panel
LOWER = (0.1, 0.85)              # the two rows of wall panels
UPPER = (0.95, 2.25)
MARK = 0.006                     # thickness of a flat mark (stain, scratch)
MARK_OFF = 0.003                 # how far a mark stands off its surface, against z-fighting
DUCT_Z = (-1.6, -1.2)
DUCT_Y = (2.72, 2.98)
RACK_X = (-1.7, -0.1)
RACK_Z = 2.3
ARCH = 0.6                       # half-width of the archway to the aft corridor. Matches Hull/AftDoorway
ARCH_TRIM = 0.12


def P(x, y, z):
    """A point in the ship scene's coordinates, as asset coordinates (nose at +Y, +Z up)."""
    return (-z, -x, y)


def rot(axis, degrees):
    """Rotation about one of the ship scene's axes."""
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def move(x, y, z):
    return Matrix.Translation((x, y, z))


def gbox(m, x, y, z, mat):
    """Box between two corners given as (low, high) pairs in the ship scene's coordinates."""
    x, y, z = sorted(x), sorted(y), sorted(z)
    size = (z[1] - z[0], x[1] - x[0], y[1] - y[0])
    center = (-(z[0] + z[1]) / 2, -(x[0] + x[1]) / 2, (y[0] + y[1]) / 2)
    m.box(size, center, mat)


def sbox(m, size, xf, mat):
    """Box of the given (x, y, z) size centred on the origin, placed by a ship-scene matrix."""
    sx, sy, sz = (s / 2 for s in size)
    verts = [P(*(xf @ Vector((x, y, z)))) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    m.add(verts, faces, mat)


def seg(m, a, b, r, mat, segs=6):
    m.tube(P(*a), P(*b), r, mat, segs=segs)


def cable(m, points, r, mat, segs=5):
    for a, b in zip(points, points[1:]):
        seg(m, a, b, r, mat, segs)


def patch(m, surface, at, points, mat, sign=1.0, off=MARK_OFF):
    """Flat convex mark standing just off a surface. surface is 'floor' (points are (x, z), at is y),
    'wall_z' (points are (x, y), at is z) or 'wall_x' (points are (z, y), at is x). sign is the direction
    into the room along the surface normal."""
    place = {
        "floor": lambda a, b, d: (a, d, b),
        "wall_z": lambda a, b, d: (a, b, d),
        "wall_x": lambda a, b, d: (d, b, a),
    }[surface]
    n = len(points)
    verts = [P(*place(a, b, at + sign * off)) for a, b in points]
    verts += [P(*place(a, b, at + sign * (off + MARK))) for a, b in points]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    faces += [tuple(range(n)), tuple(range(n, 2 * n))]
    m.add(verts, faces, mat)


def blob(rng, cx, cy, rx, ry, n=8):
    """Irregular convex outline for a stain or scorch."""
    points = []
    for k in range(n):
        a = 2 * math.pi * k / n
        j = rng.uniform(0.82, 1.0)
        points.append((cx + rx * j * math.cos(a), cy + ry * j * math.sin(a)))
    return points


def stroke(a, b, width):
    """Outline of a straight scratch from a to b on a surface."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    return [(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)]


# ---------------------------------------------------------------- structure

def frames(m):
    """Wall ribs and the ceiling beams that join them."""
    for x in RIB_X:
        xs = (x - RIB_WIDTH / 2, x + RIB_WIDTH / 2)
        in_chamber = CHAMBER_X[0] < x < CHAMBER_X[1]
        gbox(m, xs, (FLOOR, CEILING), (-SIDE, -SIDE + 0.08), "dark_grey")
        if not in_chamber:
            gbox(m, xs, (FLOOR, CEILING), (SIDE - 0.08, SIDE), "dark_grey")
        beam_end = CHAMBER_Z if in_chamber else SIDE
        gbox(m, xs, (CEILING - 0.1, CEILING), (-SIDE, beam_end), "dark_grey")
        for z in (-SIDE + 0.08, beam_end - 0.08 - 0.2) if not in_chamber else (-SIDE + 0.08,):   # gussets
            gbox(m, (x - 0.03, x + 0.03), (CEILING - 0.3, CEILING - 0.1), (z, z + 0.2), "charcoal")


def side_panel(m, side, x, y, state, rng):
    """One wall panel on a side wall (side is +1 for the airlock side)."""
    wall = side * SIDE
    face = side * (SIDE - PANEL)
    x = (x[0] + 0.015, x[1] - 0.015)
    cx, cy = (x[0] + x[1]) / 2, (y[0] + y[1]) / 2
    if state == "missing":
        gbox(m, x, y, (wall, side * (SIDE - 0.008)), "charcoal")
        for k, mat in enumerate(("warning", "metal_light", "dark_grey")):     # the runs behind it
            py = y[0] + (y[1] - y[0]) * (0.25 + 0.25 * k)
            seg(m, (x[0], py, side * (SIDE - 0.035)), (x[1], py, side * (SIDE - 0.035)), 0.018, mat, 5)
        gbox(m, (cx - 0.03, cx + 0.03), y, (wall, side * (SIDE - 0.05)), "dark_grey")
        return
    mat = "hull_white" if state == "white" else ("panel_grey" if rng.random() < 0.65 else "hull_white")
    if state == "askew":
        # Hanging from one top corner, the other fixings gone.
        xf = (move(x[0] + 0.05, y[1] - 0.05, side * (SIDE - 0.05)) @ rot("Z", -4) @ rot("Y", side * 4)
              @ move((x[1] - x[0]) / 2 - 0.05, -(y[1] - y[0]) / 2 + 0.05, 0))
        sbox(m, (x[1] - x[0], y[1] - y[0], PANEL), xf, mat)
        gbox(m, x, y, (wall, side * (SIDE - 0.008)), "charcoal")
        return
    if state == "bulged":
        # Pushed in from outside: a shallow pyramid, off-centre.
        apex = (cx + 0.2, cy - 0.15, side * (SIDE - 0.17))
        corners = [(x[0], y[0], face), (x[1], y[0], face), (x[1], y[1], face), (x[0], y[1], face)]
        back = [(px, py, wall) for px, py, _ in corners]
        verts = [P(*p) for p in corners + back + [apex]]
        faces = [(k, (k + 1) % 4, 8) for k in range(4)]
        faces += [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)] + [(4, 5, 6, 7)]
        m.add(verts, faces, mat)
        return
    gbox(m, x, y, (wall, face), mat)


def panels(m, rng):
    """Wall panels between the ribs: most in place, some pulled, hanging or pushed in."""
    states = {
        (-1, 3, 0): "missing", (-1, 4, 1): "bulged", (-1, 0, 1): "missing", (-1, 1, 0): "askew",
        (1, 1, 1): "white", (1, 0, 0): "missing", (1, 2, 0): "askew", (1, 7, 1): "missing",
    }
    half = RIB_WIDTH / 2
    bays = [(X0, -5 - half), (-5 + half, -3 - half), (-3 + half, BULKHEAD[0]),
            (BULKHEAD[1], -1 - half), (-1 + half, 1 - half), (1 + half, 3 - half), (3 + half, 5 - half),
            (5 + half, X1)]
    for side in (-1, 1):
        for i, bay in enumerate(bays):
            for row, y in enumerate((LOWER, UPPER)):
                x = bay
                if side > 0:
                    if i == 3:
                        continue                                   # behind the suit rack
                    if i == 4:
                        x = (RACK_X[1] + 0.03, bay[1])
                    if i == 5:
                        x = (bay[0], CHAMBER_X[0] - 0.02)
                    if i == 6:
                        x = (CHAMBER_X[1] + 0.02, bay[1])
                    if i in (4, 5) and row == 1:
                        continue                                   # the wall gauges
                side_panel(m, side, x, y, states.get((side, i, row), ""), rng)

    # the end wall behind the generator and the crates, open in the middle for the archway
    inner = ARCH + ARCH_TRIM + 0.01
    for z0, z1 in ((-SIDE + 0.1, -0.95), (-0.85, 0.85), (0.95, SIDE - 0.1)):
        for y in (LOWER, UPPER):
            mat = "panel_grey" if rng.random() < 0.65 else "hull_white"
            if z0 < 0 < z1:
                for s in (-1, 1):                                  # a strip either side of the archway trim
                    gbox(m, (X1 - PANEL, X1), y, (s * inner, s * z1), mat)
            else:
                gbox(m, (X1 - PANEL, X1), y, (z0, z1), mat)
    for z in (-0.9, 0.9):
        gbox(m, (X1 - 0.08, X1), (FLOOR, CEILING), (z - 0.06, z + 0.06), "dark_grey")


def door_and_window_trim(m):
    """Frames round the bulkhead doorway and the archway (both 1.2 wide, 2.1 high) and the cockpit window."""
    for s in (-1, 1):
        gbox(m, (X1 - 0.035, X1), (FLOOR, 2.27), (s * ARCH, s * (ARCH + ARCH_TRIM)), "dark_grey")
    gbox(m, (X1 - 0.035, X1), (2.15, 2.27), (-ARCH - ARCH_TRIM, ARCH + ARCH_TRIM), "dark_grey")
    gbox(m, (X1 - 0.045, X1), (2.17, 2.25), (-0.3, 0.3), "warning")
    for face, into in ((BULKHEAD[0], -1), (BULKHEAD[1], 1)):
        x = (face, face + into * 0.035)
        for s in (-1, 1):
            gbox(m, x, (FLOOR, 2.27), (s * 0.6, s * 0.72), "dark_grey")
        gbox(m, x, (2.15, 2.27), (-0.72, 0.72), "dark_grey")
        gbox(m, (face, face + into * 0.045), (2.17, 2.25), (-0.3, 0.3), "warning")
    x = (X0, X0 + 0.035)
    gbox(m, x, (2.3, 2.38), (-1.83, 1.83), "dark_grey")
    gbox(m, x, (1.22, 1.3), (-1.83, 1.83), "dark_grey")
    for s in (-1, 1):
        gbox(m, x, (1.22, 2.38), (s * 1.75, s * 1.83), "dark_grey")


# ---------------------------------------------------------------- services

def clamps(m, xs, y, z, r):
    for x in xs:
        gbox(m, (x - 0.03, x + 0.03), (y - r - 0.015, y + r + 0.015), (z - r - 0.015, z + r + 0.015), "charcoal")


def pipes(m, rng):
    """Pipe and conduit runs high on the walls. One has burst over the corner by the bulkhead."""
    z = -SIDE + 0.14
    seg(m, (BULKHEAD[1], 2.58, z), (X1, 2.58, z), 0.05, "metal_light", 8)
    clamps(m, (-1.5, 0.0, 2.0, 4.0), 2.58, z, 0.05)
    # the burst pipe: a gap, with the downstream end bent away from the wall
    z2 = -SIDE + 0.12
    seg(m, (BULKHEAD[1], 2.4, z2), (-1.55, 2.4, z2), 0.032, "warning", 6)
    seg(m, (-1.55, 2.4, z2), (-1.38, 2.33, z2 + 0.05), 0.032, "warning", 6)
    seg(m, (-1.05, 2.3, z2 + 0.16), (-0.8, 2.4, z2), 0.032, "warning", 6)
    seg(m, (-0.8, 2.4, z2), (3.6, 2.4, z2), 0.032, "warning", 6)
    seg(m, (3.6, 2.4, z2), (3.6, 2.0, z2), 0.032, "warning", 6)             # drops to the generator
    clamps(m, (-0.5, 1.5, 3.3), 2.4, z2, 0.032)
    # what ran out of it: a streak down the wall and a pool in the corner
    wall = -SIDE + PANEL
    patch(m, "wall_z", wall, [(-1.5, 2.25), (-1.28, 2.25), (-1.3, 0.95), (-1.46, 0.95)], "rust")
    patch(m, "wall_z", wall, [(-1.44, 2.25), (-1.36, 2.25), (-1.38, 1.3), (-1.42, 1.3)], "stain", off=0.01)
    patch(m, "floor", FLOOR, blob(rng, -1.3, -2.25, 0.5, 0.4), "rust")
    patch(m, "floor", FLOOR, blob(rng, -1.35, -2.35, 0.3, 0.25), "stain", off=0.01)
    patch(m, "floor", FLOOR, blob(rng, -0.75, -1.9, 0.18, 0.12, 6), "rust")

    # conduit on the airlock side of the bay, and both sides of the cockpit
    z = SIDE - 0.12
    seg(m, (BULKHEAD[1], 2.75, z), (CHAMBER_X[0], 2.75, z), 0.03, "charcoal", 6)
    seg(m, (BULKHEAD[1], 2.63, z), (CHAMBER_X[0], 2.63, z), 0.02, "metal_light", 5)
    clamps(m, (0.0, 2.0), 2.75, z, 0.03)
    for s in (-1, 1):
        z = s * (SIDE - 0.12)
        seg(m, (X0, 2.62, z), (BULKHEAD[0], 2.62, z), 0.035, "metal_light", 6)
        seg(m, (X0, 2.5, z), (BULKHEAD[0], 2.5, z), 0.02, "charcoal", 5)
        clamps(m, (-4.0,), 2.62, z, 0.035)


def duct(m):
    """The air duct from the generator along the ceiling. One section has dropped: one end still hangs
    from the run, the other lies on the floor against the wall with the grille beside it."""
    zc = (DUCT_Z[0] + DUCT_Z[1]) / 2
    width, height = DUCT_Z[1] - DUCT_Z[0], DUCT_Y[1] - DUCT_Y[0]
    for x0, x1 in ((1.6, X1), (BULKHEAD[1], 0.2)):
        gbox(m, (x0, x1), DUCT_Y, DUCT_Z, "panel_grey")
    for x in (-1.0, 3.0, 5.0):                                               # joint flanges at the beams
        gbox(m, (x - 0.08, x + 0.08), (DUCT_Y[0] - 0.02, CEILING), (DUCT_Z[0] - 0.02, DUCT_Z[1] + 0.02), "dark_grey")
    for x in (2.2, 4.0, -0.4):                                               # vents
        gbox(m, (x - 0.25, x + 0.25), (DUCT_Y[0] - 0.012, DUCT_Y[0]), (zc - 0.12, zc + 0.12), "charcoal")
    for x in (1.6, 0.2):                                                     # the open ends
        gbox(m, (x - 0.004, x + 0.004), (DUCT_Y[0] + 0.02, DUCT_Y[1] - 0.02), (DUCT_Z[0] + 0.02, DUCT_Z[1] - 0.02),
             "charcoal")
    # hanging section: hinged at the top of the standing run, drooping towards the bulkhead
    hang = move(1.6, DUCT_Y[1], zc) @ rot("Z", 24) @ rot("X", 5)
    sbox(m, (1.1, height, width), hang @ move(-0.55, -height / 2, 0), "panel_grey")
    sbox(m, (0.008, height - 0.04, width - 0.04), hang @ move(-1.102, -height / 2, 0), "charcoal")
    # cables out of the other open end
    cable(m, [(0.22, 2.9, zc - 0.08), (0.4, 2.7, zc - 0.1), (0.48, 2.42, zc - 0.06), (0.45, 2.24, zc - 0.02)],
          0.014, "charcoal")
    cable(m, [(0.22, 2.84, zc + 0.08), (0.36, 2.62, zc + 0.12), (0.38, 2.4, zc + 0.1)], 0.011, "warning")
    # fallen section and grille, in the corner the hanging one points at
    lie = move(0.55, FLOOR + 0.17, -2.22) @ rot("Y", 17) @ rot("X", 9)
    sbox(m, (1.15, height, width), lie, "panel_grey")
    for end in (-0.578, 0.578):
        sbox(m, (0.008, height - 0.04, width - 0.04), lie @ move(end, 0, 0), "charcoal")
    grille = move(-0.45, FLOOR + 0.3, -2.56) @ rot("X", -14) @ rot("Z", 6)
    sbox(m, (0.62, 0.6, 0.02), grille, "dark_grey")
    for k in range(5):
        sbox(m, (0.52, 0.04, 0.008), grille @ move(0, -0.2 + 0.1 * k, 0.012), "charcoal")


def hanging_cables(m):
    """Cables pulled out of the ceiling. Those over floor the player can reach stop at 2.2 m or higher."""
    # severed bundle in the corner over the suit rack
    cable(m, [(-1.62, CEILING, 2.28), (-1.58, 2.7, 2.24), (-1.5, 2.45, 2.2), (-1.46, 2.3, 2.18)], 0.016, "charcoal")
    cable(m, [(-1.66, CEILING, 2.22), (-1.7, 2.75, 2.16), (-1.68, 2.55, 2.12)], 0.011, "warning")
    seg(m, (-1.46, 2.3, 2.18), (-1.45, 2.26, 2.175), 0.007, "metal_light", 4)            # bare end
    # a loop sagging between two beams in the bay
    cable(m, [(-0.94, 2.9, 0.95), (-0.55, 2.66, 1.0), (0.0, 2.55, 1.02), (0.55, 2.64, 1.0), (0.94, 2.9, 0.95)],
          0.014, "charcoal")
    cable(m, [(1.06, 2.9, -0.4), (1.5, 2.72, -0.45), (2.3, 2.6, -0.5), (2.94, 2.9, -0.45)], 0.012, "charcoal")
    # down the end wall, between the archway and the generator
    cable(m, [(5.55, CEILING, -1.0), (5.6, 2.3, -0.95), (5.62, 1.7, -0.9), (5.6, 1.35, -0.88)], 0.014, "charcoal")
    cable(m, [(5.6, CEILING, -1.12), (5.63, 2.5, -1.16), (5.62, 2.05, -1.2)], 0.011, "metal_light")
    # cockpit: out of the ceiling by the window, and a loop over the seats
    cable(m, [(-5.45, CEILING, -2.3), (-5.4, 2.65, -2.34), (-5.42, 2.35, -2.3), (-5.38, 2.2, -2.28)], 0.014, "charcoal")
    cable(m, [(-4.94, 2.9, 1.6), (-4.5, 2.7, 1.66), (-4.0, 2.62, 1.7), (-3.5, 2.7, 1.66), (-3.06, 2.9, 1.6)],
          0.013, "charcoal")


def junction_box(m, rng):
    """Blown junction box on the far wall of the bay: door hanging open, soot above, cables out."""
    wall = -SIDE + PANEL
    gbox(m, (1.9, 2.32), (1.25, 1.8), (wall, wall + 0.12), "dark_grey")
    gbox(m, (1.93, 2.29), (1.28, 1.77), (wall + 0.12, wall + 0.124), "charcoal")
    for k in range(3):                                                           # burnt breakers
        gbox(m, (1.97 + 0.1 * k, 2.03 + 0.1 * k), (1.55, 1.7), (wall + 0.124, wall + 0.14), "glass_dark")
    door = move(2.32, 1.525, wall + 0.125) @ rot("Y", -35) @ rot("Z", 5)
    sbox(m, (0.42, 0.55, 0.015), door @ move(0.21, 0, 0), "panel_grey")
    patch(m, "wall_z", wall, blob(rng, 2.08, 1.98, 0.42, 0.26), "charcoal")
    patch(m, "wall_z", wall, blob(rng, 2.12, 1.92, 0.22, 0.14, 6), "glass_dark", off=0.01)
    patch(m, "wall_z", wall, blob(rng, 1.78, 1.5, 0.12, 0.3, 6), "charcoal")
    cable(m, [(2.0, 1.3, wall + 0.1), (2.02, 1.05, wall + 0.2), (1.96, 0.8, wall + 0.22), (1.9, 0.62, wall + 0.18)],
          0.013, "charcoal")
    cable(m, [(2.12, 1.3, wall + 0.1), (2.16, 1.1, wall + 0.24), (2.2, 0.95, wall + 0.26)], 0.011, "warning")
    cable(m, [(2.22, 1.3, wall + 0.1), (2.3, 1.0, wall + 0.16), (2.34, 0.7, wall + 0.14), (2.4, 0.45, wall + 0.2)],
          0.011, "metal_light")
    seg(m, (2.2, 0.95, wall + 0.26), (2.205, 0.91, wall + 0.265), 0.006, "metal_light", 4)


# ---------------------------------------------------------------- floor

def floor(m, rng):
    """Deck plate seams, a few odd plates, one plate up against the wall and the hole it left."""
    top = FLOOR + 0.004
    for x in range(-5, 6):
        if x == -2:
            continue                                                             # the bulkhead
        for z0, z1 in ((-SIDE, SIDE),) if not CHAMBER_X[0] < x < CHAMBER_X[1] else ((-SIDE, CHAMBER_Z),):
            gbox(m, (x - 0.012, x + 0.012), (FLOOR, top), (z0, z1), "charcoal")
    for z in (-0.9, 0.9):
        gbox(m, (X0, BULKHEAD[0]), (FLOOR, top), (z - 0.012, z + 0.012), "charcoal")
        end = CHAMBER_X[0] if z > 0 else X1
        gbox(m, (BULKHEAD[1], end), (FLOOR, top), (z - 0.012, z + 0.012), "charcoal")
    if CHAMBER_X[1] < X1:
        gbox(m, (CHAMBER_X[1], X1), (FLOOR, top), (0.888, 0.912), "charcoal")
    # replaced plates, a different stock: (x, z) spans
    for x, z, mat in (((-5.0, -4.0), (-SIDE, -0.9), "dark_grey"), ((-3.0, -2.1), (-0.9, 0.9), "panel_grey"),
                      ((1.0, 2.0), (-0.9, 0.9), "dark_grey"), ((4.0, 5.0), (-0.9, 0.9), "panel_grey"),
                      ((0.0, 1.0), (0.9, SIDE), "panel_grey")):
        gbox(m, (x[0] + 0.02, x[1] - 0.02), (FLOOR, FLOOR + 0.006), (z[0] + 0.02, z[1] - 0.02), mat)

    # the open bay under the fallen duct: joists and a pipe where a plate was
    hole_x, hole_z = (0.03, 0.97), (-SIDE + 0.1, -1.25)
    gbox(m, hole_x, (FLOOR, FLOOR + 0.008), hole_z, "glass_dark")
    for z in (-2.2, -1.6):
        gbox(m, hole_x, (FLOOR, FLOOR + 0.014), (z - 0.04, z + 0.04), "dark_grey")
    seg(m, (hole_x[0], FLOOR + 0.03, -1.9), (hole_x[1], FLOOR + 0.03, -1.9), 0.022, "warning", 6)
    for x in hole_x:                                                             # raised lip of the frame
        gbox(m, (x - 0.02, x + 0.02), (FLOOR, FLOOR + 0.02), hole_z, "dark_grey")
    gbox(m, hole_x, (FLOOR, FLOOR + 0.02), (hole_z[1] - 0.02, hole_z[1] + 0.02), "dark_grey")
    # the plate itself, stood against the wall
    plate = move(1.5, FLOOR + 0.47, -SIDE + 0.24) @ rot("X", -13) @ rot("Z", -4)
    sbox(m, (0.94, 0.94, 0.025), plate, "panel_grey")
    sbox(m, (0.8, 0.8, 0.006), plate @ move(0, 0, 0.015), "dark_grey")

    # two lines scuffed across the deck from the cockpit door to the inner airlock door
    start, end = Vector((-1.5, 0.12)), Vector((2.78, 0.84))
    along = (end - start).normalized()
    across = Vector((-along.y, along.x))
    length = (end - start).length
    for offset in (-0.13, 0.13):
        t = rng.uniform(0.0, 0.2)
        while t < length - 0.2:
            run_length = min(rng.uniform(0.35, 0.95), length - t)
            a = start + along * t + across * (offset + rng.uniform(-0.02, 0.02))
            b = start + along * (t + run_length) + across * (offset + rng.uniform(-0.02, 0.02))
            patch(m, "floor", FLOOR, stroke(a, b, rng.uniform(0.03, 0.055)), "charcoal", off=0.007)
            t += run_length + rng.uniform(0.08, 0.3)
    # a dark patch where they start
    patch(m, "floor", FLOOR, blob(rng, -1.45, 0.12, 0.3, 0.2), "stain", off=0.007)


# ---------------------------------------------------------------- props

def suit_rack(m):
    """Two-bay suit rack by the bulkhead. One suit hangs under its helmet; the other bay is empty."""
    x0, x1 = RACK_X
    mid = (x0 + x1) / 2
    gbox(m, (x0, x1), (FLOOR, 0.13), (RACK_Z - 0.02, SIDE), "dark_grey")
    gbox(m, (x0, x1), (0.13, 2.1), (SIDE - 0.04, SIDE), "charcoal")
    for x in (x0, mid - 0.025, x1 - 0.05):
        gbox(m, (x, x + 0.05), (0.13, 2.1), (RACK_Z, SIDE), "dark_grey")
    gbox(m, (x0, x1), (1.62, 1.66), (RACK_Z, SIDE), "panel_grey")
    gbox(m, (x0, x1), (2.04, 2.1), (RACK_Z, SIDE), "dark_grey")
    for cx in ((x0 + mid) / 2, (mid + x1) / 2):
        seg(m, (cx - 0.36, 1.55, 2.5), (cx + 0.36, 1.55, 2.5), 0.014, "metal_light", 5)
        gbox(m, (cx - 0.12, cx + 0.12), (2.05, 2.09), (RACK_Z - 0.006, RACK_Z), "warning")   # blank name plate

    # the suit that is still here, facing the room
    cx = (x0 + mid) / 2
    gbox(m, (cx - 0.22, cx + 0.22), (0.95, 1.48), (2.38, 2.6), "hull_white")                # torso
    gbox(m, (cx - 0.12, cx + 0.12), (1.12, 1.36), (2.33, 2.38), "panel_grey")               # chest pack
    gbox(m, (cx - 0.12, cx + 0.12), (1.3, 1.33), (2.325, 2.33), "warning")
    gbox(m, (cx - 0.1, cx + 0.1), (1.48, 1.54), (2.4, 2.58), "dark_grey")                   # neck ring
    seg(m, (cx, 1.54, 2.5), (cx, 1.57, 2.5), 0.02, "dark_grey", 5)                          # hook
    for s in (-1, 1):
        gbox(m, (cx + s * 0.22, cx + s * 0.33), (0.82, 1.45), (2.42, 2.57), "hull_white")   # arm
        gbox(m, (cx + s * 0.22, cx + s * 0.34), (0.68, 0.82), (2.4, 2.56), "accent_dark")   # glove
        gbox(m, (cx + s * 0.03, cx + s * 0.2), (0.3, 0.95), (2.4, 2.58), "hull_white")      # leg
        gbox(m, (cx + s * 0.02, cx + s * 0.21), (0.13, 0.32), (2.33, 2.6), "dark_grey")     # boot
        gbox(m, (cx + s * 0.03, cx + s * 0.2), (0.58, 0.64), (2.395, 2.4), "panel_grey")    # knee patch
    seg(m, (cx, 1.7, 2.5), (cx, 1.93, 2.5), 0.17, "hull_white", 8)                          # helmet, on the shelf
    m.tube(P(cx, 1.93, 2.5), P(cx, 2.02, 2.5), 0.17, "hull_white", segs=8, r2=0.1)
    gbox(m, (cx - 0.11, cx + 0.11), (1.76, 1.92), (2.325, 2.36), "glass_dark")              # visor
    gbox(m, (cx - 0.19, cx + 0.19), (1.66, 1.7), (2.34, 2.66), "dark_grey")

    # the empty bay: an open hook, the straps that held the suit, an empty helmet ring, one glove
    cx = (mid + x1) / 2
    seg(m, (cx + 0.05, 1.55, 2.5), (cx + 0.09, 1.44, 2.48), 0.02, "dark_grey", 5)
    cable(m, [(cx - 0.2, 1.55, 2.5), (cx - 0.21, 1.2, 2.47), (cx - 0.19, 0.92, 2.46)], 0.016, "warning", 4)
    cable(m, [(cx + 0.24, 1.55, 2.5), (cx + 0.25, 1.3, 2.46), (cx + 0.2, 1.12, 2.44)], 0.016, "warning", 4)
    gbox(m, (cx - 0.19, cx + 0.19), (1.66, 1.7), (2.34, 2.66), "dark_grey")
    gbox(m, (cx - 0.15, cx + 0.15), (1.7, 1.704), (2.38, 2.62), "charcoal")
    sbox(m, (0.2, 0.06, 0.11), move(cx - 0.12, 0.16, 2.42) @ rot("Y", 32), "accent_dark")


def toppled_locker(m):
    """Equipment locker torn off the end wall beside the archway, on its back across the mouth of the crate
    nook with its door off behind it and its contents out."""
    body = move(4.95, FLOOR + 0.225, 0.95) @ rot("Y", -86)
    sbox(m, (0.56, 0.45, 1.2), body, "panel_grey")
    sbox(m, (0.5, 0.01, 1.1), body @ move(0, 0.226, 0), "charcoal")                          # open front, now the top
    for z in (-0.3, 0.3):
        sbox(m, (0.5, 0.04, 0.02), body @ move(0, 0.215, z), "dark_grey")                    # shelves
    door = move(4.42, FLOOR + 0.05, 1.68) @ rot("Y", 24) @ rot("X", 4)                       # torn off, on the deck
    sbox(m, (0.5, 0.02, 1.16), door, "hull_white")
    sbox(m, (0.16, 0.03, 0.06), door @ move(0.15, 0.02, 0.4), "dark_grey")                   # handle
    # where it was fixed
    gbox(m, (X1 - PANEL - 0.02, X1 - PANEL), (2.0, 2.06), (0.98, 1.93), "charcoal")
    gbox(m, (X1 - PANEL - 0.05, X1 - PANEL), (1.98, 2.08), (1.86, 1.93), "dark_grey")
    # spilled, off its end
    seg(m, (4.1, FLOOR + 0.06, 0.82), (4.2, FLOOR + 0.06, 1.07), 0.06, "warning", 8)
    seg(m, (4.02, FLOOR + 0.05, 1.3), (4.2, FLOOR + 0.05, 1.22), 0.05, "metal_light", 8)
    sbox(m, (0.2, 0.1, 0.14), move(4.16, FLOOR + 0.05, 0.58) @ rot("Y", 40), "accent_dark")


# ---------------------------------------------------------------- cockpit

def dead_screen(m):
    """Secondary display on the cockpit wall: dark, cracked from one corner, hanging off level."""
    wall = -SIDE + PANEL
    hang = move(-3.7, 1.5, wall + 0.035) @ rot("Z", -5)
    sbox(m, (0.82, 0.6, 0.07), hang, "accent_dark")
    sbox(m, (0.72, 0.5, 0.01), hang @ move(0, 0, 0.036), "glass_dark")
    impact = (-0.2, 0.1)
    for angle, length in ((15, 0.5), (70, 0.14), (118, 0.12), (165, 0.15), (205, 0.2), (262, 0.33), (318, 0.42)):
        crack = hang @ move(impact[0], impact[1], 0.043) @ rot("Z", angle)
        sbox(m, (length, 0.007, 0.004), crack @ move(length / 2, 0, 0), "metal_light")
    sbox(m, (0.05, 0.05, 0.004), hang @ move(impact[0], impact[1], 0.043) @ rot("Z", 30), "hull_white")
    # its feed, pulled out underneath
    cable(m, [(-3.45, 1.22, wall + 0.04), (-3.41, 1.02, wall + 0.1), (-3.45, 0.9, wall + 0.12)], 0.012, "charcoal")
    seg(m, (-3.45, 0.9, wall + 0.12), (-3.455, 0.87, wall + 0.122), 0.006, "metal_light", 4)


def tally_marks(m, rng):
    """Counts scratched into the wall panel beside the second seat, in fives."""
    wall = SIDE - PANEL
    for y, groups, last in ((1.42, 5, 5), (1.24, 4, 5), (1.06, 3, 3)):
        x = -3.45
        for g in range(groups):
            strokes = last if g == groups - 1 else 5
            for k in range(min(strokes, 4)):
                lean = rng.uniform(-0.012, 0.012)
                a = (x - k * 0.034, y + rng.uniform(-0.008, 0.008))
                b = (x - k * 0.034 + lean, y + rng.uniform(0.1, 0.125))
                patch(m, "wall_z", wall, stroke(a, b, 0.009), "dark_grey", sign=-1.0)
            if strokes == 5:
                patch(m, "wall_z", wall, stroke((x + 0.025, y + 0.02), (x - 0.13, y + 0.1), 0.009), "dark_grey",
                      sign=-1.0, off=0.004)
            x -= 0.23 + rng.uniform(0.0, 0.03)


def hand_marks(m):
    """A hand dragged down the inside of the cockpit glass, and again along the bulkhead by the door."""
    glass = X0 - 0.1                                                             # inner face of Hull/CockpitGlass
    patch(m, "wall_x", glass, [(1.06, 1.9), (1.2, 1.9), (1.22, 1.78), (1.16, 1.72), (1.07, 1.76)], "stain")
    for k, (reach, width) in enumerate(((0.3, 0.02), (0.42, 0.022), (0.38, 0.022), (0.24, 0.018))):
        z = 1.075 + k * 0.04
        patch(m, "wall_x", glass, stroke((z, 1.98), (z, 1.88), width), "stain")              # fingers
        patch(m, "wall_x", glass, stroke((z, 1.76), (z + 0.025, 1.76 - reach), width * 0.7), "stain")  # the drag
    patch(m, "wall_x", glass, stroke((1.03, 1.8), (0.98, 1.88), 0.024), "stain")             # thumb

    face = BULKHEAD[1]
    patch(m, "wall_x", face, [(0.82, 1.25), (0.95, 1.27), (0.96, 1.4), (0.9, 1.44), (0.82, 1.4)], "stain")
    for k, reach in enumerate((0.2, 0.32, 0.28, 0.16)):
        y = 1.28 + k * 0.042
        patch(m, "wall_x", face, stroke((0.95, y), (0.95 + reach, y - 0.03 - 0.01 * k), 0.018), "stain")


def cut_harness(m):
    """The second seat's harness, cut and left hanging over the armrest onto the floor."""
    cable(m, [(-3.52, 1.18, 1.2), (-3.56, 1.02, 1.37), (-3.62, 0.84, 1.4), (-3.66, 0.4, 1.41),
              (-3.64, FLOOR + 0.02, 1.44), (-3.4, FLOOR + 0.02, 1.62), (-3.12, FLOOR + 0.02, 1.7)], 0.02, "warning", 4)
    cable(m, [(-3.9, 0.62, 1.36), (-3.94, 0.3, 1.4), (-3.98, 0.16, 1.42)], 0.02, "warning", 4)
    sbox(m, (0.1, 0.03, 0.07), move(-3.06, FLOOR + 0.02, 1.72) @ rot("Y", 20), "metal_light")  # the buckle


def overhead_panel(m):
    """Switch panel over the console, dropped at one corner."""
    hang = move(-5.25, 2.74, 0.0) @ rot("X", 9) @ rot("Z", -6)
    sbox(m, (0.6, 0.08, 1.5), hang, "dark_grey")
    sbox(m, (0.5, 0.006, 1.4), hang @ move(0, -0.043, 0), "accent_dark")
    for k in range(6):
        sbox(m, (0.05, 0.03, 0.05), hang @ move(-0.12, -0.055, -0.55 + 0.22 * k), "metal_light")
        sbox(m, (0.07, 0.012, 0.09), hang @ move(0.12, -0.05, -0.55 + 0.22 * k), "glass_dark")
    for z in (-0.6, 0.6):
        seg(m, (-5.25, CEILING, z), (-5.25, 2.78 - z * 0.14, z), 0.02, "charcoal", 5)
    cable(m, [(-5.0, 2.68, 0.7), (-4.96, 2.5, 0.74), (-4.98, 2.38, 0.72)], 0.011, "charcoal")


def build():
    rng = random.Random(11)
    m = Mesh()
    frames(m)
    panels(m, rng)
    door_and_window_trim(m)
    pipes(m, rng)
    duct(m)
    hanging_cables(m)
    junction_box(m, rng)
    floor(m, rng)
    suit_rack(m)
    toppled_locker(m)
    dead_screen(m)
    tally_marks(m, rng)
    hand_marks(m)
    cut_harness(m)
    overhead_panel(m)
    return m.obj("InteriorDressing")


if __name__ == "__main__":
    run(__file__, build, META)
